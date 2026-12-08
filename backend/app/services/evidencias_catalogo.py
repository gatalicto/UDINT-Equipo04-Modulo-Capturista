"""Catálogo de tipos de entidad leído de la migración del Equipo 4.

La migración SQL es la única fuente de verdad; este lector permite sembrar el
catálogo en SQLite (pruebas y demo local) sin duplicar las definiciones.
"""

import json
import re
from pathlib import Path

# backend/app/services/evidencias_catalogo.py -> raíz del repositorio
MIGRACION = (
    Path(__file__).resolve().parents[3]
    / "V202611250401__eq04_capturista_evidencias.sql"
)
_FILA = re.compile(
    r"\('(?P<clave>[A-Z_]+)', '(?P<nombre>[^']*)', '(?P<descripcion>[^']*)', "
    r"'(?P<atributos>\[.*?\])', (?P<archivo>TRUE|FALSE)\)",
    re.DOTALL,
)


def tipos_de_migracion() -> list[dict]:
    texto = MIGRACION.read_text(encoding="utf-8")
    return [
        {
            "clave": m["clave"],
            "nombre": m["nombre"],
            "descripcion": m["descripcion"],
            "atributos": json.loads(m["atributos"]),
            "requiere_archivo": m["archivo"] == "TRUE",
        }
        for m in _FILA.finditer(texto)
    ]
