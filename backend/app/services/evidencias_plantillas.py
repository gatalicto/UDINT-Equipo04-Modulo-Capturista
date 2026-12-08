from typing import Any, Dict, List

# Normalización de tipos de datos de Equipo 5 al catálogo local v0.3 del Módulo Capturista
EQUIVALENCIAS_TIPOS_DATO: Dict[str, str] = {
    "string": "texto",
    "text": "texto",
    "textarea": "texto",
    "integer": "numero",
    "int": "numero",
    "float": "numero",
    "decimal": "numero",
    "number": "numero",
    "boolean": "booleano",
    "bool": "booleano",
    "date": "fecha",
    "datetime": "fecha_hora",
    "email": "correo",
    "select": "opcion",
    "enum": "opcion",
    "file": "archivo",
}


def normalizar_tipo_dato_e5(tipo_origen: str) -> str:
    clave = (tipo_origen or "texto").strip().lower()
    return EQUIVALENCIAS_TIPOS_DATO.get(clave, clave)


def adaptar_definicion_plantilla_e5(definicion: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convierte una definición de plantilla recibida desde Equipo 5 al formato local v0.3
    preservando los campos originales para trazabilidad histórica.
    """
    campos_adaptados: List[Dict[str, Any]] = []
    for campo in definicion.get("campos", []):
        tipo_orig = campo.get("tipo") or campo.get("type") or "texto"
        campos_adaptados.append(
            {
                "nombre": campo.get("nombre") or campo.get("name"),
                "etiqueta": campo.get("etiqueta") or campo.get("label") or campo.get("nombre"),
                "tipo": normalizar_tipo_dato_e5(tipo_orig),
                "tipo_origen": tipo_orig,
                "requerido": bool(campo.get("requerido", campo.get("required", False))),
                "opciones": campo.get("opciones") or campo.get("options") or [],
            }
        )

    return {
        "plantilla_id": definicion.get("id") or definicion.get("plantilla_id"),
        "codigo": definicion.get("codigo"),
        "version": str(definicion.get("version", "1.0")),
        "catalogo_local": "v0.3",
        "campos": campos_adaptados,
    }


def validar_atributos_contra_plantilla(
    atributos: Dict[str, Any],
    definicion_adaptada: Dict[str, Any],
    *,
    modo_historico: bool = True,
) -> Dict[str, Any]:
    """
    Valida atributos dinámicos sin destruir campos históricos de versiones previas
    cuando modo_historico=True.
    """
    resultado = dict(atributos or {})
    campos = definicion_adaptada.get("campos", [])
    faltantes = [
        c["nombre"]
        for c in campos
        if c.get("requerido") and c.get("nombre") and resultado.get(c["nombre"]) in (None, "")
    ]
    if faltantes and not modo_historico:
        raise ValueError(f"Faltan campos obligatorios de la plantilla: {', '.join(faltantes)}")

    meta_plantilla = dict(resultado.get("_plantilla") or {})
    meta_plantilla.setdefault("plantilla_id", definicion_adaptada.get("plantilla_id"))
    meta_plantilla.setdefault("codigo", definicion_adaptada.get("codigo"))
    meta_plantilla.setdefault("version", definicion_adaptada.get("version"))
    meta_plantilla["catalogo_local"] = definicion_adaptada.get("catalogo_local", "v0.3")
    resultado["_plantilla"] = meta_plantilla
    return resultado
