"""Cadena de custodia (solo inserción) y bitácora común."""

import ipaddress
import json
from typing import Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models_evidencias import Evidencia, MovimientoCustodia


def ip_valida(valor: Optional[str]) -> Optional[str]:
    try:
        return str(ipaddress.ip_address(valor))
    except (TypeError, ValueError):
        return None


def registrar_bitacora(
    db: Session,
    usuario,
    accion: str,
    entidad: str,
    id_entidad,
    id_caso: Optional[int] = None,
    detalle: Optional[dict] = None,
    ip: Optional[str] = None,
) -> None:
    """Escribe en bitacora_auditoria (V202611160002), sin commit."""
    db.execute(
        text(
            "INSERT INTO bitacora_auditoria (id_usuario, modulo, accion, entidad,"
            " id_entidad, id_caso, detalle, ip_origen) VALUES (:u, 'CAPTURISTA',"
            " :a, :e, :i, :c, CAST(:d AS jsonb), CAST(:ip AS inet))"
        ),
        {
            "u": usuario.id_usuario,
            "a": accion,
            "e": entidad,
            "i": None if id_entidad is None else str(id_entidad),
            "c": id_caso,
            "d": json.dumps(detalle or {}, default=str),
            "ip": ip_valida(ip),
        },
    )


def registrar_movimiento(
    db: Session,
    evidencia: Evidencia,
    accion: str,
    usuario,
    anteriores: Optional[dict] = None,
    nuevos: Optional[dict] = None,
    motivo: Optional[str] = None,
    accion_bitacora: Optional[str] = None,
    ip: Optional[str] = None,
) -> None:
    """Custodia y bitácora en la misma transacción (sin commit)."""
    db.add(
        MovimientoCustodia(
            id_evidencia=evidencia.id_evidencia,
            accion=accion,
            version=evidencia.version,
            datos_anteriores=anteriores,
            datos_nuevos=nuevos,
            motivo=motivo,
            id_usuario=usuario.id_usuario,
            ip_origen=ip_valida(ip),
        )
    )
    registrar_bitacora(
        db,
        usuario,
        accion_bitacora or accion,
        "evidencias",
        evidencia.id_evidencia,
        evidencia.id_caso,
        {"version": evidencia.version, "motivo": motivo},
        ip,
    )
