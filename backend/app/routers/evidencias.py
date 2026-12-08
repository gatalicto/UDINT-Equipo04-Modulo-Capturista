from datetime import datetime, timezone
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.auth_jwt import obtener_usuario_actual, requerir_api_key
from app.database import get_db
from app.models_evidencias import CadenaCustodia, Evidencia
from app.schemas_evidencias import (
    CadenaCustodiaOut,
    EvidenciaBajaLogica,
    EvidenciaCreate,
    EvidenciaOut,
    EvidenciaUpdate,
)
from app.services.evidencias_custodia import registrar_movimiento_custodia
from app.services.evidencias_validacion import fusionar_atributos_preservando_plantilla

router = APIRouter(
    prefix="/api/v1/capturista/evidencias",
    tags=["Capturista - Evidencias"],
)

ROLES_LECTURA_CAPTURISTA = {"CAPTURISTA", "SUPERVISOR", "ADMIN"}
ROLES_ESCRITURA_CAPTURISTA = {"CAPTURISTA", "SUPERVISOR", "ADMIN"}


def _attr(obj: Any, campo: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(campo, default)
    return getattr(obj, campo, default)


def _validar_acceso_lectura_capturista(usuario: Any) -> int:
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas o ausentes.",
        )
    rol = str(_attr(usuario, "rol", "")).upper()
    if rol == "CONSULTOR" or rol not in ROLES_LECTURA_CAPTURISTA:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Rol sin permisos para acceder al módulo capturista.",
        )
    user_id = _attr(usuario, "id") or _attr(usuario, "sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sin identificador de usuario válido.",
        )
    return int(user_id)


def _validar_acceso_escritura_capturista(usuario: Any, expediente_id: int) -> int:
    user_id = _validar_acceso_lectura_capturista(usuario)
    rol = str(_attr(usuario, "rol", "")).upper()
    if rol not in ROLES_ESCRITURA_CAPTURISTA:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El rol no tiene permisos de escritura.",
        )

    asignaciones = _attr(usuario, "expedientes_asignados", None)
    if rol == "CAPTURISTA" and asignaciones is not None:
        if expediente_id not in set(asignaciones):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No cuentas con asignación activa para modificar este expediente.",
            )
    return user_id


def _snapshot_evidencia(ev: Evidencia) -> dict:
    return {
        "folio": ev.folio,
        "expediente_id": ev.expediente_id,
        "titulo": ev.titulo,
        "descripcion": ev.descripcion,
        "tipo_evidencia": ev.tipo_evidencia,
        "estado": ev.estado,
        "atributos": ev.atributos,
        "version": ev.version,
        "activo": ev.activo,
    }


@router.post("", response_model=EvidenciaOut, status_code=status.HTTP_201_CREATED)
def crear_evidencia(
    payload: EvidenciaCreate,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    user_id = _validar_acceso_escritura_capturista(usuario, payload.expediente_id)

    existente = db.query(Evidencia).filter(Evidencia.folio == payload.folio).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe una evidencia con el folio '{payload.folio}'.",
        )

    evidencia = Evidencia(
        folio=payload.folio,
        expediente_id=payload.expediente_id,
        titulo=payload.titulo,
        descripcion=payload.descripcion,
        tipo_evidencia=payload.tipo_evidencia,
        estado=payload.estado,
        atributos=payload.atributos,
        version=1,
        activo=True,
        creado_por=user_id,
        actualizado_por=user_id,
    )
    db.add(evidencia)
    db.flush()

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia.id,
        accion="CREACION",
        version=evidencia.version,
        motivo=payload.motivo_custodia,
        datos_anteriores=None,
        datos_nuevos=_snapshot_evidencia(evidencia),
        usuario_id=user_id,
        request=request,
    )

    db.commit()
    db.refresh(evidencia)
    return evidencia


