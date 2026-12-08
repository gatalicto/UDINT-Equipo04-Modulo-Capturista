"""Adaptador de plantillas OSINT del Equipo 5 (RF-04.08).

Rutas confirmadas de Equipo 5:
  - GET /api/v1/plantillas
  - GET /api/v1/plantillas/{id}
  - GET /api/v1/plantillas/{id}/versiones/{version}

Reglas de negocio:
  1. Reenvía el JWT del usuario autenticado al consultar Equipo 5.
  2. Normaliza PlantillaDetalle (campos[]) al formato del catálogo v0.3 de E4
     (equivalencias, campos múltiples, opciones {valor, etiqueta}, obligatoriedad
     y tipos de datos).
  3. Mantiene los 12 tipos de entidad de cap_tipos_entidad y el catálogo local
     como respaldo en consultas y altas.
  4. Al registrar con plantilla de E5, guarda metadatos en atributos["_plantilla"]
     ({"origen": "EQUIPO_5", "id": ..., "version": ...}) desde el backend,
     separados de evidencias.version y protegidos contra manipulación del cliente.
  5. En edición ordinaria (PUT), exige recuperar /plantillas/{id}/versiones/{version}.
     Si falla (404 o indisponibilidad), bloquea la edición (HTTP 409) para evitar
     pérdida de atributos históricos; NUNCA sustituye silenciosamente con el
     respaldo local.
"""

from __future__ import annotations

import logging
import os
from copy import deepcopy
from typing import Any, Optional

import httpx
from fastapi import HTTPException, status

from app.models_evidencias import TipoEntidad

log = logging.getLogger(__name__)

CLAVE_META_PLANTILLA = "_plantilla"

# Campos institucionales que E5 incluye en sus plantillas (a veces obligatorios, ocultos y de
# solo lectura). Ya existen como columnas del modelo (evidencias.id_caso, id_capturista) o se
# derivan del caso (numero_caso): los asigna el backend desde la sesión/ruta, nunca el cliente,
# y NO se guardan en evidencias.atributos.
CAMPOS_INSTITUCIONALES = frozenset({"id_caso", "numero_caso", "id_capturista"})


def es_campo_institucional(campo: dict[str, Any]) -> bool:
    """True si el campo es institucional (bandera de la normalización o nombre reservado)."""
    nombre = str(campo.get("nombre") or "").strip().lower()
    return bool(campo.get("institucional")) or nombre in CAMPOS_INSTITUCIONALES

# Equivalencias de tipos de datos E5 -> Catálogo v0.3 de Equipo 4
EQUIVALENCIAS_TIPOS_DATO: dict[str, str] = {
    "string": "texto",
    "texto": "texto",
    "text": "texto_largo",
    "textarea": "texto_largo",
    "texto_largo": "texto_largo",
    "integer": "numero",
    "int": "numero",
    "number": "numero",
    "decimal": "numero",
    "float": "numero",
    "numero": "numero",
    "boolean": "booleano",
    "bool": "booleano",
    "booleano": "booleano",
    "date": "fecha",
    "fecha": "fecha",
    "datetime": "fecha",
    "fecha_hora": "fecha",
    "select": "seleccion",
    "enum": "seleccion",
    "seleccion": "seleccion",
    "multiselect": "seleccion_multiple",
    "seleccion_multiple": "seleccion_multiple",
    "email": "correo",
    "correo": "correo",
    "phone": "telefono",
    "telefono": "telefono",
    "domain": "dominio",
    "dominio": "dominio",
    "ip": "ip",
    "url": "url",
    "uri": "url",
}


class ErrorPlantillaHistorica(Exception):
    """Se lanza cuando no puede recuperarse una versión histórica de plantilla."""

    def __init__(self, detalle: str, codigo_http: int = status.HTTP_409_CONFLICT):
        self.detalle = detalle
        self.codigo_http = codigo_http
        super().__init__(detalle)


def _base_url_plantillas() -> str:
    """Devuelve la URL base hacia /api/v1/plantillas de E5 o cadena vacía si no aplica."""
    raw = (
        os.getenv("PLANTILLAS_URL")
        or os.getenv("EQUIPO5_API_URL")
        or ""
    ).strip().rstrip("/")
    if not raw:
        return ""
    if raw.endswith("/plantillas"):
        return raw
    return f"{raw}/plantillas"


def _timeout_segundos() -> float:
    try:
        return float(os.getenv("PLANTILLAS_TIMEOUT_SECONDS", "5.0"))
    except ValueError:
        return 5.0


