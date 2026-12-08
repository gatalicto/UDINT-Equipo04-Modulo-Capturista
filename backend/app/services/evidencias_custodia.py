from typing import Any, Dict, Optional
from fastapi import Request
from sqlalchemy.orm import Session

from app.models_evidencias import CadenaCustodia


def extraer_ip_origen(request: Optional[Request]) -> Optional[str]:
    if request is None:
        return None
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return None


def registrar_movimiento_custodia(
    db: Session,
    *,
    evidencia_id: int,
    accion: str,
    version: int,
    motivo: str,
    datos_anteriores: Optional[Dict[str, Any]] = None,
    datos_nuevos: Optional[Dict[str, Any]] = None,
    archivo_id: Optional[int] = None,
    usuario_id: Optional[int] = None,
    origen_servicio: Optional[str] = None,
    request: Optional[Request] = None,
) -> CadenaCustodia:
    """
    Inserción única (append-only) en cap_cadena_custodia.
    Nunca actualiza ni elimina registros históricos.
    """
    registro = CadenaCustodia(
        evidencia_id=evidencia_id,
        archivo_id=archivo_id,
        accion=accion,
        version=version,
        motivo=motivo,
        datos_anteriores=datos_anteriores,
        datos_nuevos=datos_nuevos,
        usuario_id=usuario_id,
        origen_servicio=origen_servicio,
        ip_origen=extraer_ip_origen(request),
    )
    db.add(registro)
    db.flush()
    return registro
