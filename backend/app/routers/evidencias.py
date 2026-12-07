"""
Router de Evidencias y Catálogo de Plantillas (Integración Equipo 5)
Módulo Capturista - UDINT Equipo 04
Prefijo: /api/v1/capturista
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.auth_jwt import obtener_usuario_actual
from app.database import get_db
from app.models import (
    ArchivoEvidencia,
    Evidencia,
    MovimientoCustodia,
    TipoEntidad,
)
from app.schemas_evidencias import (
    EvidenciaActualizar,
    EvidenciaCrear,
    EvidenciaRespuesta,
    MovimientoCustodiaRespuesta,
    PlantillaCatalogoItem,
)
from app.services.plantillas import (
    PLANTILLA_META_KEY,
    listar_plantillas_equipo5,
    preparar_atributos_actualizacion_historica,
    preparar_atributos_creacion,
)

router = APIRouter(
    prefix="/api/v1/capturista",
    tags=["Capturista - Evidencias y Plantillas"],
)


def _extraer_usuario_id(usuario_actual: Any) -> Optional[Any]:
    if isinstance(usuario_actual, dict):
        return usuario_actual.get("id") or usuario_actual.get("sub") or usuario_actual.get("usuario_id")
    return getattr(usuario_actual, "id", None) or getattr(usuario_actual, "sub", None)


def _registrar_movimiento_custodia(
    db: Session,
    evidencia_id: int,
    tipo_movimiento: str,
    observaciones: str,
    usuario_actual: Any,
) -> None:
    """Inserta un registro en MovimientoCustodia respetando los atributos del modelo."""
    datos_mov: Dict[str, Any] = {}
    if hasattr(MovimientoCustodia, "evidencia_id"):
        datos_mov["evidencia_id"] = evidencia_id
    elif hasattr(MovimientoCustodia, "id_evidencia"):
        datos_mov["id_evidencia"] = evidencia_id

    if hasattr(MovimientoCustodia, "tipo_movimiento"):
        datos_mov["tipo_movimiento"] = tipo_movimiento
    elif hasattr(MovimientoCustodia, "accion"):
        datos_mov["accion"] = tipo_movimiento

    if hasattr(MovimientoCustodia, "observaciones"):
        datos_mov["observaciones"] = observaciones
    elif hasattr(MovimientoCustodia, "descripcion"):
        datos_mov["descripcion"] = observaciones

    usuario_id = _extraer_usuario_id(usuario_actual)
    if usuario_id is not None:
        if hasattr(MovimientoCustodia, "usuario_id"):
            datos_mov["usuario_id"] = usuario_id
        elif hasattr(MovimientoCustodia, "id_usuario"):
            datos_mov["id_usuario"] = usuario_id

    if hasattr(MovimientoCustodia, "fecha_movimiento"):
        datos_mov["fecha_movimiento"] = datetime.now(timezone.utc)

    movimiento = MovimientoCustodia(**datos_mov)
    db.add(movimiento)


def _obtener_evidencia_activa_o_404(db: Session, evidencia_id: int) -> Evidencia:
    evidencia = db.query(Evidencia).filter(Evidencia.id == evidencia_id).first()
    if not evidencia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evidencia con id={evidencia_id} no encontrada.",
        )
    if getattr(evidencia, "eliminado", False) is True or getattr(evidencia, "activo", True) is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evidencia con id={evidencia_id} no disponible o dada de baja.",
        )
    return evidencia


@router.get(
    "/plantillas",
    response_model=List[PlantillaCatalogoItem],
    summary="Listar plantillas disponibles de Equipo 5 normalizadas al catálogo v0.3",
)
async def consultar_plantillas_disponibles(
    request: Request,
    tipo_entidad: Optional[str] = Query(None, description="Filtrar por clave de tipo de entidad"),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    auth_header = request.headers.get("Authorization")
    return await listar_plantillas_equipo5(
        authorization_header=auth_header,
        tipo_entidad_clave=tipo_entidad,
    )


@router.post(
    "/evidencias",
    response_model=EvidenciaRespuesta,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar una nueva evidencia con soporte de plantilla Equipo 5",
)
async def crear_evidencia(
    payload: EvidenciaCrear,
    request: Request,
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    tipo_entidad = (
        db.query(TipoEntidad)
        .filter(TipoEntidad.id == payload.tipo_entidad_id)
        .first()
    )
    if not tipo_entidad:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"TipoEntidad con id={payload.tipo_entidad_id} no existe.",
        )

    auth_header = request.headers.get("Authorization")
    atributos_validados = await preparar_atributos_creacion(
        atributos_entrada=payload.atributos,
        plantilla_id=payload.plantilla_id,
        authorization_header=auth_header,
    )

    datos_evidencia: Dict[str, Any] = {
        "id_caso": payload.id_caso,
        "atributos": atributos_validados,
    }
    if hasattr(Evidencia, "tipo_entidad_id"):
        datos_evidencia["tipo_entidad_id"] = payload.tipo_entidad_id
    elif hasattr(Evidencia, "id_tipo_entidad"):
        datos_evidencia["id_tipo_entidad"] = payload.tipo_entidad_id

    if hasattr(Evidencia, "titulo") and payload.titulo is not None:
        datos_evidencia["titulo"] = payload.titulo
    if hasattr(Evidencia, "descripcion") and payload.descripcion is not None:
        datos_evidencia["descripcion"] = payload.descripcion
    if hasattr(Evidencia, "ubicacion_hallazgo") and payload.ubicacion_hallazgo is not None:
        datos_evidencia["ubicacion_hallazgo"] = payload.ubicacion_hallazgo
    if hasattr(Evidencia, "fecha_registro"):
        datos_evidencia["fecha_registro"] = datetime.now(timezone.utc)

    nueva_evidencia = Evidencia(**datos_evidencia)
    db.add(nueva_evidencia)
    db.flush()

    meta_plantilla = atributos_validados.get(PLANTILLA_META_KEY)
    detalle_plantilla = (
        f" con plantilla Equipo 5 '{meta_plantilla['plantilla_id']}' v{meta_plantilla['version']}"
        if isinstance(meta_plantilla, dict)
        else ""
    )
    _registrar_movimiento_custodia(
        db=db,
        evidencia_id=nueva_evidencia.id,
        tipo_movimiento="REGISTRO_INICIAL",
        observaciones=f"Alta de evidencia en caso #{payload.id_caso}{detalle_plantilla}.",
        usuario_actual=usuario_actual,
    )

    db.commit()
    db.refresh(nueva_evidencia)
    return nueva_evidencia


@router.get(
    "/evidencias",
    response_model=List[EvidenciaRespuesta],
    summary="Buscar y listar evidencias registradas",
)
def listar_evidencias(
    id_caso: Optional[int] = Query(None, gt=0),
    tipo_entidad_id: Optional[int] = Query(None, gt=0),
    plantilla_id: Optional[str] = Query(None, description="Filtrar por ID de plantilla en JSONB"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    query = db.query(Evidencia)
    if hasattr(Evidencia, "eliminado"):
        query = query.filter(Evidencia.eliminado.is_(False))
    elif hasattr(Evidencia, "activo"):
        query = query.filter(Evidencia.activo.is_(True))

    if id_caso is not None:
        query = query.filter(Evidencia.id_caso == id_caso)

    if tipo_entidad_id is not None:
        if hasattr(Evidencia, "tipo_entidad_id"):
            query = query.filter(Evidencia.tipo_entidad_id == tipo_entidad_id)
        elif hasattr(Evidencia, "id_tipo_entidad"):
            query = query.filter(Evidencia.id_tipo_entidad == tipo_entidad_id)

    resultados = query.order_by(Evidencia.id.desc()).offset(skip).limit(limit).all()

    if plantilla_id:
        resultados = [
            ev
            for ev in resultados
            if isinstance(ev.atributos, dict)
            and isinstance(ev.atributos.get(PLANTILLA_META_KEY), dict)
            and str(ev.atributos[PLANTILLA_META_KEY].get("plantilla_id")) == str(plantilla_id)
        ]

    return resultados


@router.get(
    "/evidencias/{evidencia_id}",
    summary="Consultar detalle completo de una evidencia, sus archivos y custodia",
)
def obtener_detalle_evidencia(
    evidencia_id: int,
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    evidencia = _obtener_evidencia_activa_o_404(db, evidencia_id)

    archivos_query = db.query(ArchivoEvidencia)
    if hasattr(ArchivoEvidencia, "evidencia_id"):
        archivos = archivos_query.filter(ArchivoEvidencia.evidencia_id == evidencia_id).all()
    elif hasattr(ArchivoEvidencia, "id_evidencia"):
        archivos = archivos_query.filter(ArchivoEvidencia.id_evidencia == evidencia_id).all()
    else:
        archivos = []

    return {
        "evidencia": EvidenciaRespuesta.model_validate(evidencia),
        "plantilla_meta": (evidencia.atributos or {}).get(PLANTILLA_META_KEY)
        if isinstance(evidencia.atributos, dict)
        else None,
        "total_archivos": len(archivos),
        "archivos": [
            {
                "id": getattr(a, "id", None),
                "nombre_archivo": getattr(a, "nombre_archivo", getattr(a, "nombre", None)),
                "hash_sha256": getattr(a, "hash_sha256", getattr(a, "checksum", None)),
                "fecha_subida": getattr(a, "fecha_subida", getattr(a, "fecha_registro", None)),
            }
            for a in archivos
        ],
    }


@router.patch(
    "/evidencias/{evidencia_id}",
    response_model=EvidenciaRespuesta,
    summary="Modificar evidencia aplicando validación histórica no destructiva",
)
async def actualizar_evidencia(
    evidencia_id: int,
    payload: EvidenciaActualizar,
    request: Request,
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    evidencia = _obtener_evidencia_activa_o_404(db, evidencia_id)
    auth_header = request.headers.get("Authorization")

    atributos_finales, nota_plantilla = await preparar_atributos_actualizacion_historica(
        atributos_actuales=evidencia.atributos,
        atributos_nuevos=payload.atributos,
        plantilla_id_solicitud=payload.plantilla_id,
        authorization_header=auth_header,
    )

    evidencia.atributos = atributos_finales

    if hasattr(evidencia, "titulo") and payload.titulo is not None:
        evidencia.titulo = payload.titulo
    if hasattr(evidencia, "descripcion") and payload.descripcion is not None:
        evidencia.descripcion = payload.descripcion
    if hasattr(evidencia, "ubicacion_hallazgo") and payload.ubicacion_hallazgo is not None:
        evidencia.ubicacion_hallazgo = payload.ubicacion_hallazgo

    observacion = payload.motivo_modificacion or "Actualización de metadatos/atributos de evidencia."
    if nota_plantilla:
        observacion = f"{observacion} [{nota_plantilla}]"

    _registrar_movimiento_custodia(
        db=db,
        evidencia_id=evidencia.id,
        tipo_movimiento="MODIFICACION",
        observaciones=observacion,
        usuario_actual=usuario_actual,
    )

    db.commit()
    db.refresh(evidencia)
    return evidencia


@router.delete(
    "/evidencias/{evidencia_id}",
    status_code=status.HTTP_200_OK,
    summary="Dar de baja lógica (soft delete) una evidencia",
)
def eliminar_evidencia_logica(
    evidencia_id: int,
    motivo: str = Query("Baja lógica solicitada por capturista", max_length=500),
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    evidencia = _obtener_evidencia_activa_o_404(db, evidencia_id)

    if hasattr(evidencia, "eliminado"):
        evidencia.eliminado = True
    elif hasattr(evidencia, "activo"):
        evidencia.activo = False
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="El modelo Evidencia no soporta borrado lógico (falta campo eliminado/activo).",
        )

    _registrar_movimiento_custodia(
        db=db,
        evidencia_id=evidencia.id,
        tipo_movimiento="BAJA_LOGICA",
        observaciones=motivo,
        usuario_actual=usuario_actual,
    )

    db.commit()
    return {"mensaje": f"Evidencia {evidencia_id} dada de baja lógicamente.", "id": evidencia_id}


@router.get(
    "/evidencias/{evidencia_id}/custodia",
    response_model=List[MovimientoCustodiaRespuesta],
    summary="Consultar cadena de custodia de una evidencia",
)
def consultar_cadena_custodia(
    evidencia_id: int,
    db: Session = Depends(get_db),
    usuario_actual: Any = Depends(obtener_usuario_actual),
):
    _ = _obtener_evidencia_activa_o_404(db, evidencia_id)

    query = db.query(MovimientoCustodia)
    if hasattr(MovimientoCustodia, "evidencia_id"):
        query = query.filter(MovimientoCustodia.evidencia_id == evidencia_id)
    elif hasattr(MovimientoCustodia, "id_evidencia"):
        query = query.filter(MovimientoCustodia.id_evidencia == evidencia_id)

    return query.order_by(MovimientoCustodia.id.asc()).all()