def _headers_e5(auth_header: Optional[str]) -> dict[str, str]:
    headers = {"Accept": "application/json"}
    if auth_header:
        token = auth_header.strip()
        if not token.lower().startswith("bearer "):
            token = f"Bearer {token}"
        headers["Authorization"] = token
    return headers


# ---------------------------------------------------------------------------
# 1. Cliente HTTP hacia Equipo 5
# ---------------------------------------------------------------------------


def consultar_listado_e5(auth_header: Optional[str]) -> list[dict[str, Any]]:
    """Consulta GET /api/v1/plantillas en E5 usando el JWT del usuario."""
    base = _base_url_plantillas()
    if not base:
        return []
    try:
        with httpx.Client(timeout=_timeout_segundos()) as client:
            resp = client.get(base, headers=_headers_e5(auth_header))
            if resp.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
                raise HTTPException(resp.status_code, "Equipo 5 rechazó la consulta de plantillas")
            resp.raise_for_status()
            payload = resp.json()
            if isinstance(payload, list):
                return payload
            if isinstance(payload, dict):
                data = payload.get("data", payload.get("items", []))
                return data if isinstance(data, list) else []
            return []
    except (httpx.HTTPError, ValueError) as exc:
        log.warning("No se pudo consultar listado de plantillas de E5: %s", exc)
        return []


def consultar_detalle_e5(
    plantilla_id: str,
    auth_header: Optional[str],
    version: Optional[int] = None,
) -> Optional[dict[str, Any]]:
    """Consulta GET /api/v1/plantillas/{id} o /plantillas/{id}/versiones/{version}.

    Retorna None si E5 devuelve HTTP 404 (ErrorResponse {error, codigo}) o fallo de red.
    """
    base = _base_url_plantillas()
    if not base or not plantilla_id:
        return None

    if version is not None:
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            return None
        url = f"{base}/{plantilla_id}/versiones/{version}"
    else:
        url = f"{base}/{plantilla_id}"

    try:
        with httpx.Client(timeout=_timeout_segundos()) as client:
            resp = client.get(url, headers=_headers_e5(auth_header))
            if resp.status_code == status.HTTP_404_NOT_FOUND:
                return None
            if resp.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
                # Nunca se oculta una falla de autorización con respaldo local
                raise HTTPException(resp.status_code, "Equipo 5 rechazó la consulta de plantillas")
            resp.raise_for_status()
            payload = resp.json()
            if isinstance(payload, dict):
                inner = payload.get("data")
                return inner if isinstance(inner, dict) else payload
            return None
    except (httpx.HTTPError, ValueError) as exc:
        log.warning(
            "Error consultando plantilla E5 '%s' (version=%s): %s",
            plantilla_id,
            version,
            exc,
        )
        return None


# ---------------------------------------------------------------------------
# 2. Normalización de PlantillaDetalle (E5) -> Catálogo v0.3 (E4)
# ---------------------------------------------------------------------------


def _normalizar_opciones(opciones_raw: Any) -> list[dict[str, str]]:
    """Normaliza opciones a formato estándar [{valor, etiqueta}] del catálogo v0.3."""
    if not isinstance(opciones_raw, list):
        return []
    normalizadas: list[dict[str, str]] = []
    for op in opciones_raw:
        if isinstance(op, dict):
            valor = op.get("valor") if op.get("valor") is not None else op.get("value")
            if valor is None:
                valor = op.get("id")
            if valor is None:
                continue
            valor_str = str(valor).strip()
            if not valor_str:
                continue
            etiqueta = (
                op.get("etiqueta")
                or op.get("label")
                or op.get("nombre")
                or valor_str
            )
            normalizadas.append({"valor": valor_str, "etiqueta": str(etiqueta).strip()})
        elif isinstance(op, (str, int, float)):
            texto = str(op).strip()
            if texto:
                normalizadas.append({"valor": texto, "etiqueta": texto})
    return normalizadas


def _version_valida(valor: Any) -> Optional[int]:
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor if valor >= 1 else None
    if isinstance(valor, str) and valor.strip().isdigit():
        n = int(valor.strip())
        return n if n >= 1 else None
    return None


def plantilla_e5_completa(norm: dict[str, Any]) -> bool:
    """True si E5 envió id, versión válida y tipo: lo necesario para demostrar coincidencia."""
    return bool(
        norm.get("id_explicito") and norm.get("clave_tipo_explicita") and norm.get("version")
    )


