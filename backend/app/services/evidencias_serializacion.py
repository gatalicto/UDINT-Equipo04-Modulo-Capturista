from typing import Any, Dict
from app.models_evidencias import Evidencia


def serializar_evidencia_detalle(evidencia: Evidencia) -> Dict[str, Any]:
    """
    Proyección estructurada de detalle de evidencia separando campos de negocio
    y metadatos históricos de plantilla ('_plantilla') para consumo del frontend y E9.
    """
    atributos_raw = dict(evidencia.atributos or {})
    meta_plantilla = atributos_raw.get("_plantilla")
    campos_dinamicos = {k: v for k, v in atributos_raw.items() if k != "_plantilla"}

    return {
        "id": evidencia.id,
        "folio": evidencia.folio,
        "expediente_id": evidencia.expediente_id,
        "titulo": evidencia.titulo,
        "descripcion": evidencia.descripcion,
        "tipo_evidencia": evidencia.tipo_evidencia,
        "estado": evidencia.estado,
        "version": evidencia.version,
        "activo": evidencia.activo,
        "plantilla": meta_plantilla,
        "campos": campos_dinamicos,
        "atributos": atributos_raw,
        "archivos_activos": [
            {
                "id": a.id,
                "nombre_original": a.nombre_original,
                "mime_type": a.mime_type,
                "tamano_bytes": a.tamano_bytes,
                "sha256": a.sha256,
                "creado_en": a.creado_en.isoformat() if a.creado_en else None,
            }
            for a in (evidencia.archivos or [])
            if a.activo
        ],
    }
