"""Conversión de modelos a los esquemas del contrato OpenAPI v1.1.0."""

from typing import Optional

from app.models_evidencias import Evidencia, RelacionEvidencia
from app.services.evidencias_plantillas import (
    clasificar_metadatos_plantilla,
    definicion_plantilla_objeto,
)


def iso(valor):
    return valor.isoformat() if valor else None


def etiqueta_a_dict(e) -> dict:
    return {"id_etiqueta": e.id_etiqueta, "nombre": e.nombre, "color": e.color}


def archivo_a_dict(a) -> dict:
    return {
        "id_archivo": a.id_archivo,
        "id_evidencia": a.id_evidencia,
        "nombre_original": a.nombre_original,
        "tipo_mime": a.tipo_mime,
        "tamano_bytes": a.tamano_bytes,
        "hash_sha256": a.hash_sha256,
        "id_usuario_carga": a.id_usuario_carga,
        "fecha_carga": iso(a.fecha_carga),
        "url_descarga": f"/api/v1/capturista/archivos/{a.id_archivo}/descarga",
    }


def relacion_a_dict(r: RelacionEvidencia, id_evidencia: int) -> dict:
    """Relación vista desde id_evidencia (SALIENTE si es el origen)."""
    saliente = r.id_evidencia_origen == id_evidencia
    otra = r.destino if saliente else r.origen
    return {
        "id_relacion": r.id_relacion,
        "id_evidencia_origen": r.id_evidencia_origen,
        "id_evidencia_destino": r.id_evidencia_destino,
        "tipo_relacion": r.tipo_relacion,
        "descripcion": r.descripcion,
        "id_usuario": r.id_usuario,
        "fecha_registro": iso(r.fecha_registro),
        "direccion": "SALIENTE" if saliente else "ENTRANTE",
        "evidencia_relacionada": {
            "id_evidencia": otra.id_evidencia,
            "tipo": otra.tipo.clave,
            "valor_principal": otra.valor_principal,
        },
    }


def _referencia_plantilla_evidencia(e: Evidencia) -> dict:
    """Devuelve la referencia de plantilla sin enmascarar metadatos dañados."""
    estado, meta = clasificar_metadatos_plantilla(e.atributos)
    if estado == "CATALOGO_LOCAL":
        return {"origen": "CATALOGO_LOCAL"}
    if estado == "EQUIPO_5" and meta is not None:
        return {"origen": "EQUIPO_5", "id": meta["id"], "version": meta["version"]}
    if estado == "INVALIDA":
        return {"origen": "REFERENCIA_INVALIDA"}
    return {"origen": "SIN_REFERENCIA"}


def evidencia_resumen(e: Evidencia) -> dict:
    return {
        "id_evidencia": e.id_evidencia,
        "id_caso": e.id_caso,
        "tipo": {
            "id_tipo_entidad": e.tipo.id_tipo_entidad,
            "clave": e.tipo.clave,
            "nombre": e.tipo.nombre,
        },
        "valor_principal": e.valor_principal,
        "fuente": e.fuente,
        "herramienta": e.herramienta,
        "fecha_obtencion": iso(e.fecha_obtencion),
        "id_capturista": e.id_capturista,
        "version": e.version,
        "activo": e.activo,
        "fecha_registro": iso(e.fecha_registro),
        "fecha_ultima_modificacion": iso(e.fecha_ultima_modificacion),
        "total_archivos": len(e.archivos),
        "pendiente_archivo": bool(e.tipo.requiere_archivo and not e.archivos),
        "etiquetas": [etiqueta_a_dict(t) for t in e.etiquetas],
        "referencia_plantilla": _referencia_plantilla_evidencia(e),
    }


def atributos_publicos(e: Evidencia) -> dict:
    """Atributos de negocio: la clave técnica _plantilla nunca se expone."""
    return {k: v for k, v in (e.atributos or {}).items() if k != "_plantilla"}


def evidencia_con_contenido(e: Evidencia) -> dict:
    return {**evidencia_resumen(e), "atributos": atributos_publicos(e), "notas": e.notas}


def evidencia_detalle_delegado(db, e: Evidencia) -> dict:
    """Detalle E9: contenido autorizado sin definición de edición ni metadatos internos."""
    return {
        **evidencia_con_contenido(e),
        "archivos": [archivo_a_dict(a) for a in e.archivos],
        "relaciones": _relaciones_visibles(db, e),
    }


def _relaciones_visibles(db, e: Evidencia) -> list[dict]:
    relaciones = (
        db.query(RelacionEvidencia)
        .filter(
            RelacionEvidencia.activo.is_(True),
            (RelacionEvidencia.id_evidencia_origen == e.id_evidencia)
            | (RelacionEvidencia.id_evidencia_destino == e.id_evidencia),
        )
        .order_by(RelacionEvidencia.id_relacion)
        .all()
    )
    return [
        relacion_a_dict(r, e.id_evidencia) for r in relaciones if r.origen.activo and r.destino.activo
    ]


def evidencia_detalle(
    db,
    e: Evidencia,
    definicion_plantilla: Optional[dict] = None,
    edicion_habilitada: bool = True,
    error_plantilla_historica: Optional[str] = None,
) -> dict:
    if definicion_plantilla is None and edicion_habilitada:
        definicion_plantilla = definicion_plantilla_objeto(
            {
                "origen": "CATALOGO_LOCAL",
                "id": None,
                "version": None,
                "clave_tipo": e.tipo.clave,
                "campos": list(e.tipo.atributos or []),
            }
        )
    return {
        **evidencia_con_contenido(e),
        "archivos": [archivo_a_dict(a) for a in e.archivos],
        "relaciones": _relaciones_visibles(db, e),
        "definicion_plantilla": definicion_plantilla,
        "edicion_habilitada": edicion_habilitada,
        "error_plantilla_historica": error_plantilla_historica,
    }