def homologar_campo(campo: dict[str, Any]) -> dict[str, Any]:
    """opciones -> valores canónicos (str); opciones_detalle -> [{valor, etiqueta}]."""
    c = dict(campo)
    detalle = _normalizar_opciones(c.get("opciones_detalle") or c.get("opciones"))
    if detalle:
        c["opciones"] = [o["valor"] for o in detalle]
        c["opciones_detalle"] = detalle
    return c


def homologar_campos(campos: Optional[list]) -> list[dict[str, Any]]:
    return [homologar_campo(c) for c in (campos or []) if isinstance(c, dict)]


def definicion_plantilla_objeto(plantilla: dict[str, Any]) -> dict[str, Any]:
    """Estructura homologada con Moi: {origen, id, version, clave_tipo, campos}."""
    return {
        "origen": plantilla.get("origen"),
        "id": plantilla.get("id"),
        "version": plantilla.get("version"),
        "clave_tipo": plantilla.get("clave_tipo"),
        "campos": homologar_campos(plantilla.get("campos")),
    }


def _plantilla_local(tipo: TipoEntidad) -> dict[str, Any]:
    return {
        "id": tipo.clave.lower(),
        "clave_tipo": tipo.clave,
        "nombre": tipo.nombre,
        "version": 1,
        "origen": "CATALOGO_LOCAL",
        "campos": homologar_campos(list(tipo.atributos or [])),
    }


def normalizar_plantilla_e5(
    plantilla_e5: dict[str, Any],
    clave_tipo_fallback: Optional[str] = None,
) -> dict[str, Any]:
    """Convierte PlantillaDetalle de E5 al esquema interno del catálogo v0.3."""
    campos_raw = plantilla_e5.get("campos") or []
    campos_norm: list[dict[str, Any]] = []

    for idx, campo in enumerate(campos_raw):
        if not isinstance(campo, dict):
            continue
        nombre = str(
            campo.get("nombre") or campo.get("clave") or campo.get("id") or ""
        ).strip()
        if not nombre:
            continue

        tipo_raw = str(
            campo.get("tipo_dato") or campo.get("tipo") or campo.get("type") or "texto"
        ).strip().lower()
        tipo_v03 = EQUIVALENCIAS_TIPOS_DATO.get(tipo_raw, "texto")
        sin_equivalencia = tipo_raw not in EQUIVALENCIAS_TIPOS_DATO
        if sin_equivalencia:
            # Pendiente: tabla de equivalencias de E5 (lista, vinculo, evidencia, validacion).
            log.warning("tipo_dato '%s' de E5 sin equivalencia v0.3; se trata como texto", tipo_raw)

        requerido = bool(
            campo.get("requerido")
            if "requerido" in campo
            else campo.get("obligatorio", campo.get("required", False))
        )
        multiple = bool(campo.get("multiple") or campo.get("es_multiple", False))
        principal = bool(campo.get("principal") or campo.get("es_principal", False))

        campo_norm: dict[str, Any] = {
            "nombre": nombre,
            "etiqueta": str(
                campo.get("etiqueta") or campo.get("label") or nombre
            ).strip(),
            "tipo": tipo_v03,
            "requerido": requerido,
            "obligatorio": requerido,
            "multiple": multiple,
            "principal": principal,
        }

        opciones = _normalizar_opciones(campo.get("opciones") or campo.get("options"))
        if opciones:
            campo_norm["opciones"] = [o["valor"] for o in opciones]
            campo_norm["opciones_detalle"] = opciones
        for extra in ("solo_lectura", "oculto", "seccion", "orden"):
            if extra in campo:
                campo_norm[extra] = campo[extra]
        if campo.get("placeholder"):
            campo_norm["placeholder"] = str(campo["placeholder"])
        if campo.get("ayuda") or campo.get("descripcion"):
            campo_norm["ayuda"] = str(campo.get("ayuda") or campo.get("descripcion"))

        if sin_equivalencia:
            campo_norm["tipo_origen_e5"] = tipo_raw
        if nombre.lower() in CAMPOS_INSTITUCIONALES:
            # Lo aporta el sistema: el formulario no debe pedirlo ni el alta exigirlo.
            campo_norm.update(
                institucional=True,
                oculto=True,
                solo_lectura=True,
                requerido=False,
                obligatorio=False,
                principal=False,
            )

        campos_norm.append(campo_norm)

    # El campo principal NO se adivina aquí (nunca "el primer obligatorio"): se determina
    # contra el tipo de entidad con fijar_principal().

    pid_raw = plantilla_e5.get("id") if plantilla_e5.get("id") is not None else plantilla_e5.get("codigo")
    id_explicito = pid_raw is not None and bool(str(pid_raw).strip())
    pid = str(pid_raw).strip() if id_explicito else (clave_tipo_fallback or "").lower()

    clave_raw = plantilla_e5.get("clave_tipo") or plantilla_e5.get("tipo_entidad")
    clave_explicita = bool(clave_raw and str(clave_raw).strip())
    clave_tipo = str(clave_raw or clave_tipo_fallback or pid).strip().upper()

    version = _version_valida(plantilla_e5.get("version"))

    return {
        "id": pid,
        "clave_tipo": clave_tipo,
        "nombre": str(
            plantilla_e5.get("nombre") or plantilla_e5.get("titulo") or pid
        ).strip(),
        "version": version,  # None si E5 no la envió o es inválida (nunca se asume 1)
        "origen": "EQUIPO_5",
        "campos": campos_norm,
        "id_explicito": id_explicito,
        "clave_tipo_explicita": clave_explicita,
    }


