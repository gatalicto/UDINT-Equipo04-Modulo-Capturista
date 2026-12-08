from datetime import datetime, timezone
from typing import Any, List

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth_jwt import obtener_usuario_actual
from app.database import get_db
from app.models_evidencias import ArchivoEvidencia, Evidencia
from app.routers.evidencias import (
    _validar_acceso_escritura_capturista,
    _validar_acceso_lectura_capturista,
)
from app.schemas_evidencias import ArchivoEvidenciaOut, VerificacionIntegridadOut
from app.services.evidencias_custodia import registrar_movimiento_custodia
from app.services.evidencias_validacion import (
    calcular_sha256_archivo,
    resolver_ruta_segura,
    validar_y_guardar_archivo,
)

router = APIRouter(
    prefix="/api/v1/capturista/evidencias/{evidencia_id}/archivos",
    tags=["Capturista - Archivos de Evidencia"],
)


@router.post("", response_model=ArchivoEvidenciaOut, status_code=status.HTTP_201_CREATED)
async def subir_archivo_evidencia(
    evidencia_id: int,
    request: Request,
    archivo: UploadFile = File(...),
    motivo: str = Form(default="Carga de archivo adjunto de evidencia"),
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

    meta = await validar_y_guardar_archivo(
        archivo=archivo,
        expediente_id=evidencia.expediente_id,
        evidencia_id=evidencia.id,
    )

    nuevo_archivo = ArchivoEvidencia(
        evidencia_id=evidencia.id,
        nombre_original=meta["nombre_original"],
        nombre_almacenado=meta["nombre_almacenado"],
        ruta_relativa=meta["ruta_relativa"],
        mime_type=meta["mime_type"],
        tamano_bytes=meta["tamano_bytes"],
        sha256=meta["sha256"],
        activo=True,
        subido_por=user_id,
    )
    db.add(nuevo_archivo)
    db.flush()

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia.id,
        archivo_id=nuevo_archivo.id,
        accion="CARGA_ARCHIVO",
        version=evidencia.version,
        motivo=motivo,
        datos_anteriores=None,
        datos_nuevos={
            "archivo_id": nuevo_archivo.id,
            "nombre_original": nuevo_archivo.nombre_original,
            "mime_type": nuevo_archivo.mime_type,
            "tamano_bytes": nuevo_archivo.tamano_bytes,
            "sha256": nuevo_archivo.sha256,
        },
        usuario_id=user_id,
        request=request,
    )

    db.commit()
    db.refresh(nuevo_archivo)
    return nuevo_archivo


@router.get("", response_model=List[ArchivoEvidenciaOut])
def listar_archivos_evidencia(
    evidencia_id: int,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    _validar_acceso_lectura_capturista(usuario)

    return (
        db.query(ArchivoEvidencia)
        .filter(
            ArchivoEvidencia.evidencia_id == evidencia_id,
            ArchivoEvidencia.activo.is_(True),
        )
        .order_by(ArchivoEvidencia.id.asc())
        .all()
    )


@router.get("/{archivo_id}/verificar", response_model=VerificacionIntegridadOut)
def verificar_integridad_archivo(
    evidencia_id: int,
    archivo_id: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    user_id = _validar_acceso_lectura_capturista(usuario)

    registro = (
        db.query(ArchivoEvidencia)
        .filter(
            ArchivoEvidencia.id == archivo_id,
            ArchivoEvidencia.evidencia_id == evidencia_id,
            ArchivoEvidencia.activo.is_(True),
        )
        .first()
    )
    if not registro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo de evidencia no encontrado.",
        )

    ruta_abs = resolver_ruta_segura(registro.ruta_relativa)
    sha256_actual = calcular_sha256_archivo(ruta_abs)
    integro = sha256_actual == registro.sha256

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia_id,
        archivo_id=registro.id,
        accion="VERIFICACION_HASH",
        version=registro.evidencia.version,
        motivo="Verificación de integridad SHA-256",
        datos_anteriores={"sha256_registrado": registro.sha256},
        datos_nuevos={"sha256_actual": sha256_actual, "integro": integro},
        usuario_id=user_id,
        request=request,
    )
    db.commit()

    return VerificacionIntegridadOut(
        archivo_id=registro.id,
        evidencia_id=evidencia_id,
        sha256_registrado=registro.sha256,
        sha256_actual=sha256_actual,
        integro=integro,
        verificado_en=datetime.now(timezone.utc),
    )


@router.get("/{archivo_id}/descargar")
def descargar_archivo_evidencia(
    evidencia_id: int,
    archivo_id: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Any = Depends(obtener_usuario_actual),
):
    user_id = _validar_acceso_lectura_capturista(usuario)

    registro = (
        db.query(ArchivoEvidencia)
        .filter(
            ArchivoEvidencia.id == archivo_id,
            ArchivoEvidencia.evidencia_id == evidencia_id,
            ArchivoEvidencia.activo.is_(True),
        )
        .first()
    )
    if not registro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo de evidencia no encontrado.",
        )

    ruta_abs = resolver_ruta_segura(registro.ruta_relativa)
    sha256_actual = calcular_sha256_archivo(ruta_abs)
    if sha256_actual != registro.sha256:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Alerta de integridad: el SHA-256 del archivo en disco no coincide con la custodia.",
        )

    registrar_movimiento_custodia(
        db,
        evidencia_id=evidencia_id,
        archivo_id=registro.id,
        accion="DESCARGA",
        version=registro.evidencia.version,
        motivo="Descarga controlada de archivo de evidencia",
        datos_anteriores=None,
        datos_nuevos={"sha256_verificado": sha256_actual},
        usuario_id=user_id,
        request=request,
    )
    db.commit()

    return FileResponse(
        path=str(ruta_abs),
        media_type=registro.mime_type,
        filename=registro.nombre_original,
    )