@router.get("", response_model=List[EvidenciaOut])
def listar_evidencias(
    expediente_id: Optional[int] = Query(default=None, gt=0),
    incluir_inactivas: bool = Query(default=False),
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    _validar_acceso_lectura_capturista(usuario)

    query = db.query(Evidencia)
    if expediente_id is not None:
        query = query.filter(Evidencia.expediente_id == expediente_id)
    if not incluir_inactivas:
        query = query.filter(Evidencia.activo.is_(True))

    return query.order_by(Evidencia.id.desc()).all()


@router.get("/delegado/consulta", response_model=List[EvidenciaOut])
def consulta_delegada_e9(
    expediente_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
    cliente_api: Any = Depends(requerir_api_key),
):
    """
    Endpoint de solo lectura para consumo delegado (E9) mediante X-API-Key.
    """
    if cliente_api is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida o ausente.",
        )

    return (
        db.query(Evidencia)
        .filter(
            Evidencia.expediente_id == expediente_id,
            Evidencia.activo.is_(True),
        )
        .order_by(Evidencia.id.asc())
        .all()
    )


@router.get("/{evidencia_id}", response_model=EvidenciaOut)
def obtener_evidencia(
    evidencia_id: int,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    _validar_acceso_lectura_capturista(usuario)

    evidencia = (
        db.query(Evidencia)
        .filter(Evidencia.id == evidencia_id, Evidencia.activo.is_(True))
        .first()
    )
    if not evidencia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidencia no encontrada.",
        )
    return evidencia


@router.put("/{evidencia_id}", response_model=EvidenciaOut)
def actualizar_evidencia(
    evidencia_id: int,
    payload: EvidenciaUpdate,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    evidencia = (
        db.query(Evidencia)
        .filter(Evidencia.id == evidencia_id, Evidencia.activo.is_(True))
        .first()
    )
    if not evidencia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidencia no encontrada o dada de baja.",
        )

    user_id = _validar_acceso_escritura_capturista(usuario, evidencia.expediente_id)
    antes = _snapshot_evidencia(evidencia)

    if payload.titulo is not None:
        evidencia.titulo = payload.titulo
    if payload.descripcion is not None:
        evidencia.descripcion = payload.descripcion
    if payload.tipo_evidencia is not None:
        evidencia.tipo_evidencia = payload.tipo_evidencia
    if payload.estado is not None:
        evidencia.estado = payload.estado
    if payload.atributos is not None:
        evidencia.atributos = fusionar_atributos_preservando_plantilla(
            evidencia.atributos, payload.atributos
        )

    evidencia.version += 1
    evidencia.actualizado_por = user_id

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia.id,
        accion="ACTUALIZACION",
        version=evidencia.version,
        motivo=payload.motivo_custodia,
        datos_anteriores=antes,
        datos_nuevos=_snapshot_evidencia(evidencia),
        usuario_id=user_id,
        request=request,
    )

    db.commit()
    db.refresh(evidencia)
    return evidencia


@router.delete("/{evidencia_id}", response_model=EvidenciaOut)
def baja_logica_evidencia(
    evidencia_id: int,
    payload: EvidenciaBajaLogica,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    """
    Baja lógica estricta (sin borrado físico) con registro obligatorio en cap_cadena_custodia.
    """
    evidencia = (
        db.query(Evidencia)
        .filter(Evidencia.id == evidencia_id, Evidencia.activo.is_(True))
        .first()
    )
    if not evidencia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidencia no encontrada o ya dada de baja.",
        )

    user_id = _validar_acceso_escritura_capturista(usuario, evidencia.expediente_id)
    antes = _snapshot_evidencia(evidencia)

    evidencia.activo = False
    evidencia.estado = "BAJA_LOGICA"
    evidencia.eliminado_en = datetime.now(timezone.utc)
    evidencia.version += 1
    evidencia.actualizado_por = user_id

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia.id,
        accion="BAJA_LOGICA",
        version=evidencia.version,
        motivo=payload.motivo,
        datos_anteriores=antes,
        datos_nuevos=_snapshot_evidencia(evidencia),
        usuario_id=user_id,
        request=request,
    )

    db.commit()
    db.refresh(evidencia)
    return evidencia


@router.get("/{evidencia_id}/custodia", response_model=List[CadenaCustodiaOut])
def consultar_cadena_custodia(
    evidencia_id: int,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    _validar_acceso_lectura_capturista(usuario)

    evidencia = db.query(Evidencia).filter(Evidencia.id == evidencia_id).first()
    if not evidencia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidencia no encontrada.",
        )

    return (
        db.query(CadenaCustodia)
        .filter(CadenaCustodia.evidencia_id == evidencia_id)
        .order_by(CadenaCustodia.id.asc())
        .all()
    )
