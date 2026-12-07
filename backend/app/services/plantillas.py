"""
Adaptador de Plantillas (Equipo 5 -> Catálogo Local v0.3)
Módulo Capturista - UDINT Equipo 04

Responsabilidades:
1. Consumir endpoints de Equipo 5 reenviando en tiempo real el JWT del usuario autenticado.
2. Normalizar las plantillas externas al catálogo local v0.3.
3. Validar atributos contra la definición de plantilla y registrar procedencia en JSONB (`_plantilla`)
   sin alterar las versiones base de `TipoEntidad`.
4. Garantizar integridad histórica no destructiva: bloquear ediciones si la definición histórica
   de la plantilla es irrecuperable.
"""

from __future__ import annotations

import os
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx
from fastapi import HTTPException, status


EQUIPO5_ENABLED: bool = os.getenv("EQUIPO5_ENABLED", "true").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
EQUIPO5_API_URL: str = (
    os.getenv("EQUIPO5_API_URL")
    or os.getenv("PLANTILLAS_URL")
    or "http://localhost:8005/api/v1"
).rstrip("/")
EQUIPO5_TIMEOUT: float = float(os.getenv("EQUIPO5_TIMEOUT", "8.0"))

CATALOGO_VERSION_LOCAL = "0.3"
PLANTILLA_META_KEY = "_plantilla"


class PlantillaAdapterError(Exception):
    """Error controlado del adaptador de plantillas de Equipo 5."""

    def __init__(self, detail: str, status_code: int = status.HTTP_502_BAD_GATEWAY):
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


def _construir_headers_jwt(authorization_header: Optional[str]) -> Dict[str, str]:
    """Construye cabeceras HTTP reenviando el token Bearer en tiempo real."""
    headers: Dict[str, str] = {
        "Accept": "application/json",
        "X-Catalog-Version": CATALOGO_VERSION_LOCAL,
    }
    if authorization_header:
        token = authorization_header.strip()
        if not token.lower().startswith("bearer "):
            token = f"Bearer {token}"
        headers["Authorization"] = token
    return headers


def normalizar_plantilla_v03(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normaliza una plantilla recibida desde Equipo 5 al contrato del catálogo local v0.3.
    No modifica tablas maestras locales; devuelve una estructura estándar lista para validación.
    """
    plantilla_id = str(
        raw.get("id")
        or raw.get("plantilla_id")
        or raw.get("codigo")
        or ""
    ).strip()
    if not plantilla_id:
        raise PlantillaAdapterError(
            "La respuesta de Equipo 5 no incluye un identificador válido de plantilla.",
            status_code=status.HTTP_502_BAD_GATEWAY,
        )

    campos_raw = raw.get("campos") or raw.get("fields") or raw.get("esquema", {}).get("campos") or []
    campos_normalizados: List[Dict[str, Any]] = []

    for campo in campos_raw:
        if not isinstance(campo, dict):
            continue
        nombre_campo = str(campo.get("nombre") or campo.get("name") or campo.get("clave") or "").strip()
        if not nombre_campo:
            continue
        campos_normalizados.append(
            {
                "nombre": nombre_campo,
                "etiqueta": campo.get("etiqueta") or campo.get("label") or nombre_campo,
                "tipo": str(campo.get("tipo") or campo.get("type") or "string").lower(),
                "requerido": bool(campo.get("requerido") or campo.get("required", False)),
                "opciones": campo.get("opciones") or campo.get("enum"),
                "valor_defecto": campo.get("valor_defecto") or campo.get("default"),
            }
        )

    return {
        "catalogo_version": CATALOGO_VERSION_LOCAL,
        "origen": "equipo5",
        "plantilla_id": plantilla_id,
        "version": str(raw.get("version") or raw.get("version_plantilla") or "1.0"),
        "nombre": str(raw.get("nombre") or raw.get("titulo") or f"Plantilla {plantilla_id}"),
        "descripcion": raw.get("descripcion") or "",
        "tipo_entidad_clave": raw.get("tipo_entidad_clave") or raw.get("entidad") or "generico",
        "activa": bool(raw.get("activa", True)),
        "campos": campos_normalizados,
    }


async def listar_plantillas_equipo5(
    authorization_header: Optional[str],
    tipo_entidad_clave: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Consulta el catálogo de plantillas activas en Equipo 5 usando el JWT del usuario
    y devuelve la lista normalizada al formato v0.3.
    """
    if not EQUIPO5_ENABLED:
        return []

    if not authorization_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere token JWT válido para consultar plantillas de Equipo 5.",
        )

    params: Dict[str, str] = {}
    if tipo_entidad_clave:
        params["tipo_entidad"] = tipo_entidad_clave

    url = f"{EQUIPO5_API_URL}/plantillas"
    try:
        async with httpx.AsyncClient(timeout=EQUIPO5_TIMEOUT) as client:
            resp = await client.get(
                url,
                headers=_construir_headers_jwt(authorization_header),
                params=params,
            )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"No fue posible conectar con el servicio de plantillas (Equipo 5): {exc}",
        ) from exc

    if resp.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
        raise HTTPException(
            status_code=resp.status_code,
            detail="Equipo 5 rechazó la autorización JWT al consultar el catálogo de plantillas.",
        )

    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error al obtener catálogo de Equipo 5 (HTTP {resp.status_code}).",
        )

    payload = resp.json()
    items = payload if isinstance(payload, list) else payload.get("items") or payload.get("plantillas") or []
    return [normalizar_plantilla_v03(item) for item in items if isinstance(item, dict)]


