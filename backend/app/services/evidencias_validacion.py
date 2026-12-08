import hashlib
import os
import uuid
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, UploadFile, status

EVIDENCIAS_DIR = Path(os.getenv("EVIDENCIAS_DIR", "/var/data/udint/evidencias")).resolve()
MAX_FILE_SIZE_BYTES = int(os.getenv("EVIDENCIAS_MAX_BYTES", str(50 * 1024 * 1024)))  # 50 MB

# Firmas binarias (magic bytes) permitidas
FIRMAS_PERMITIDAS: Dict[str, Tuple[bytes, ...]] = {
    "application/pdf": (b"%PDF-",),
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "application/zip": (b"PK\x03\x04", b"PK\x05\x06"),
    "text/plain": (),
    "application/json": (),
}


def asegurar_directorio_evidencias() -> Path:
    EVIDENCIAS_DIR.mkdir(parents=True, exist_ok=True)
    return EVIDENCIAS_DIR


def fusionar_atributos_preservando_plantilla(
    actuales: Optional[Dict[str, Any]],
    nuevos: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Mantiene la integridad histórica de la clave reservada '_plantilla'
    cuando se actualizan respuestas del formulario sin perder versión/esquema.
    """
    base = dict(actuales or {})
    if not nuevos:
        return base

    plantilla_previa = base.get("_plantilla")
    base.update(nuevos)

    if "_plantilla" not in nuevos and plantilla_previa is not None:
        base["_plantilla"] = plantilla_previa
    elif isinstance(plantilla_previa, dict) and isinstance(nuevos.get("_plantilla"), dict):
        combinada = dict(plantilla_previa)
        combinada.update(nuevos["_plantilla"])
        base["_plantilla"] = combinada

    return base


def _validar_firma_binaria(contenido: bytes, mime_type: str) -> None:
    if mime_type not in FIRMAS_PERMITIDAS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Tipo MIME no permitido para evidencia: {mime_type}",
        )
    firmas = FIRMAS_PERMITIDAS[mime_type]
    if firmas and not any(contenido.startswith(sig) for sig in firmas):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La firma binaria del archivo no coincide con el tipo MIME declarado.",
        )
    if mime_type in ("text/plain", "application/json"):
        try:
            contenido.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El archivo de texto/JSON no tiene codificación UTF-8 válida.",
            ) from exc


async def validar_y_guardar_archivo(
    archivo: UploadFile,
    expediente_id: int,
    evidencia_id: int,
) -> Dict[str, Any]:
    contenido = await archivo.read()
    tamano = len(contenido)

    if tamano == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo de evidencia está vacío.",
        )
    if tamano > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El archivo excede el límite permitido ({MAX_FILE_SIZE_BYTES} bytes).",
        )

    mime_type = (archivo.content_type or "application/octet-stream").lower().strip()
    _validar_firma_binaria(contenido, mime_type)

    sha256_hex = hashlib.sha256(contenido).hexdigest()
    extension = Path(archivo.filename or "evidencia.bin").suffix[:16]
    nombre_almacenado = f"{uuid.uuid4().hex}{extension}"

    base_dir = asegurar_directorio_evidencias()
    subruta = Path(f"exp_{expediente_id}") / f"ev_{evidencia_id}"
    destino_dir = (base_dir / subruta).resolve()

    if not str(destino_dir).startswith(str(base_dir)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ruta de almacenamiento inválida.",
        )

    destino_dir.mkdir(parents=True, exist_ok=True)
    destino_archivo = (destino_dir / nombre_almacenado).resolve()
    destino_archivo.write_bytes(contenido)

    return {
        "nombre_original": Path(archivo.filename or nombre_almacenado).name[:255],
        "nombre_almacenado": nombre_almacenado,
        "ruta_relativa": str(subruta / nombre_almacenado),
        "mime_type": mime_type,
        "tamano_bytes": tamano,
        "sha256": sha256_hex,
    }


def resolver_ruta_segura(ruta_relativa: str) -> Path:
    base_dir = asegurar_directorio_evidencias()
    ruta_absoluta = (base_dir / ruta_relativa).resolve()
    if not str(ruta_absoluta).startswith(str(base_dir)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ruta de archivo fuera de EVIDENCIAS_DIR.",
        )
    return ruta_absoluta


def calcular_sha256_archivo(ruta_absoluta: Path) -> str:
    if not ruta_absoluta.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El archivo físico no existe en EVIDENCIAS_DIR.",
        )
    hasher = hashlib.sha256()
    with ruta_absoluta.open("rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            hasher.update(bloque)
    return hasher.hexdigest()