def principal_local(tipo: Any) -> Optional[str]:
    """Nombre del atributo principal del catálogo local para ese tipo de entidad."""
    for atributo in getattr(tipo, "atributos", None) or []:
        if isinstance(atributo, dict) and atributo.get("principal"):
            return atributo.get("nombre")
    return None


def fijar_principal(norm: dict[str, Any], tipo: Any) -> dict[str, Any]:
    """Devuelve una copia de la plantilla con exactamente un campo principal, o ninguno.

    Orden: (1) principal explícito de E5; (2) campo con el nombre del principal del catálogo
    local del tipo; (3) único campo cuyo tipo de dato coincide con la clave del tipo de entidad
    (IP, URL, CORREO...). Nunca un campo institucional ni el primer obligatorio: si no hay
    coincidencia, queda sin principal y el llamador bloquea.
    """
    campos = [dict(c) for c in norm.get("campos") or []]
    candidatos = [c for c in campos if not es_campo_institucional(c)]
    elegido = next((c for c in candidatos if c.get("principal")), None)
    if elegido is None:
        nombre_local = principal_local(tipo)
        elegido = next((c for c in candidatos if c.get("nombre") == nombre_local), None)
    if elegido is None:
        clave = str(getattr(tipo, "clave", "")).lower()
        coincidentes = [c for c in candidatos if c.get("tipo") == clave]
        if len(coincidentes) == 1:
            elegido = coincidentes[0]
    for c in campos:
        c["principal"] = c is elegido
    return {**norm, "campos": campos}


def tiene_principal(norm: dict[str, Any]) -> bool:
    return any(c.get("principal") for c in norm.get("campos") or [])


def _candidatos_id_e5(tipo: TipoEntidad, plantilla_id_solicitada: Optional[str] = None) -> list[str]:
    candidatos: list[str] = []
    if plantilla_id_solicitada and plantilla_id_solicitada.strip():
        candidatos.append(plantilla_id_solicitada.strip())
    clave_lower = tipo.clave.lower()
    if clave_lower not in candidatos:
        candidatos.append(clave_lower)
    if tipo.clave not in candidatos:
        candidatos.append(tipo.clave)
    return candidatos


# ---------------------------------------------------------------------------
# 3. Resolución de catálogo vigente vs. evidencia nueva vs. edición histórica
# ---------------------------------------------------------------------------