async def obtener_plantilla_equipo5(
    plantilla_id: str,
    authorization_header: Optional[str],
    version: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Obtiene una plantilla específica (y opcionalmente una versión histórica puntual)
    desde Equipo 5 con reenvío de JWT en tiempo real.
    """
    if not EQUIPO5_ENABLED:
        raise PlantillaAdapterError(
            "La integración con Equipo 5 está deshabilitada (EQUIPO5_ENABLED=false).",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    if not authorization_header:
        raise PlantillaAdapterError(
            "Token JWT ausente para autenticar la consulta de plantilla en Equipo 5.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    params: Dict[str, str] = {}
    if version:
        params["version"] = str(version)

    url = f"{EQUIPO5_API_URL}/plantillas/{plantilla_id}"
    try:
        async with httpx.AsyncClient(timeout=EQUIPO5_TIMEOUT) as client:
            resp = await client.get(
                url,
                headers=_construir_headers_jwt(authorization_header),
                params=params,
            )
    except httpx.RequestError as exc:
        raise PlantillaAdapterError(
            f"Fallo de red al consultar plantilla '{plantilla_id}' en Equipo 5: {exc}",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc

    if resp.status_code == status.HTTP_404_NOT_FOUND:
        raise PlantillaAdapterError(
            f"La plantilla '{plantilla_id}' (versión '{version or 'actual'}') no existe en Equipo 5.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    if resp.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
        raise PlantillaAdapterError(
            "Equipo 5 denegó el acceso a la plantilla solicitada con el JWT proporcionado.",
            status_code=resp.status_code,
        )

    if resp.status_code >= 400:
        raise PlantillaAdapterError(
            f"Error inesperado de Equipo 5 al consultar plantilla '{plantilla_id}' (HTTP {resp.status_code}).",
            status_code=status.HTTP_502_BAD_GATEWAY,
        )

    return normalizar_plantilla_v03(resp.json())


def _validar_tipo_valor(valor: Any, tipo_esperado: str) -> bool:
    """Valida de forma estricta pero segura los tipos declarados en el catálogo v0.3."""
    if valor is None:
        return True
    tipo = tipo_esperado.lower()
    if tipo in {"string", "str", "texto", "text", "date", "datetime"}:
        return isinstance(valor, str)
    if tipo in {"int", "integer", "entero"}:
        return isinstance(valor, int) and not isinstance(valor, bool)
    if tipo in {"float", "number", "decimal", "numero"}:
        return isinstance(valor, (int, float)) and not isinstance(valor, bool)
    if tipo in {"bool", "boolean", "booleano"}:
        return isinstance(valor, bool)
    if tipo in {"list", "array", "lista"}:
        return isinstance(valor, list)
    if tipo in {"dict", "object", "json", "objeto"}:
        return isinstance(valor, dict)
    return True


def validar_atributos_contra_plantilla(
    atributos: Dict[str, Any],
    plantilla_v03: Dict[str, Any],
) -> None:
    """
    Valida que el diccionario `atributos` cumpla con los campos requeridos,
    tipos y opciones permitidas por la plantilla normalizada v0.3.
    """
    errores: List[str] = []
    campos = plantilla_v03.get("campos", [])

    for campo in campos:
        nombre = campo["nombre"]
        requerido = campo.get("requerido", False)
        tipo = campo.get("tipo", "string")
        opciones = campo.get("opciones")

        presente = nombre in atributos and atributos[nombre] is not None and atributos[nombre] != ""
        if requerido and not presente:
            errores.append(f"Falta el campo obligatorio '{nombre}' definido por la plantilla.")
            continue

        if presente:
            valor = atributos[nombre]
            if not _validar_tipo_valor(valor, tipo):
                errores.append(
                    f"Tipo inválido para '{nombre}': se esperaba '{tipo}', se recibió '{type(valor).__name__}'."
                )
            elif opciones and isinstance(opciones, list) and valor not in opciones:
                errores.append(
                    f"Valor no permitido para '{nombre}': '{valor}'. Opciones válidas: {opciones}."
                )

    if errores:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "mensaje": "Los atributos no cumplen con el esquema de la plantilla.",
                "plantilla_id": plantilla_v03.get("plantilla_id"),
                "version": plantilla_v03.get("version"),
                "errores": errores,
            },
        )


def construir_metadatos_plantilla(plantilla_v03: Dict[str, Any]) -> Dict[str, Any]:
    """
    Genera el bloque JSONB `_plantilla` que se almacena dentro de `Evidencia.atributos`
    para preservar procedencia y snapshot estructural sin tocar `TipoEntidad`.
    """
    return {
        "plantilla_id": plantilla_v03["plantilla_id"],
        "version": plantilla_v03["version"],
        "nombre": plantilla_v03["nombre"],
        "origen": plantilla_v03.get("origen", "equipo5"),
        "catalogo_version": CATALOGO_VERSION_LOCAL,
        "validado_en": datetime.now(timezone.utc).isoformat(),
        "snapshot_campos": deepcopy(plantilla_v03.get("campos", [])),
    }


async def preparar_atributos_creacion(
    atributos_entrada: Optional[Dict[str, Any]],
    plantilla_id: Optional[str],
    authorization_header: Optional[str],
) -> Dict[str, Any]:
    """
    Prepara y valida el JSONB `atributos` al registrar una nueva Evidencia.
    Si se especifica `plantilla_id`, consulta Equipo 5, valida y adjunta `_plantilla`.
    """
    atributos = deepcopy(atributos_entrada) if atributos_entrada else {}
    atributos.pop(PLANTILLA_META_KEY, None)

    if not plantilla_id:
        return atributos

    try:
        plantilla_v03 = await obtener_plantilla_equipo5(
            plantilla_id=plantilla_id,
            authorization_header=authorization_header,
        )
    except PlantillaAdapterError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    validar_atributos_contra_plantilla(atributos, plantilla_v03)
    atributos[PLANTILLA_META_KEY] = construir_metadatos_plantilla(plantilla_v03)
    return atributos


async def preparar_atributos_actualizacion_historica(
    atributos_actuales: Optional[Dict[str, Any]],
    atributos_nuevos: Optional[Dict[str, Any]],
    plantilla_id_solicitud: Optional[str],
    authorization_header: Optional[str],
) -> Tuple[Dict[str, Any], Optional[str]]:
    """
    Validación histórica no destructiva al editar una Evidencia existente:
    - Si la evidencia tiene `_plantilla` previo, recupera exactamente esa versión histórica
      (desde Equipo 5 o desde `snapshot_campos` si el servicio remoto no responde pero el
      snapshot íntegro existe; si la definición histórica es irrecuperable, bloquea la edición).
    - Impide cambiar destructivamente de `plantilla_id` si ya existe un vínculo histórico distinto.
    - Devuelve `(atributos_finales, resumen_auditoria)`.
    """
    base_actual = deepcopy(atributos_actuales) if isinstance(atributos_actuales, dict) else {}
    meta_historica = base_actual.get(PLANTILLA_META_KEY)

    # Caso 1: La evidencia ya nació vinculada a una plantilla histórica
    if isinstance(meta_historica, dict) and meta_historica.get("plantilla_id"):
        hist_id = str(meta_historica["plantilla_id"])
        hist_version = str(meta_historica.get("version") or "1.0")

        if plantilla_id_solicitud and str(plantilla_id_solicitud) != hist_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"Edición bloqueada: la evidencia está vinculada históricamente a la plantilla "
                    f"'{hist_id}' (v{hist_version}) y no puede reasignarse a '{plantilla_id_solicitud}'."
                ),
            )

        # Intentar recuperar definición histórica en Equipo 5; si falla, verificar snapshot local
        plantilla_historica: Optional[Dict[str, Any]] = None
        if EQUIPO5_ENABLED:
            try:
                plantilla_historica = await obtener_plantilla_equipo5(
                    plantilla_id=hist_id,
                    authorization_header=authorization_header,
                    version=hist_version,
                )
            except PlantillaAdapterError:
                plantilla_historica = None

        if plantilla_historica is None:
            snapshot_campos = meta_historica.get("snapshot_campos")
            if isinstance(snapshot_campos, list) and len(snapshot_campos) > 0:
                plantilla_historica = {
                    "catalogo_version": meta_historica.get("catalogo_version", CATALOGO_VERSION_LOCAL),
                    "origen": meta_historica.get("origen", "equipo5"),
                    "plantilla_id": hist_id,
                    "version": hist_version,
                    "nombre": meta_historica.get("nombre", f"Plantilla {hist_id}"),
                    "campos": snapshot_campos,
                }
            else:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=(
                        f"Edición histórica bloqueada: la definición de la plantilla '{hist_id}' "
                        f"(versión '{hist_version}') es irrecuperable en Equipo 5 y no existe "
                        "snapshot local íntegro."
                    ),
                )

        combinados = deepcopy(base_actual)
        combinados.pop(PLANTILLA_META_KEY, None)
        if atributos_nuevos:
            for k, v in atributos_nuevos.items():
                if k != PLANTILLA_META_KEY:
                    combinados[k] = v

        validar_atributos_contra_plantilla(combinados, plantilla_historica)

        # Preservar metadatos históricos originales sin sobreescribir versión ni snapshot
        meta_preservada = deepcopy(meta_historica)
        meta_preservada["ultima_validacion_historica"] = datetime.now(timezone.utc).isoformat()
        combinados[PLANTILLA_META_KEY] = meta_preservada

        return combinados, f"Validación histórica preservada (plantilla {hist_id} v{hist_version})"

    # Caso 2: La evidencia no tenía plantilla previa, pero en esta edición se solicita asociar una
    if plantilla_id_solicitud:
        combinados = deepcopy(base_actual)
        if atributos_nuevos:
            combinados.update(atributos_nuevos)
        preparados = await preparar_atributos_creacion(
            atributos_entrada=combinados,
            plantilla_id=plantilla_id_solicitud,
            authorization_header=authorization_header,
        )
        return preparados, f"Plantilla {plantilla_id_solicitud} asociada en actualización"

    # Caso 3: Evidencia libre sin plantilla (reglas internas estándar)
    combinados = deepcopy(base_actual)
    if atributos_nuevos:
        for k, v in atributos_nuevos.items():
            if k != PLANTILLA_META_KEY:
                combinados[k] = v
    return combinados, None
