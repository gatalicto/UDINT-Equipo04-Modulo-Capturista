"""API de evidencia del Equipo 4 (Luis Arturo): captura, consulta, archivos
y cadena de custodia. Sigue docs/04_integracion/openapi_eq04.json v1.1.0
e integra el adaptador de plantillas históricas y vigentes del Equipo 5.
"""

import hashlib
import ipaddress
import os
import uuid
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any, Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Header,
    Query,
    Request,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy import and_, exists, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Caso
from app.models_evidencias import (
    ArchivoEvidencia,
    Etiqueta,
    Evidencia,
    EvidenciaEtiqueta,
    MovimientoCustodia,
    TipoEntidad,
)
from app.services.evidencias_respuestas import ok
from app.schemas_evidencias import EvidenciaActualizar, EvidenciaCrear, Motivo
from app.services.evidencias_seguridad import (
    UsuarioActual,
    asignacion_activa,
    obtener_usuario_actual,
    rol_compatible,
    verificar_escritura,
    verificar_lectura,
)
from app.services.evidencias_custodia import registrar_bitacora, registrar_movimiento
from app.services.evidencias_plantillas import (
    CAMPOS_INSTITUCIONALES,
    ErrorPlantillaHistorica,
    clasificar_metadatos_plantilla,
    construir_catalogo_tipos,
    definicion_plantilla_objeto,
    es_campo_institucional,
    inyectar_metadatos_plantilla,
    rechazar_metadatos_cliente,
    resolver_plantilla_creacion,
    resolver_plantilla_edicion,
    sanitizar_atributos_cliente,
)
from app.services.evidencias_serializacion import (
    archivo_a_dict,
    evidencia_con_contenido,
    evidencia_detalle,
    evidencia_detalle_delegado,
    evidencia_resumen,
)
from app.services.evidencias_validacion import limpiar_texto, validar_valor

router = APIRouter(prefix="/api/v1/capturista", tags=["Capturista: evidencias"])


def exigir_rol_directo(usuario: UsuarioActual) -> None:
    """CONSULTOR queda denegado (obtener_usuario_actual de Juan ya lo rechaza)."""
    if not rol_compatible(usuario):
        raise HTTPException(403, "Rol sin permiso para esta operación")


def _ip(request: Request) -> Optional[str]:
    return request.client.host if request.client else None


def _auth_header(request: Optional[Request]) -> Optional[str]:
    if request is None:
        return None
    return request.headers.get("authorization")


def dir_evidencias() -> Path:
    por_defecto = Path(__file__).resolve().parents[3] / "data" / "evidencias"
    return Path(os.getenv("EVIDENCIAS_DIR") or por_defecto).resolve()


def _max_bytes() -> int:
    return int(os.getenv("EVIDENCIAS_MAX_MB", "20")) * 1024 * 1024


