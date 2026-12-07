"""Seguridad del módulo Capturista sobre auth_jwt (Eq 1/2).

Pendiente Eq 2/Juan: rol definitivo desde BD (hoy sale del JWT).
"""

from dataclasses import dataclass

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app import auth_jwt
from app.models import AsignacionCaso, Caso

ESCRITURA_ESTATUS = ("ABIERTO", "EN INVESTIGACION")


@dataclass(frozen=True)
class UsuarioActual:
    id_usuario: int
    rol: str


def obtener_usuario_actual(
    payload: dict = Depends(auth_jwt.obtener_usuario_actual),
) -> UsuarioActual:
    """Identidad de la interfaz central (E1/E2); no se decodifica aquí."""
    return UsuarioActual(int(payload["id_usuario"]), str(payload["rol"]).upper())


def exigir_rol_directo(usuario: UsuarioActual) -> None:
    """CONSULTOR (Eq 7) y SERVICIO (Eq 9) quedan denegados hasta acordarse."""
    if usuario.rol not in {"ADMINISTRADOR", "CAPTURISTA"}:
        raise HTTPException(403, "Rol sin permiso para esta operación")


def _caso(db: Session, id_caso: int) -> Caso:
    caso = db.get(Caso, id_caso)
    if not caso:
        raise HTTPException(404, "Caso no encontrado")
    return caso


def roles_en_caso(db: Session, id_usuario: int, id_caso: int) -> set[str]:
    filas = (
        db.query(AsignacionCaso.rol_en_caso)
        .filter(
            AsignacionCaso.id_caso == id_caso,
            AsignacionCaso.id_usuario == id_usuario,
            AsignacionCaso.activo.is_(True),
        )
        .all()
    )
    return {f[0] for f in filas}


def verificar_lectura(db: Session, usuario: UsuarioActual, id_caso: int) -> None:
    exigir_rol_directo(usuario)
    _caso(db, id_caso)
    if usuario.rol == "ADMINISTRADOR":
        return
    if not roles_en_caso(db, usuario.id_usuario, id_caso):
        raise HTTPException(403, "No tiene asignado este caso")


def verificar_escritura(db: Session, usuario: UsuarioActual, id_caso: int) -> None:
    """ADMIN global o CAPTURISTA asignado como CAPTURISTA; caso abierto."""
    exigir_rol_directo(usuario)
    caso = _caso(db, id_caso)
    if usuario.rol != "ADMINISTRADOR":
        roles = roles_en_caso(db, usuario.id_usuario, id_caso)
        if "CAPTURISTA" not in roles:
            raise HTTPException(403, "No tiene asignado este caso como CAPTURISTA")
    if caso.estatus not in ESCRITURA_ESTATUS:
        raise HTTPException(409, f"El caso está {caso.estatus}; solo lectura")