def construir_catalogo_tipos(
    tipos_locales: list[TipoEntidad],
    auth_header: Optional[str],
) -> list[dict[str, Any]]:
    """Mantiene los 12 tipos de cap_tipos_entidad y superpone definiciones vigentes de E5."""
    remotas_por_clave: dict[str, dict[str, Any]] = {}
    listado = consultar_listado_e5(auth_header)

    for resumen in listado:
        if not isinstance(resumen, dict):
            continue
        pid = str(resumen.get("id") or resumen.get("codigo") or "").strip()
        if not pid:
            continue
        detalle = consultar_detalle_e5(pid, auth_header, version=None)
        if detalle:
            norm = normalizar_plantilla_e5(detalle)
            if not plantilla_e5_completa(norm):
                continue
            remotas_por_clave[norm["clave_tipo"]] = norm
            remotas_por_clave[pid.upper()] = norm

    resultado: list[dict[str, Any]] = []
    for t in tipos_locales:
        remota = remotas_por_clave.get(t.clave.upper())
        if remota:
            remota = fijar_principal(remota, t)
        if remota and remota["campos"] and tiene_principal(remota):
            resultado.append(
                {
                    "id_tipo_entidad": t.id_tipo_entidad,
                    "clave": t.clave,
                    "nombre": t.nombre,
                    "descripcion": t.descripcion,
                    "requiere_archivo": t.requiere_archivo,
                    "campos": homologar_campos(remota["campos"]),
                    "origen_plantilla": "EQUIPO_5",
                    "plantilla_id": remota["id"],
                    "version_plantilla": remota["version"],
                    "referencia_plantilla": {
                        "origen": "EQUIPO_5",
                        "id": remota["id"],
                        "version": remota["version"],
                    },
                }
            )
        else:
            resultado.append(
                {
                    "id_tipo_entidad": t.id_tipo_entidad,
                    "clave": t.clave,
                    "nombre": t.nombre,
                    "descripcion": t.descripcion,
                    "requiere_archivo": t.requiere_archivo,
                    "campos": homologar_campos(list(t.atributos or [])),
                    "origen_plantilla": "CATALOGO_LOCAL",
                    "plantilla_id": None,
                    "version_plantilla": None,
                    "referencia_plantilla": {"origen": "CATALOGO_LOCAL"},
                }
            )
    return resultado


def _conflicto(codigo: str, mensaje: str, http: int = status.HTTP_409_CONFLICT, **extra) -> HTTPException:
    return HTTPException(http, {"codigo": codigo, "mensaje": mensaje, **extra})


