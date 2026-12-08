"""RF-04.04: archivos adjuntos con hash SHA-256 y verificación de integridad."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models_evidencias import ArchivoEvidencia
from app.services.evidencias_respuestas import RutaCapturista, ok
from app.routers.evidencias import obtener_evidencia
from app.services.evidencias_seguridad import (
    UsuarioActual,
    obtener_usuario_actual,
    verificar_escritura,
    verificar_lectura,
)
from app.services import evidencias_almacenamiento as almacenamiento
from app.services.evidencias_custodia import registrar_bitacora, registrar_movimiento
from app.services.evidencias_serializacion import archivo_a_dict

router = APIRouter(
    prefix="/api/v1/capturista",
    tags=["Capturista: archivos"],
    route_class=RutaCapturista,
)


def _archivo(db: Session, id_archivo: int) -> ArchivoEvidencia:
    archivo = db.get(ArchivoEvidencia, id_archivo)
    if not archivo or not archivo.activo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Archivo no encontrado")
    return archivo


@router.post("/evidencias/{id_evidencia}/archivos", status_code=status.HTTP_201_CREATED)
async def cargar_archivo(
    id_evidencia: int,
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    evidencia = obtener_evidencia(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)
    if not evidencia.activo:
        raise HTTPException(status.HTTP_409_CONFLICT, "La evidencia está dada de baja")

    guardado = await almacenamiento.guardar_archivo(
        archivo, evidencia.id_caso, solo_imagenes=evidencia.tipo.clave == "IMAGEN"
    )
    registro = ArchivoEvidencia(
        id_evidencia=id_evidencia,
        nombre_original=guardado.nombre_original,
        clave_almacenamiento=guardado.clave,
        tipo_mime=guardado.tipo_mime,
        tamano_bytes=guardado.tamano_bytes,
        hash_sha256=guardado.hash_sha256,
        id_usuario_carga=usuario.id_usuario,
        activo=True,
    )
    db.add(registro)
    evidencia.version += 1
    db.flush()
    registrar_movimiento(
        db,
        evidencia,
        "CARGA_ARCHIVO",
        usuario,
        nuevos={
            "id_archivo": registro.id_archivo,
            "nombre_original": registro.nombre_original,
            "tamano_bytes": registro.tamano_bytes,
            "hash_sha256": registro.hash_sha256,
        },
        accion_bitacora="CARGAR_ARCHIVO_EVIDENCIA",
    )
    db.commit()
    db.refresh(registro)
    return ok(archivo_a_dict(registro), "Archivo cargado y hash SHA-256 calculado")


@router.get("/archivos/{id_archivo}/verificacion")
def verificar_integridad(
    id_archivo: int,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    archivo = _archivo(db, id_archivo)
    evidencia = archivo.evidencia
    verificar_lectura(db, usuario, evidencia.id_caso)
    hash_actual = almacenamiento.calcular_hash(archivo.clave_almacenamiento)
    integro = hash_actual == archivo.hash_sha256
    registrar_movimiento(
        db,
        evidencia,
        "VERIFICACION_HASH",
        usuario,
        nuevos={
            "id_archivo": id_archivo,
            "integro": integro,
            "hash_actual": hash_actual,
        },
        accion_bitacora="VERIFICAR_HASH_ARCHIVO",
    )
    db.commit()
    return ok(
        {
            "id_archivo": id_archivo,
            "integro": integro,
            "hash_registrado": archivo.hash_sha256,
            "hash_actual": hash_actual,
        },
        "Integridad verificada" if integro else "ALERTA: el archivo fue alterado",
    )


@router.get("/archivos/{id_archivo}/descarga")
def descargar_archivo(
    id_archivo: int,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    """Descarga con sesión; antes de entregarlo se comprueba el hash. Si no
    coincide, no se entrega y queda registrado en la custodia."""
    archivo = _archivo(db, id_archivo)
    evidencia = archivo.evidencia
    verificar_lectura(db, usuario, evidencia.id_caso)
    hash_actual = almacenamiento.calcular_hash(archivo.clave_almacenamiento)
    if hash_actual != archivo.hash_sha256:
        registrar_movimiento(
            db,
            evidencia,
            "VERIFICACION_HASH",
            usuario,
            nuevos={
                "id_archivo": id_archivo,
                "integro": False,
                "hash_actual": hash_actual,
            },
            motivo="Descarga bloqueada: hash distinto al registrado",
            accion_bitacora="ALERTA_INTEGRIDAD_ARCHIVO",
        )
        db.commit()
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "El archivo no coincide con su hash SHA-256 registrado; descarga bloqueada",
        )
    registrar_movimiento(
        db,
        evidencia,
        "DESCARGA_ARCHIVO",
        usuario,
        nuevos={"id_archivo": id_archivo, "hash_sha256": hash_actual},
        accion_bitacora="DESCARGAR_ARCHIVO_EVIDENCIA",
    )
    db.commit()
    return FileResponse(
        almacenamiento.ruta_archivo(archivo.clave_almacenamiento),
        media_type=archivo.tipo_mime,
        filename=archivo.nombre_original,
        headers={"X-Hash-SHA256": archivo.hash_sha256, "Cache-Control": "no-store"},
    )


__all__ = ["router", "registrar_bitacora"]
