import re
import unicodedata
from typing import Optional

from fastapi import HTTPException

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def limpiar_texto(valor: Optional[str], maximo: int) -> Optional[str]:
    """Quita caracteres de control y espacios sobrantes."""
    if valor is None:
        return None
    return _CONTROL.sub("", valor).strip()[:maximo]


def validar_tipo_relacion(valor: str) -> str:
    """Normaliza a MAYUSCULAS_CON_GUION_BAJO (p. ej. 'pertenece a')."""
    sin_acentos = unicodedata.normalize("NFKD", valor or "")
    sin_acentos = sin_acentos.encode("ascii", "ignore").decode()
    tipo = re.sub(r"[\s\-]+", "_", sin_acentos.strip()).upper()
    if not re.fullmatch(r"[A-Z0-9_]{3,50}", tipo):
        raise HTTPException(422, "tipo_relacion no válido")
    return tipo


# Reglas por tipo de campo del catálogo (cap_tipos_entidad.atributos)
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_DOMINIO = re.compile(r"^(?=.{1,253}$)([a-z0-9-]{1,63}\.)+[a-z]{2,63}$", re.I)
_TEL = re.compile(r"^\+?[0-9]{7,15}$")


def validar_valor(campo: dict, valor) -> None:
    import ipaddress

    nombre, tipo = campo["nombre"], campo.get("tipo", "texto")
    if tipo in ("texto", "texto_largo") and not isinstance(valor, str):
        raise HTTPException(422, f"'{nombre}' debe ser texto")
    if tipo == "correo" and not (isinstance(valor, str) and _EMAIL.match(valor)):
        raise HTTPException(422, f"'{nombre}': correo electrónico no válido")
    if tipo == "dominio" and not (isinstance(valor, str) and _DOMINIO.match(valor)):
        raise HTTPException(422, f"'{nombre}': dominio no válido")
    if tipo == "telefono" and not (
        isinstance(valor, str) and _TEL.match(valor.replace(" ", ""))
    ):
        raise HTTPException(
            422, f"'{nombre}': teléfono no válido (formato +521234567890)"
        )
    if tipo == "ip":
        try:
            ipaddress.ip_address(valor)
        except ValueError:
            raise HTTPException(422, f"'{nombre}': IP no válida") from None
    if tipo == "url" and not (
        isinstance(valor, str) and re.match(r"^https?://\S+$", valor)
    ):
        raise HTTPException(422, f"'{nombre}': URL no válida")
    if tipo == "numero" and (
        isinstance(valor, bool) or not isinstance(valor, (int, float))
    ):
        raise HTTPException(422, f"'{nombre}' debe ser numérico")
    if tipo == "booleano" and not isinstance(valor, bool):
        raise HTTPException(422, f"'{nombre}' debe ser verdadero o falso")
    if tipo == "seleccion" and campo.get("opciones") and valor not in campo["opciones"]:
        raise HTTPException(
            422, f"'{nombre}' debe ser uno de: {', '.join(campo['opciones'])}"
        )