def _igual_estricto(a: Any, b: Any) -> bool:
    """Comparación estructural y de tipo estricto para JSON (True != 1, False != 0)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(_igual_estricto(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_igual_estricto(a[k], b[k]) for k in a)
    return a == b


# --- Reglas compartidas (también las usa relaciones.py) --------------------


def obtener_evidencia(db: Session, id_evidencia: int) -> Evidencia:
    evidencia = db.get(Evidencia, id_evidencia)
    if not evidencia:
        raise HTTPException(404, "Evidencia no encontrada")
    return evidencia


def _bloquear(db: Session, id_evidencia: int) -> Evidencia:
    evidencia = (
        db.query(Evidencia)
        .filter(Evidencia.id_evidencia == id_evidencia)
        .populate_existing()
        .with_for_update(of=Evidencia)
        .first()
    )
    if not evidencia:
        raise HTTPException(404, "Evidencia no encontrada")
    if not evidencia.activo:
        raise HTTPException(409, "La evidencia está dada de baja")
    return evidencia


def _lectura_sensible(db: Session, usuario: UsuarioActual, id_caso: int) -> None:
    """Archivos y custodia: ADMIN o CAPTURISTA asignado como CAPTURISTA."""
    verificar_lectura(db, usuario, id_caso)
    if not usuario.es_admin:
        if not asignacion_activa(db, id_caso, usuario.id_usuario, "CAPTURISTA"):
            raise HTTPException(403, "Sin permiso para archivos ni custodia")


def _tipo(db: Session, id_tipo: Optional[int], clave: Optional[str]) -> TipoEntidad:
    consulta = db.query(TipoEntidad).filter(TipoEntidad.activo.is_(True))
    if id_tipo is not None:
        consulta = consulta.filter(TipoEntidad.id_tipo_entidad == id_tipo)
    if clave is not None:
        consulta = consulta.filter(TipoEntidad.clave == clave)
    tipo = consulta.first()
    if not tipo:
        raise HTTPException(404, "Tipo de entidad no encontrado o inactivo")
    return tipo


def _contexto_institucional(db: Session, id_caso: int, id_capturista: int) -> dict:
    """Valores que el sistema conoce de los campos institucionales/contexto E3-E2."""
    caso = db.get(Caso, id_caso)
    return {
        "id_caso": id_caso,
        "id_capturista": id_capturista,
        "numero_caso": getattr(caso, "numero_caso", None) if caso else None,
        "titulo_caso": getattr(caso, "titulo", None) if caso else None,
        "categoria_delito": getattr(caso, "categoria_delito", None) if caso else None,
        "prioridad_caso": getattr(caso, "prioridad", None) if caso else None,
        "estatus_caso": getattr(caso, "estatus", None) if caso else None,
    }


def _coincide_contexto(contexto: Optional[dict], nombre: str, valor: Any) -> bool:
    clave = nombre.lower()
    if clave == "fecha_captura":
        if not isinstance(valor, str):
            return False
        texto = valor.strip()
        if len(texto) != 10:
            return False
        try:
            date.fromisoformat(texto)
            return True
        except ValueError:
            return False
    esperado = (contexto or {}).get(clave)
    return esperado is not None and str(valor).strip() == str(esperado)


def _validar_coherencia_subtipo(tipo: TipoEntidad, limpios: dict[str, Any]) -> None:
    """Valida coherencia entre clave E4 (DOMINIO / IP) y el campo subtipo 'tipo' de E5."""
    clave = str(getattr(tipo, "clave", "") or "").upper()
    subtipo = limpios.get("tipo")
    if clave == "IP" and "valor" in limpios and subtipo in ("IPv4", "IPv6"):
        ip_obj = ipaddress.ip_address(str(limpios["valor"]))
        esperado = f"IPv{ip_obj.version}"
        if subtipo != esperado:
            raise HTTPException(
                422, f"El valor '{limpios['valor']}' es {esperado} y no coincide con '{subtipo}'"
            )


def _valor_principal(
    tipo: TipoEntidad,
    atributos: dict,
    campos_definicion: Optional[list[dict]] = None,
    conservar: Optional[dict] = None,
    contexto: Optional[dict] = None,
) -> tuple[dict, str]:
    """Valida contra la definición de plantilla (E5 o catálogo local) y calcula valor_principal."""
    rechazar_metadatos_cliente(atributos)
    atributos_usuario = sanitizar_atributos_cliente(atributos)
    lista_campos = (
        campos_definicion
        if campos_definicion is not None
        else list(tipo.atributos or [])
    )
    institucionales = {c["nombre"] for c in lista_campos if es_campo_institucional(c)}
    enviados = []
    for k in [
        k
        for k in atributos_usuario
        if k in institucionales or k.lower() in CAMPOS_INSTITUCIONALES
    ]:
        if _coincide_contexto(contexto, k, atributos_usuario[k]):
            atributos_usuario.pop(k)
        else:
            enviados.append(k)
    enviados.sort()
    if enviados:
        raise HTTPException(
            422,
            f"Los campos {', '.join(enviados)} son institucionales y los asigna el sistema",
        )

    campos = {c["nombre"]: c for c in lista_campos if c["nombre"] not in institucionales}
    desconocidos = sorted(set(atributos_usuario) - set(campos))
    if desconocidos:
        raise HTTPException(422, f"Atributos no definidos: {', '.join(desconocidos)}")

    conservar = conservar or {}
    for k in list(atributos_usuario):
        if k in conservar:
            continue
        campo_def = campos[k]
        if campo_def.get("oculto") or campo_def.get("solo_lectura"):
            raise HTTPException(
                422, f"El campo '{k}' es protegido y no puede ser enviado por el cliente"
            )

    limpios: dict = {}
    for nombre, campo in campos.items():
        if nombre in conservar:
            limpios[nombre] = conservar[nombre]
            continue
        valor = atributos_usuario.get(nombre)
        if isinstance(valor, str):
            valor = limpiar_texto(valor, 2000)
        if valor is None or valor == "" or valor == []:
            if campo.get("requerido") or campo.get("obligatorio") or campo.get("principal"):
                raise HTTPException(422, f"Falta el atributo requerido '{nombre}'")
            continue
        elementos = valor if campo.get("multiple") else [valor]
        if campo.get("multiple") and not isinstance(valor, list):
            raise HTTPException(422, f"'{nombre}' debe ser una lista")
        if campo.get("multiple"):
            elementos = [
                limpiar_texto(el, 2000) if isinstance(el, str) else el
                for el in elementos
            ]
            valor = elementos
        for elemento in elementos:
            validar_valor(campo, elemento)
        limpios[nombre] = valor

    _validar_coherencia_subtipo(tipo, limpios)

    principal = next((c for c in campos.values() if c.get("principal")), None)
    if not principal:
        raise HTTPException(422, "El tipo de entidad no tiene atributo principal")
    val_primario = limpios[principal["nombre"]]
    if isinstance(val_primario, list):
        texto = str(val_primario[0])
    else:
        texto = str(val_primario)
    if tipo.clave == "ALIAS" and limpios.get("plataforma"):
        texto = f"{limpios['plataforma']}:{texto}"
    if len(texto) > 500:
        raise HTTPException(422, "El valor principal excede 500 caracteres")
    return limpios, texto


def _atributos_edicion(
    tipo: TipoEntidad,
    actuales: Optional[dict],
    nuevos: dict,
    campos_def: list[dict],
    contexto: Optional[dict] = None,
) -> tuple[dict, str]:
    """Fusiona atributos del PUT sin perder ni reescribir datos históricos."""
    rechazar_metadatos_cliente(nuevos)
    actuales_limpios = sanitizar_atributos_cliente(actuales)
    nuevos_limpios = sanitizar_atributos_cliente(nuevos)
    institucionales = {c["nombre"] for c in campos_def if es_campo_institucional(c)}
    campos = {c["nombre"]: c for c in campos_def if c["nombre"] not in institucionales}
    huerfanos = {k: v for k, v in actuales_limpios.items() if k not in campos}
    conservar: dict = {}

    for k in [
        k
        for k in nuevos_limpios
        if k in institucionales or k.lower() in CAMPOS_INSTITUCIONALES
    ]:
        if not (
            k in actuales_limpios and _igual_estricto(actuales_limpios[k], nuevos_limpios[k])
        ) and not _coincide_contexto(contexto, k, nuevos_limpios[k]):
            raise HTTPException(422, f"El campo '{k}' es institucional y lo asigna el sistema")
        nuevos_limpios.pop(k)

    for k, v in nuevos_limpios.items():
        if k in campos:
            campo_def = campos[k]
            if campo_def.get("oculto"):
                if k not in actuales_limpios or not _igual_estricto(v, actuales_limpios[k]):
                    raise HTTPException(422, f"El campo '{k}' es oculto y no puede ser modificado")
            if campo_def.get("solo_lectura"):
                if k not in actuales_limpios or not _igual_estricto(v, actuales_limpios[k]):
                    raise HTTPException(422, f"El campo '{k}' es de solo lectura")
            if k in actuales_limpios and _igual_estricto(actuales_limpios[k], v):
                conservar[k] = actuales_limpios[k]
        elif k in actuales_limpios:
            if not _igual_estricto(actuales_limpios[k], v):
                raise HTTPException(
                    422, f"El atributo histórico '{k}' no está en la plantilla y no es editable"
                )

    for k, c in campos.items():
        if (c.get("solo_lectura") or c.get("oculto")) and k in actuales_limpios and k not in nuevos_limpios:
            conservar[k] = actuales_limpios[k]

    a_validar = {k: v for k, v in nuevos_limpios.items() if k in campos or k not in actuales_limpios}
    limpios, principal = _valor_principal(tipo, a_validar, campos_def, conservar)
    limpios.update(huerfanos)
    return limpios, principal


def _serial(valor):
    return valor.isoformat() if hasattr(valor, "isoformat") else valor


# --- Catálogo --------------------------------------------------------------


@router.get("/tipos-entidad")
def listar_tipos_entidad(
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    exigir_rol_directo(usuario)
    tipos = (
        db.query(TipoEntidad)
        .filter(TipoEntidad.activo.is_(True))
        .order_by(TipoEntidad.id_tipo_entidad)
        .all()
    )
    return ok(construir_catalogo_tipos(tipos, _auth_header(request)))


# --- Captura y consulta ----------------------------------------------------


@router.post("/casos/{id_caso}/evidencias", status_code=status.HTTP_201_CREATED)
def registrar_evidencia(
    id_caso: int,
    payload: EvidenciaCrear,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    verificar_escritura(db, usuario, id_caso)
    tipo = _tipo(db, payload.id_tipo_entidad, payload.clave_tipo)
    plantilla = resolver_plantilla_creacion(
        tipo,
        _auth_header(request),
        plantilla_id_e5=payload.plantilla_id,
        referencia=(
            payload.referencia_plantilla.model_dump()
            if payload.referencia_plantilla
            else None
        ),
    )
    atributos_validados, principal = _valor_principal(
        tipo,
        payload.atributos,
        campos_definicion=plantilla["campos"],
        contexto=_contexto_institucional(db, id_caso, usuario.id_usuario),
    )
    atributos_finales = inyectar_metadatos_plantilla(atributos_validados, plantilla)
    try:
        evidencia = Evidencia(
            id_caso=id_caso,
            id_tipo_entidad=tipo.id_tipo_entidad,
            valor_principal=principal,
            atributos=atributos_finales,
            fuente=limpiar_texto(payload.fuente, 300),
            herramienta=limpiar_texto(payload.herramienta, 150),
            fecha_obtencion=payload.fecha_obtencion,
            notas=limpiar_texto(payload.notas, 5000) or None,
            id_capturista=usuario.id_usuario,
        )
        db.add(evidencia)
        db.flush()
        registrar_movimiento(
            db,
            evidencia,
            "ALTA",
            usuario,
            nuevos={
                "clave_tipo": tipo.clave,
                "valor_principal": principal,
                "atributos": atributos_finales,
                "fuente": evidencia.fuente,
                "herramienta": evidencia.herramienta,
                "fecha_obtencion": _serial(evidencia.fecha_obtencion),
            },
            accion_bitacora="ALTA_EVIDENCIA",
            ip=_ip(request),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(evidencia)
    return ok(
        evidencia_detalle(
            db,
            evidencia,
            definicion_plantilla=definicion_plantilla_objeto(plantilla),
            edicion_habilitada=True,
        ),
        "Evidencia registrada",
    )


def _like(texto: str) -> str:
    escapado = texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escapado}%"


@router.get("/casos/{id_caso}/evidencias")
def buscar_evidencias(
    id_caso: int,
    q: Optional[str] = Query(None, max_length=200),
    tipo: Optional[str] = None,
    etiqueta: Optional[str] = Query(None, max_length=40),
    id_capturista: Optional[int] = None,
    desde: Optional[datetime] = Query(None),
    hasta: Optional[datetime] = Query(None),
    con_archivo: Optional[bool] = None,
    incluir_bajas: bool = False,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    incluir_contenido: bool = False,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    verificar_lectura(db, usuario, id_caso)
    con_clave = bool(usuario.servicio)  # X-API-Key ya validada por obtener_usuario_actual
    if incluir_contenido and not con_clave:
        raise HTTPException(401, "incluir_contenido requiere JWT y X-API-Key")
    if desde and hasta and desde.date() > hasta.date():
        raise HTTPException(422, "'desde' no puede ser posterior a 'hasta'")

    consulta = db.query(Evidencia).filter(Evidencia.id_caso == id_caso)
    if not incluir_bajas:
        consulta = consulta.filter(Evidencia.activo.is_(True))
    if q and q.strip():
        patron = _like(q.strip())
        consulta = consulta.filter(
            or_(
                Evidencia.valor_principal.ilike(patron, escape="\\"),
                Evidencia.fuente.ilike(patron, escape="\\"),
                Evidencia.herramienta.ilike(patron, escape="\\"),
                Evidencia.notas.ilike(patron, escape="\\"),
            )
        )
    if tipo:
        consulta = consulta.join(TipoEntidad).filter(
            TipoEntidad.clave == tipo.strip().upper()
        )
    if etiqueta:
        consulta = consulta.filter(
            exists().where(
                and_(
                    EvidenciaEtiqueta.id_evidencia == Evidencia.id_evidencia,
                    EvidenciaEtiqueta.id_etiqueta == Etiqueta.id_etiqueta,
                    Etiqueta.nombre == etiqueta.strip().lower(),
                )
            )
        )
    if id_capturista is not None:
        consulta = consulta.filter(Evidencia.id_capturista == id_capturista)
    if desde:
        inicio = datetime.combine(desde.date(), time.min, tzinfo=timezone.utc)
        consulta = consulta.filter(Evidencia.fecha_obtencion >= inicio)
    if hasta:
        fin = datetime.combine(hasta.date(), time.max, tzinfo=timezone.utc)
        consulta = consulta.filter(Evidencia.fecha_obtencion <= fin)
    if con_archivo is not None:
        con = exists().where(
            and_(
                ArchivoEvidencia.id_evidencia == Evidencia.id_evidencia,
                ArchivoEvidencia.activo.is_(True),
            )
        )
        consulta = consulta.filter(con if con_archivo else ~con)

    total = consulta.count()
    filas = (
        consulta.order_by(Evidencia.id_evidencia.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return ok(
        {
            "total": total,
            "page": page,
            "limit": limit,
            "items": [
                (evidencia_con_contenido if incluir_contenido else evidencia_resumen)(e)
                for e in filas
            ],
        },
        "Evidencias obtenidas",
    )


@router.get("/evidencias/{id_evidencia}")
def consultar_evidencia(
    id_evidencia: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    evidencia = obtener_evidencia(db, id_evidencia)
    verificar_lectura(db, usuario, evidencia.id_caso)
    if usuario.servicio:  # consulta delegada E9: sin definición de formulario ni E5
        return ok(evidencia_detalle_delegado(db, evidencia), "Evidencia obtenida")

    try:
        plantilla = resolver_plantilla_edicion(
            evidencia.tipo,
            evidencia.atributos,
            _auth_header(request),
        )
        campos = definicion_plantilla_objeto(plantilla)
        edicion_habilitada = True
        error_historico = None
    except ErrorPlantillaHistorica as exc:
        campos = None
        edicion_habilitada = False
        error_historico = exc.detalle

    return ok(
        evidencia_detalle(
            db,
            evidencia,
            definicion_plantilla=campos,
            edicion_habilitada=edicion_habilitada,
            error_plantilla_historica=error_historico,
        ),
        "Evidencia obtenida",
    )


@router.put("/evidencias/{id_evidencia}")
def modificar_evidencia(
    id_evidencia: int,
    payload: EvidenciaActualizar,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    evidencia = obtener_evidencia(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)
    evidencia = _bloquear(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)

    try:
        plantilla = resolver_plantilla_edicion(
            evidencia.tipo,
            evidencia.atributos,
            _auth_header(request),
        )
    except ErrorPlantillaHistorica as exc:
        raise HTTPException(
            exc.codigo_http,
            {"codigo": "PLANTILLA_HISTORICA_NO_DISPONIBLE", "mensaje": exc.detalle},
        ) from exc

    nuevos: dict = {}
    if payload.atributos is not None:
        estado_meta, _ = clasificar_metadatos_plantilla(evidencia.atributos)
        atributos_validados, principal = _atributos_edicion(
            evidencia.tipo,
            evidencia.atributos,
            payload.atributos,
            plantilla["campos"],
            contexto=_contexto_institucional(
                db, evidencia.id_caso, evidencia.id_capturista
            ),
        )
        atributos_finales = inyectar_metadatos_plantilla(
            atributos_validados,
            plantilla,
            marcar_local=estado_meta != "SIN_REFERENCIA",
        )
        nuevos.update(atributos=atributos_finales, valor_principal=principal)
    if payload.fuente is not None:
        nuevos["fuente"] = limpiar_texto(payload.fuente, 300)
    if payload.herramienta is not None:
        nuevos["herramienta"] = limpiar_texto(payload.herramienta, 150)
    if payload.fecha_obtencion is not None:
        nuevos["fecha_obtencion"] = payload.fecha_obtencion
    if "notas" in payload.model_fields_set:
        nuevos["notas"] = limpiar_texto(payload.notas, 5000) or None
    motivo = limpiar_texto(payload.motivo, 500)
    if len(motivo or "") < 5:
        raise HTTPException(422, "El motivo debe tener al menos 5 caracteres")

    cambios = {
        k: v
        for k, v in nuevos.items()
        if not _igual_estricto(getattr(evidencia, k), v)
    }
    if not cambios:
        raise HTTPException(400, "No hay cambios que guardar")
    antes = {k: _serial(getattr(evidencia, k)) for k in cambios}
    try:
        for campo, valor in cambios.items():
            setattr(evidencia, campo, valor)
        evidencia.version += 1
        registrar_movimiento(
            db,
            evidencia,
            "MODIFICACION",
            usuario,
            anteriores=antes,
            nuevos={k: _serial(v) for k, v in cambios.items()},
            motivo=motivo,
            accion_bitacora="MODIFICAR_EVIDENCIA",
            ip=_ip(request),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(evidencia)
    return ok(
        evidencia_detalle(
            db,
            evidencia,
            definicion_plantilla=definicion_plantilla_objeto(plantilla),
            edicion_habilitada=True,
        ),
        "Evidencia modificada",
    )


@router.patch("/evidencias/{id_evidencia}/baja")
def dar_de_baja_evidencia(
    id_evidencia: int,
    payload: Motivo,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    """Baja lógica: la evidencia nunca se borra físicamente."""
    evidencia = obtener_evidencia(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)
    evidencia = _bloquear(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)
    motivo = limpiar_texto(payload.motivo, 500)
    if len(motivo or "") < 5:
        raise HTTPException(422, "El motivo debe tener al menos 5 caracteres")
    try:
        evidencia.activo = False
        evidencia.version += 1
        registrar_movimiento(
            db,
            evidencia,
            "BAJA_LOGICA",
            usuario,
            anteriores={"activo": True},
            nuevos={"activo": False},
            motivo=motivo,
            accion_bitacora="BAJA_EVIDENCIA",
            ip=_ip(request),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return ok({"id_evidencia": id_evidencia, "activo": False}, "Evidencia dada de baja")


@router.get("/evidencias/{id_evidencia}/custodia")
def consultar_cadena_custodia(
    id_evidencia: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    evidencia = obtener_evidencia(db, id_evidencia)
    _lectura_sensible(db, usuario, evidencia.id_caso)
    filas = (
        db.query(MovimientoCustodia)
        .filter(MovimientoCustodia.id_evidencia == id_evidencia)
        .order_by(MovimientoCustodia.id_movimiento)
        .all()
    )
    registrar_bitacora(
        db, usuario, "CONSULTA_CUSTODIA", "evidencias", id_evidencia,
        evidencia.id_caso, ip=_ip(request),
    )  # fmt: skip
    db.commit()
    return ok(
        [
            {
                "id_movimiento": m.id_movimiento,
                "accion": m.accion,
                "version": m.version,
                "datos_anteriores": m.datos_anteriores,
                "datos_nuevos": m.datos_nuevos,
                "motivo": m.motivo,
                "id_usuario": m.id_usuario,
                "ip_origen": None if m.ip_origen is None else str(m.ip_origen),
                "fecha_movimiento": _serial(m.fecha_movimiento),
            }
            for m in filas
        ],
        "Cadena de custodia obtenida",
    )


# --- Archivos --------------------------------------------------------------

_FIRMAS = [
    (b"\x89PNG\r\n\x1a\n", "image/png", {".png"}),
    (b"\xff\xd8\xff", "image/jpeg", {".jpg", ".jpeg"}),
    (b"GIF8", "image/gif", {".gif"}),
    (b"%PDF-", "application/pdf", {".pdf"}),
]
_OFFICE = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}
_TEXTO = {".txt": "text/plain", ".csv": "text/csv", ".json": "application/json"}


def _tipo_mime(inicio: bytes, extension: str) -> Optional[str]:
    """Tipo según la firma binaria (no según lo que declara el cliente)."""
    for firma, mime, extensiones in _FIRMAS:
        if inicio.startswith(firma) and extension in extensiones:
            return mime
    if inicio[:4] == b"RIFF" and inicio[8:12] == b"WEBP" and extension == ".webp":
        return "image/webp"
    if inicio.startswith(b"PK\x03\x04") and extension in _OFFICE:
        return _OFFICE[extension]
    if extension in _TEXTO and b"\x00" not in inicio:
        try:
            inicio.decode("utf-8")
        except UnicodeDecodeError as exc:
            if exc.start < len(inicio) - 4:
                return None
        return _TEXTO[extension]
    return None


def _ruta(clave: str) -> Path:
    base = dir_evidencias()
    ruta = (base / clave).resolve()
    if not ruta.is_relative_to(base):
        raise HTTPException(400, "Ruta de archivo no válida")
    return ruta


def _sha256(ruta: Path) -> str:
    with ruta.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@router.post("/evidencias/{id_evidencia}/archivos", status_code=status.HTTP_201_CREATED)
def cargar_archivo(
    id_evidencia: int,
    request: Request,
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    evidencia = obtener_evidencia(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)
    evidencia = _bloquear(db, id_evidencia)
    verificar_escritura(db, usuario, evidencia.id_caso)

    nombre = Path((archivo.filename or "").replace("\\", "/")).name
    nombre = limpiar_texto(nombre, 255) or "archivo"
    extension = Path(nombre).suffix.lower()
    inicio = archivo.file.read(8192)
    archivo.file.seek(0)
    if not inicio:
        raise HTTPException(422, "El archivo está vacío")
    mime = _tipo_mime(inicio, extension)
    if not mime:
        raise HTTPException(415, "Tipo de archivo no permitido o firma no coincide")

    clave = f"{evidencia.id_caso}/{id_evidencia}/{uuid.uuid4().hex}{extension}"
    ruta = _ruta(clave)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    huella, tamano = hashlib.sha256(), 0
    try:
        with ruta.open("xb") as destino:
            while bloque := archivo.file.read(1024 * 1024):
                tamano += len(bloque)
                if tamano > _max_bytes():
                    raise HTTPException(413, "El archivo excede el tamaño máximo")
                huella.update(bloque)
                destino.write(bloque)
        registro = ArchivoEvidencia(
            id_evidencia=id_evidencia,
            nombre_original=nombre,
            clave_almacenamiento=clave,
            tipo_mime=mime,
            tamano_bytes=tamano,
            hash_sha256=huella.hexdigest(),
            id_usuario_carga=usuario.id_usuario,
        )
        db.add(registro)
        db.flush()
        registrar_movimiento(
            db,
            evidencia,
            "CARGA_ARCHIVO",
            usuario,
            nuevos={
                "id_archivo": registro.id_archivo,
                "nombre_original": nombre,
                "tipo_mime": mime,
                "tamano_bytes": tamano,
                "hash_sha256": registro.hash_sha256,
            },
            accion_bitacora="CARGAR_ARCHIVO",
            ip=_ip(request),
        )
        db.commit()
    except Exception:
        db.rollback()
        ruta.unlink(missing_ok=True)
        raise
    db.refresh(registro)
    return ok(archivo_a_dict(registro), "Archivo cargado")


def _archivo_verificado(db, usuario, id_archivo):
    """Archivo, evidencia y estado de integridad (hash recalculado)."""
    registro = db.get(ArchivoEvidencia, id_archivo)
    if not registro or not registro.activo:
        raise HTTPException(404, "Archivo no encontrado")
    evidencia = obtener_evidencia(db, registro.id_evidencia)
    if not evidencia.activo:
        raise HTTPException(404, "Archivo no encontrado")
    _lectura_sensible(db, usuario, evidencia.id_caso)
    ruta = _ruta(registro.clave_almacenamiento)
    actual = _sha256(ruta) if ruta.is_file() else None
    return registro, evidencia, ruta, actual


def _custodia_verificacion(db, request, usuario, evidencia, registro, actual):
    resultado = {
        "id_archivo": registro.id_archivo,
        "integro": actual == registro.hash_sha256,
        "hash_registrado": registro.hash_sha256,
        "hash_actual": actual,
    }
    registrar_movimiento(
        db, evidencia, "VERIFICACION_HASH", usuario, nuevos=resultado,
        accion_bitacora="VERIFICAR_ARCHIVO", ip=_ip(request),
    )  # fmt: skip
    db.commit()
    return resultado


@router.get("/archivos/{id_archivo}/verificacion")
def verificar_integridad(
    id_archivo: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    registro, evidencia, _, actual = _archivo_verificado(db, usuario, id_archivo)
    resultado = _custodia_verificacion(
        db, request, usuario, evidencia, registro, actual
    )
    if actual is None:
        raise HTTPException(410, "El archivo ya no está en el almacenamiento")
    return ok(resultado, "Archivo íntegro" if resultado["integro"] else "ALTERADO")


@router.get("/archivos/{id_archivo}/descarga")
def descargar_archivo(
    id_archivo: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    registro, evidencia, ruta, actual = _archivo_verificado(db, usuario, id_archivo)
    if actual != registro.hash_sha256:
        _custodia_verificacion(db, request, usuario, evidencia, registro, actual)
        if actual is None:
            raise HTTPException(410, "El archivo ya no está en el almacenamiento")
        raise HTTPException(409, "El archivo no coincide con su SHA-256; no se entrega")
    registrar_movimiento(
        db, evidencia, "DESCARGA_ARCHIVO", usuario,
        nuevos={"id_archivo": id_archivo}, accion_bitacora="DESCARGAR_ARCHIVO",
        ip=_ip(request),
    )  # fmt: skip
    db.commit()
    return FileResponse(
        ruta,
        media_type=registro.tipo_mime,
        filename=registro.nombre_original,
        content_disposition_type="attachment",
        headers={
            "X-Hash-SHA256": registro.hash_sha256,
            "X-Content-Type-Options": "nosniff",
        },
    )