def resolver_plantilla_creacion(
    tipo: TipoEntidad,
    auth_header: Optional[str],
    plantilla_id_e5: Optional[str] = None,
    referencia: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """POST /casos/{id}/evidencias.

    - Con referencia_plantilla EQUIPO_5: exige id y versión válidos, valida contra la
      versión vigente de E5 (409 PLANTILLA_VERSION_CONFLICTO si ya no coincide).
    - Con referencia CATALOGO_LOCAL: usa el catálogo local sin consultar E5.
    - Sin referencia (compatibilidad): vigente de E5 si existe; si no, catálogo local.
    """
    if referencia:
        origen = referencia.get("origen")
        if origen == "CATALOGO_LOCAL":
            return _plantilla_local(tipo)
        pid = str(referencia.get("id") or "").strip()
        version = referencia.get("version")
        if (
            origen != "EQUIPO_5"
            or not pid
            or isinstance(version, bool)
            or not isinstance(version, int)
            or version < 1
        ):
            raise HTTPException(422, "referencia_plantilla de EQUIPO_5 requiere id y version válidos")
        vigente = consultar_detalle_e5(pid, auth_header, version=None)
        if not vigente:
            raise _conflicto(
                "PLANTILLA_NO_DISPONIBLE",
                f"No se pudo obtener la plantilla '{pid}' de Equipo 5; alta bloqueada.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        norm = normalizar_plantilla_e5(vigente, clave_tipo_fallback=tipo.clave)
        if not plantilla_e5_completa(norm):
            raise _conflicto(
                "PLANTILLA_NO_DISPONIBLE",
                f"Equipo 5 devolvió la plantilla '{pid}' sin id, versión o tipo válidos; alta bloqueada.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        if norm["id"] != pid:
            raise _conflicto(
                "PLANTILLA_VERSION_CONFLICTO",
                f"La plantilla '{pid}' no coincide con la vigente '{norm['id']}'.",
                version_vigente=norm["version"],
            )
        if norm["clave_tipo"] != tipo.clave.upper():
            raise HTTPException(
                422, f"La plantilla '{pid}' no corresponde al tipo de entidad {tipo.clave}"
            )
        if norm["version"] != version:
            raise _conflicto(
                "PLANTILLA_VERSION_CONFLICTO",
                f"La versión {version} de la plantilla '{pid}' ya no es la vigente "
                f"({norm['version']}). Recargue la plantilla.",
                version_vigente=norm["version"],
            )
        if not norm["campos"]:
            raise HTTPException(422, f"La plantilla '{pid}' no define campos válidos")
        norm = fijar_principal(norm, tipo)
        if not tiene_principal(norm):
            raise HTTPException(
                422, f"No se pudo determinar el campo principal de la plantilla '{pid}' para {tipo.clave}"
            )
        return norm

    for candidato in _candidatos_id_e5(tipo, plantilla_id_e5):
        detalle = consultar_detalle_e5(candidato, auth_header, version=None)
        if detalle:
            norm = normalizar_plantilla_e5(detalle, clave_tipo_fallback=tipo.clave)
            if (
                norm["campos"]
                and plantilla_e5_completa(norm)
                and norm["clave_tipo"] == tipo.clave.upper()
            ):
                norm = fijar_principal(norm, tipo)
                if tiene_principal(norm):
                    return norm

    return _plantilla_local(tipo)


def resolver_plantilla_edicion(
    tipo: TipoEntidad,
    atributos_actuales: Optional[dict[str, Any]],
    auth_header: Optional[str],
) -> dict[str, Any]:
    """Para PUT /evidencias/{id}:
    - Si la evidencia proviene de EQUIPO_5, exige /plantillas/{id}/versiones/{version}.
    - Si falla o no existe (404), lanza ErrorPlantillaHistorica para abortar sin
      pérdida de atributos ni sustitución silenciosa con catálogo local.
    """
    meta = extraer_referencia_plantilla(atributos_actuales)

    if meta and meta.get("origen") == "EQUIPO_5":
        pid = str(meta.get("id") or "").strip()
        version = meta.get("version")
        if not pid or isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise ErrorPlantillaHistorica(
                "Metadatos históricos de plantilla inválidos; edición bloqueada para preservar integridad."
            )

        detalle_hist = consultar_detalle_e5(pid, auth_header, version=version)
        if not detalle_hist:
            raise ErrorPlantillaHistorica(
                f"No se pudo recuperar la plantilla histórica '{pid}' versión {version} en Equipo 5. "
                "La edición está bloqueada para evitar pérdida de información."
            )

        norm = normalizar_plantilla_e5(detalle_hist, clave_tipo_fallback=tipo.clave)
        if not plantilla_e5_completa(norm):
            raise ErrorPlantillaHistorica(
                f"E5 no devolvió id, versión y tipo válidos de la plantilla '{pid}' v{version}; "
                "edición bloqueada."
            )
        if norm["id"] != pid or norm["version"] != version:
            raise ErrorPlantillaHistorica(
                f"E5 devolvió {norm['id']} v{norm['version']} y se esperaba {pid} v{version}; "
                "edición bloqueada."
            )
        if norm["clave_tipo"] != tipo.clave.upper():
            raise ErrorPlantillaHistorica(
                f"La plantilla histórica '{pid}' no corresponde al tipo {tipo.clave}."
            )
        if not norm["campos"]:
            raise ErrorPlantillaHistorica(
                f"La plantilla histórica '{pid}' versión {version} no contiene definición de campos válida."
            )
        norm = fijar_principal(norm, tipo)
        if not tiene_principal(norm):
            raise ErrorPlantillaHistorica(
                f"No se pudo determinar el campo principal de la plantilla histórica '{pid}' v{version}."
            )
        return norm

    return _plantilla_local(tipo)


# ---------------------------------------------------------------------------
# 4. Gestión segura de metadatos (_plantilla) en evidencias.atributos
# ---------------------------------------------------------------------------


def sanitizar_atributos_cliente(atributos_entrada: Optional[dict[str, Any]]) -> dict[str, Any]:
    """Elimina cualquier clave reservada '_plantilla' enviada por el cliente."""
    if not isinstance(atributos_entrada, dict):
        return {}
    limpios = deepcopy(atributos_entrada)
    limpios.pop(CLAVE_META_PLANTILLA, None)
    return limpios


def extraer_referencia_plantilla(atributos: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    """Extrae el bloque _plantilla si existe dentro de evidencias.atributos."""
    if not isinstance(atributos, dict):
        return None
    meta = atributos.get(CLAVE_META_PLANTILLA)
    return deepcopy(meta) if isinstance(meta, dict) else None


def inyectar_metadatos_plantilla(
    atributos_validados: dict[str, Any],
    plantilla_resuelta: dict[str, Any],
    marcar_local: bool = True,
) -> dict[str, Any]:
    """Persiste _plantilla en JSONB cuando la evidencia usa plantilla de EQUIPO_5."""
    resultado = sanitizar_atributos_cliente(atributos_validados)
    if marcar_local and plantilla_resuelta.get("origen") == "CATALOGO_LOCAL":
        resultado[CLAVE_META_PLANTILLA] = {"origen": "CATALOGO_LOCAL"}
    if plantilla_resuelta.get("origen") == "EQUIPO_5":
        resultado[CLAVE_META_PLANTILLA] = {
            "origen": "EQUIPO_5",
            "id": str(plantilla_resuelta["id"]),
            "version": int(plantilla_resuelta["version"]),
        }
    return resultado
