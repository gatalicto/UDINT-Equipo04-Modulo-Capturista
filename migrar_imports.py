"""Convierte los imports viejos (app.capturista.*) a la estructura aprobada.

Uso:  python migrar_imports.py archivo1.py archivo2.py ...
Modifica los archivos en su lugar e imprime qué cambió. Revisen el resultado.
"""

import re
import sys

MAPA = {
    "app.capturista.models": "app.models_evidencias",
    "app.capturista.schemas": "app.schemas_evidencias",
    "app.capturista.seguridad": "app.services.evidencias_seguridad",
    "app.capturista.config": "app.services.evidencias_config",
    "app.capturista.respuestas": "app.services.evidencias_respuestas",
    "app.capturista.catalogo": "app.services.evidencias_catalogo",
    "app.capturista.semilla": "app.services.evidencias_semilla",
    "app.capturista.services.almacenamiento": "app.services.evidencias_almacenamiento",
    "app.capturista.services.custodia": "app.services.evidencias_custodia",
    "app.capturista.services.plantillas": "app.services.evidencias_plantillas",
    "app.capturista.services.serializacion": "app.services.evidencias_serializacion",
    "app.capturista.services.validacion": "app.services.evidencias_validacion",
    "app.capturista.routers.evidencias": "app.routers.evidencias",
    "app.capturista.routers.archivos": "app.routers.archivos_evidencia",
    "app.capturista.routers.relaciones": "app.routers.relaciones",
    "app.capturista.routers.casos_asignados": "app.routers.casos_asignados",
    "app.capturista.routers.integracion": "app.routers.evidencias_integracion",
    "app.capturista.database": "app.database",
}
ESPECIALES = {
    "from app.capturista.services import plantillas":
        "from app.services import evidencias_plantillas as plantillas",
    "from app.capturista.services import almacenamiento":
        "from app.services import evidencias_almacenamiento as almacenamiento",
}
COMUNES = ("Caso", "AsignacionCaso", "BitacoraAuditoria")

for ruta in sys.argv[1:]:
    texto = original = open(ruta, encoding="utf-8").read()
    for viejo, nuevo in ESPECIALES.items():
        texto = texto.replace(viejo, nuevo)
    for viejo, nuevo in sorted(MAPA.items(), key=lambda par: -len(par[0])):
        texto = re.sub(r"\b" + re.escape(viejo) + r"\b", nuevo, texto)
    if texto != original:
        open(ruta, "w", encoding="utf-8").write(texto)
        print(f"actualizado: {ruta}")
    usados = [m for m in COMUNES if re.search(rf"from app\.models_evidencias import[^\n]*\b{m}\b", texto)]
    if usados:
        print(f"  ATENCIÓN {ruta}: importe {', '.join(usados)} de app.models (central), no de models_evidencias")
    if re.search(r"from app\.models_evidencias import[^\n]*\bUsuario\b", texto):
        print(f"  ATENCIÓN {ruta}: ya no existe el modelo Usuario; los ids de usuario son enteros")
