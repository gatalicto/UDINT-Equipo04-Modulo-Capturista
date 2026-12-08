"""Pruebas unitarias y de integración del adaptador de plantillas Equipo 5."""

from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app.services.plantillas import (
    ErrorPlantillaHistorica,
    clasificar_metadatos_plantilla,
    construir_catalogo_tipos,
    es_campo_institucional,
    fijar_principal,
    inyectar_metadatos_plantilla,
    normalizar_plantilla_e5,
    proyectar_plantilla_e5,
    rechazar_metadatos_cliente,
    resolver_plantilla_creacion,
    resolver_plantilla_edicion,
    sanitizar_atributos_cliente,
)
from app.services.validacion import validar_valor


def _tipo_local(clave="TELEFONO", nombre="Teléfono", id_tipo=4, requiere_archivo=False, atributos=None):
    if atributos is None:
        atributos = [
            {
                "nombre": "numero",
                "etiqueta": "Número",
                "tipo": "telefono",
                "requerido": True,
                "principal": True,
            },
            {
                "nombre": "tipo_linea",
                "etiqueta": "Tipo de línea",
                "tipo": "seleccion",
                "requerido": False,
                "opciones": ["MOVIL", "FIJO", "VOIP"],
            },
        ]
    return SimpleNamespace(
        id_tipo_entidad=id_tipo,
        clave=clave,
        nombre=nombre,
        descripcion=nombre,
        requiere_archivo=requiere_archivo,
        activo=True,
        atributos=atributos,
    )


def _tipo_telefono_local():
    return _tipo_local()


def test_normalizacion_e5_a_catalogo_v03():
    detalle_e5 = {
        "id": "telefono",
        "clave_tipo": "TELEFONO",
        "nombre": "Teléfono OSINT",
        "version": 2,
        "campos": [
            {
                "nombre": "numero",
                "etiqueta": "Número telefónico",
                "tipo": "phone",
                "obligatorio": True,
                "principal": True,
            },
            {
                "nombre": "operador",
                "etiqueta": "Operador",
                "tipo": "select",
                "obligatorio": False,
                "opciones": [
                    {"valor": "telcel", "etiqueta": "Telcel"},
                    {"valor": "att", "etiqueta": "AT&T"},
                ],
            },
            {
                "nombre": "etiquetas_extra",
                "etiqueta": "Tags",
                "tipo": "string",
                "multiple": True,
            },
        ],
    }

    norm = normalizar_plantilla_e5(detalle_e5)
    assert norm["origen"] == "EQUIPO_5"
    assert norm["id"] == "telefono"
    assert norm["version"] == 2
    assert norm["campos"][0]["tipo"] == "telefono"
    assert norm["campos"][0]["requerido"] is True
    assert norm["campos"][1]["tipo"] == "seleccion"
    assert norm["campos"][1]["opciones"] == ["telcel", "att"]
    assert norm["campos"][1]["opciones_detalle"] == [
        {"valor": "telcel", "etiqueta": "Telcel"},
        {"valor": "att", "etiqueta": "AT&T"},
    ]
    assert norm["campos"][2]["multiple"] is True

    validar_valor(norm["campos"][1], "telcel")
    with pytest.raises(HTTPException):
        validar_valor(norm["campos"][1], "invalido")


def test_proteccion_metadatos_contra_spoofing_cliente():
    atributos_maliciosos = {
        "numero": "+524441234567",
        "_plantilla": {"origen": "FALSO", "id": "hack", "version": 999},
    }
    with pytest.raises(HTTPException) as exc:
        rechazar_metadatos_cliente(atributos_maliciosos)
    assert exc.value.status_code == 422

    limpios = sanitizar_atributos_cliente(atributos_maliciosos)
    assert "_plantilla" not in limpios

    plantilla_e5 = {"origen": "EQUIPO_5", "id": "telefono", "version": 1}
    guardados = inyectar_metadatos_plantilla(limpios, plantilla_e5)
    assert guardados["_plantilla"] == {
        "origen": "EQUIPO_5",
        "id": "telefono",
        "version": 1,
    }


def test_edicion_historica_usa_version_exacta_y_bloquea_si_no_existe():
    tipo = _tipo_telefono_local()
    atributos_en_bd = {
        "numero": "+524441234567",
        "campo_legado_v1": "dato_antiguo",
        "_plantilla": {"origen": "EQUIPO_5", "id": "telefono", "version": 1},
    }

    plantilla_v1 = {
        "id": "telefono",
        "clave_tipo": "TELEFONO",
        "version": 1,
        "campos": [
            {"nombre": "numero", "tipo": "telefono", "requerido": True, "principal": True},
            {"nombre": "campo_legado_v1", "tipo": "string", "requerido": False},
        ],
    }

    with patch("app.services.plantillas.consultar_detalle_e5", return_value=plantilla_v1) as mock_get:
        resuelta = resolver_plantilla_edicion(tipo, atributos_en_bd, "Bearer jwt-demo")
        mock_get.assert_called_once_with("telefono", "Bearer jwt-demo", version=1)
        assert resuelta["version"] == 1
        assert any(c["nombre"] == "campo_legado_v1" for c in resuelta["campos"])

    with patch("app.services.plantillas.consultar_detalle_e5", return_value=None):
        with pytest.raises(ErrorPlantillaHistorica) as exc_info:
            resolver_plantilla_edicion(tipo, atributos_en_bd, "Bearer jwt-demo")
        assert exc_info.value.codigo_http == 409


def test_respaldo_local_en_catalogo_y_alta_si_e5_no_responde():
    tipo = _tipo_telefono_local()
    with patch("app.services.plantillas.consultar_listado_e5", return_value=[]):
        catalogo = construir_catalogo_tipos([tipo], "Bearer jwt-demo")
        assert len(catalogo) == 1
        assert catalogo[0]["origen_plantilla"] == "CATALOGO_LOCAL"

    with patch("app.services.plantillas.consultar_detalle_e5", return_value=None):
        alta = resolver_plantilla_creacion(tipo, "Bearer jwt-demo")
        assert alta["origen"] == "CATALOGO_LOCAL"
        assert alta["id"] is None and alta["version"] is None


def _e5(version, pid="telefono"):
    return {
        "id": pid,
        "clave_tipo": "TELEFONO",
        "version": version,
        "campos": [{"nombre": "numero", "tipo": "phone", "obligatorio": True, "principal": True}],
    }


def test_alta_409_si_version_ya_no_es_vigente():
    tipo = _tipo_telefono_local()
    ref = {"origen": "EQUIPO_5", "id": "telefono", "version": 1}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5(2)):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(tipo, None, referencia=ref)
    assert exc.value.status_code == 409
    assert exc.value.detail["codigo"] == "PLANTILLA_VERSION_CONFLICTO"
    assert exc.value.detail["version_vigente"] == 2


def test_alta_con_version_vigente_y_catalogo_local():
    tipo = _tipo_telefono_local()
    ref = {"origen": "EQUIPO_5", "id": "telefono", "version": 2}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5(2)):
        assert resolver_plantilla_creacion(tipo, None, referencia=ref)["version"] == 2
    local = resolver_plantilla_creacion(tipo, None, referencia={"origen": "CATALOGO_LOCAL"})
    assert local["origen"] == "CATALOGO_LOCAL"
    assert local["id"] is None and local["version"] is None


def test_alta_bloqueada_sin_id_version_o_tipo_distinto():
    tipo = _tipo_telefono_local()
    with pytest.raises(HTTPException) as exc:
        resolver_plantilla_creacion(tipo, None, referencia={"origen": "EQUIPO_5", "id": "x"})
    assert exc.value.status_code == 422
    otro = dict(_e5(1), clave_tipo="CORREO")
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=otro):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(
                tipo, None, referencia={"origen": "EQUIPO_5", "id": "telefono", "version": 1}
            )
    assert exc.value.status_code == 422


def test_historica_exige_coincidencia_exacta():
    tipo = _tipo_telefono_local()
    attrs = {"_plantilla": {"origen": "EQUIPO_5", "id": "telefono", "version": 1}}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5(3)):
        with pytest.raises(ErrorPlantillaHistorica):
            resolver_plantilla_edicion(tipo, attrs, None)
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5(1)):
        assert resolver_plantilla_edicion(tipo, attrs, None)["version"] == 1


@pytest.mark.parametrize("codigo", [401, 403])
def test_e5_401_403_no_se_oculta(codigo):
    import httpx
    from app.services import plantillas as pl

    class R:
        status_code = codigo

    class C:
        def __init__(self, *a, **k): ...
        def __enter__(self): return self
        def __exit__(self, *a): ...
        def get(self, *a, **k): return R()

    with patch.object(pl, "_base_url_plantillas", return_value="http://e5/plantillas"), \
         patch.object(httpx, "Client", C):
        with pytest.raises(HTTPException) as exc:
            pl.consultar_detalle_e5("telefono", "Bearer x")
    assert exc.value.status_code == codigo


def test_historica_sin_id_version_o_tipo_se_bloquea():
    tipo = _tipo_telefono_local()
    attrs = {"_plantilla": {"origen": "EQUIPO_5", "id": "telefono", "version": 1}}
    for quitar in ("id", "version", "clave_tipo"):
        det = _e5(1)
        det.pop(quitar)
        with patch("app.services.plantillas.consultar_detalle_e5", return_value=det):
            with pytest.raises(ErrorPlantillaHistorica):
                resolver_plantilla_edicion(tipo, attrs, None)
    det = dict(_e5(1), version="abc")
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=det):
        with pytest.raises(ErrorPlantillaHistorica):
            resolver_plantilla_edicion(tipo, attrs, None)


def test_alta_bloqueada_si_e5_no_envia_version():
    tipo = _tipo_telefono_local()
    det = _e5(1)
    det.pop("version")
    ref = {"origen": "EQUIPO_5", "id": "telefono", "version": 1}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=det):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(tipo, None, referencia=ref)
    assert exc.value.status_code == 503
    assert exc.value.detail["codigo"] == "PLANTILLA_NO_DISPONIBLE"
    assert normalizar_plantilla_e5(det)["version"] is None


def test_tipo_dato_y_catalogo_sin_ids_ficticios():
    det = {"id": "p", "version": 1, "campos": [{"nombre": "n", "tipo_dato": "integer"}]}
    assert normalizar_plantilla_e5(det)["campos"][0]["tipo"] == "numero"
    with patch("app.services.plantillas.consultar_listado_e5", return_value=[]):
        cat = construir_catalogo_tipos([_tipo_telefono_local()], None)
    assert cat[0]["referencia_plantilla"] == {"origen": "CATALOGO_LOCAL"}
    assert cat[0]["plantilla_id"] is None and cat[0]["version_plantilla"] is None


def _resp(codigo):
    class R:
        status_code = codigo

        def json(self):
            return []

        def raise_for_status(self):
            if codigo >= 500:
                import httpx

                raise httpx.HTTPError("caído")

    return R()


def _cliente(resp):
    class C:
        def __init__(self, *a, **k): ...
        def __enter__(self): return self
        def __exit__(self, *a): ...
        def get(self, *a, **k): return resp

    return C


@pytest.mark.parametrize("codigo", [401, 403])
def test_listado_propaga_401_403_y_503_es_indisponibilidad(codigo):
    import httpx
    from app.services import plantillas as pl

    with patch.object(pl, "_base_url_plantillas", return_value="http://e5/plantillas"):
        with patch.object(httpx, "Client", _cliente(_resp(codigo))):
            with pytest.raises(HTTPException) as exc:
                pl.consultar_listado_e5("Bearer x")
        assert exc.value.status_code == codigo
        with patch.object(httpx, "Client", _cliente(_resp(503))):
            assert pl.consultar_listado_e5("Bearer x") == []


def test_solo_lectura_e_historicos_en_edicion():
    from app.routers.evidencias import _atributos_edicion

    tipo = SimpleNamespace(clave="X")
    campos = [
        {"nombre": "a", "tipo": "texto", "principal": True, "requerido": True},
        {"nombre": "ro", "tipo": "texto", "solo_lectura": True},
        {"nombre": "oc", "tipo": "texto", "oculto": True},
    ]
    actuales = {
        "a": " Viejo ",
        "ro": "fijo",
        "oc": "secreto",
        "viejo": 1,
        "_plantilla": {"origen": "CATALOGO_LOCAL"},
    }
    limpios, _ = _atributos_edicion(tipo, actuales, {"a": " Viejo ", "ro": "fijo"}, campos)
    assert limpios == {"a": " Viejo ", "ro": "fijo", "oc": "secreto", "viejo": 1}
    with pytest.raises(HTTPException) as exc:
        _atributos_edicion(tipo, actuales, {"a": "Nuevo", "ro": "otro"}, campos)
    assert exc.value.status_code == 422
    with pytest.raises(HTTPException):
        _atributos_edicion(tipo, actuales, {"a": "Nuevo", "oc": "alterado"}, campos)
    with pytest.raises(HTTPException):
        _atributos_edicion(tipo, actuales, {"a": "Nuevo", "viejo": 2}, campos)
    with pytest.raises(HTTPException):
        _atributos_edicion(tipo, actuales, {"a": "Nuevo", "viejo": True}, campos)


def _e5_institucional(version=1):
    """Plantilla estilo E5: tipo_entidad y campos institucionales/analíticos."""
    inst = {"requerido": True, "oculto": True, "solo_lectura": True, "tipo_dato": "numero"}
    return {
        "id": "telefono",
        "tipo_entidad": "telefono",
        "version": version,
        "activa": True,
        "campos": [
            dict(inst, nombre="id_caso"),
            dict(inst, nombre="numero_caso", tipo_dato="texto"),
            {"nombre": "titulo_caso", "tipo_dato": "texto", "solo_lectura": True},
            {"nombre": "categoria_delito", "tipo_dato": "texto", "solo_lectura": True},
            {"nombre": "prioridad_caso", "tipo_dato": "lista", "solo_lectura": True},
            {"nombre": "estatus_caso", "tipo_dato": "lista", "solo_lectura": True},
            {"nombre": "fecha_captura", "tipo_dato": "fecha", "obligatorio": True},
            dict(inst, nombre="id_capturista"),
            {
                "nombre": "nivel_confianza",
                "tipo_dato": "lista",
                "obligatorio": True,
                "opciones": ["Confirmado", "Probable", "Posible", "Sin verificar"],
            },
            {"nombre": "numero", "tipo_dato": "telefono", "obligatorio": True},
            {"nombre": "operador", "tipo_dato": "texto"},
        ],
    }


def test_institucionales_se_marcan_y_no_son_requeridos():
    norm = normalizar_plantilla_e5(_e5_institucional())
    assert norm["clave_tipo"] == "TELEFONO" and norm["clave_tipo_explicita"] is True
    inst = [c for c in norm["campos"] if es_campo_institucional(c)]
    assert [c["nombre"] for c in inst] == [
        "id_caso",
        "numero_caso",
        "titulo_caso",
        "categoria_delito",
        "prioridad_caso",
        "estatus_caso",
        "fecha_captura",
        "id_capturista",
    ]
    for c in inst:
        assert c["institucional"] and c["oculto"] and c["solo_lectura"]
        assert c["requerido"] is False and c["obligatorio"] is False and not c["principal"]
    confianza = next(c for c in norm["campos"] if c["nombre"] == "nivel_confianza")
    assert confianza["analitico"] is True and confianza["requerido"] is False


def test_principal_corresponde_al_tipo_y_no_al_primer_obligatorio():
    tipo = _tipo_telefono_local()
    norm = fijar_principal(normalizar_plantilla_e5(_e5_institucional()), tipo)
    assert [c["nombre"] for c in norm["campos"] if c["principal"]] == ["numero"]

    otro = SimpleNamespace(clave="VEHICULO", atributos=[])
    sin = fijar_principal(normalizar_plantilla_e5(_e5_institucional()), otro)
    assert not any(c["principal"] for c in sin["campos"])

    # El principal semántico de E4 (numero) gana incluso si E5 marca operador como principal
    det = _e5_institucional()
    det["campos"][0]["principal"] = True
    det["campos"][10]["principal"] = True  # operador
    norm = fijar_principal(normalizar_plantilla_e5(det), tipo)
    assert [c["nombre"] for c in norm["campos"] if c["principal"]] == ["numero"]


def test_alta_e5_con_institucionales_resuelve_principal():
    tipo = _tipo_telefono_local()
    ref = {"origen": "EQUIPO_5", "id": "telefono", "version": 1}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5_institucional()):
        plantilla = resolver_plantilla_creacion(tipo, None, referencia=ref)
    assert [c["nombre"] for c in plantilla["campos"] if c["principal"]] == ["numero"]


def test_alta_bloqueada_si_no_se_determina_principal():
    tipo = SimpleNamespace(clave="OTRO_TIPO", atributos=[])
    det = {
        "id": "otro",
        "tipo_entidad": "otro_tipo",
        "version": 1,
        "campos": [{"nombre": "campo_sin_pista", "tipo_dato": "texto", "obligatorio": True}],
    }
    ref = {"origen": "EQUIPO_5", "id": "otro", "version": 1}
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=det):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(tipo, None, referencia=ref)
    assert exc.value.status_code == 422


def test_compatibilidad_exige_plantilla_completa_y_mismo_tipo():
    tipo = _tipo_telefono_local()
    sin_tipo = _e5_institucional()
    sin_tipo.pop("tipo_entidad")
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=sin_tipo):
        assert resolver_plantilla_creacion(tipo, None)["origen"] == "CATALOGO_LOCAL"
    otro_tipo = dict(_e5_institucional(), tipo_entidad="CORREO")
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=otro_tipo):
        assert resolver_plantilla_creacion(tipo, None)["origen"] == "CATALOGO_LOCAL"
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5_institucional()):
        assert resolver_plantilla_creacion(tipo, None)["origen"] == "EQUIPO_5"


def test_catalogo_omite_plantillas_incompletas_o_sin_principal():
    tipo = _tipo_telefono_local()
    listado = [{"id": "telefono"}]
    incompleta = _e5_institucional()
    incompleta.pop("version")
    with patch("app.services.plantillas.consultar_listado_e5", return_value=listado), \
         patch("app.services.plantillas.consultar_detalle_e5", return_value=incompleta):
        assert construir_catalogo_tipos([tipo], None)[0]["origen_plantilla"] == "CATALOGO_LOCAL"
    with patch("app.services.plantillas.consultar_listado_e5", return_value=listado), \
         patch("app.services.plantillas.consultar_detalle_e5", return_value=_e5_institucional()):
        item = construir_catalogo_tipos([tipo], None)[0]
    assert item["origen_plantilla"] == "EQUIPO_5"
    assert [c["nombre"] for c in item["campos"] if c["principal"]] == ["numero"]


def test_tipo_dato_sin_equivalencia_se_conserva_para_diagnostico():
    det = {
        "id": "p",
        "version": 1,
        "campos": [
            {"nombre": "v", "tipo_dato": "vinculo"},
            {"nombre": "ev", "tipo_dato": "evidencia"},
            {"nombre": "ls", "tipo_dato": "lista", "opciones": ["A", "B"]},
            {"nombre": "desc", "tipo_dato": "tipo_experimental_e5"},
        ],
    }
    campos = {c["nombre"]: c for c in normalizar_plantilla_e5(det)["campos"]}
    assert campos["v"]["tipo"] == "vinculo" and campos["v"]["es_referencia"] is True
    assert campos["ev"]["tipo"] == "evidencia" and campos["ev"]["es_referencia"] is True
    assert campos["ls"]["tipo"] == "seleccion"
    assert campos["desc"]["tipo"] == "desconocido" and campos["desc"]["tipo_origen_e5"] == "tipo_experimental_e5"
    with pytest.raises(HTTPException):
        validar_valor(campos["desc"], "valor")
    with pytest.raises(HTTPException):
        validar_valor(campos["v"], "texto libre prohibido")
    validar_valor(campos["v"], 12)


def test_alta_y_edicion_no_exigen_ni_aceptan_institucionales():
    from app.routers.evidencias import _atributos_edicion, _valor_principal

    tipo = _tipo_telefono_local()
    campos = fijar_principal(normalizar_plantilla_e5(_e5_institucional()), tipo)["campos"]
    limpios, principal = _valor_principal(tipo, {"numero": "+524441234567"}, campos)
    assert principal == "+524441234567"
    assert not set(limpios) & {"id_caso", "numero_caso", "id_capturista"}
    with pytest.raises(HTTPException) as exc:
        _valor_principal(tipo, {"numero": "+524441234567", "id_capturista": 99}, campos)
    assert exc.value.status_code == 422

    actuales = {"numero": "+524441234567", "id_caso": 7}
    with pytest.raises(HTTPException):
        _atributos_edicion(tipo, actuales, {"numero": "+524441234567", "id_caso": 8}, campos)
    limpios, _ = _atributos_edicion(
        tipo, actuales, {"numero": "+524441234567", "id_caso": 7}, campos
    )
    assert limpios["id_caso"] == 7


def test_institucionales_con_valor_del_contexto_se_aceptan_y_no_se_guardan():
    from app.routers.evidencias import _atributos_edicion, _valor_principal

    tipo = _tipo_telefono_local()
    campos = fijar_principal(normalizar_plantilla_e5(_e5_institucional()), tipo)["campos"]
    ctx = {
        "id_caso": 7,
        "id_capturista": 3,
        "numero_caso": "UDINT-2026-0007",
        "titulo_caso": "Caso Fraude",
        "categoria_delito": "Fraude",
        "prioridad_caso": "ALTA",
        "estatus_caso": "ABIERTO",
    }
    enviados = {
        "numero": "+524441234567",
        "id_caso": 7,
        "id_capturista": "3",
        "numero_caso": "UDINT-2026-0007",
        "titulo_caso": "Caso Fraude",
        "fecha_captura": "2026-12-07",
    }
    limpios, principal = _valor_principal(tipo, enviados, campos, contexto=ctx)
    assert principal == "+524441234567"
    assert not set(limpios) & set(ctx) and "fecha_captura" not in limpios

    with pytest.raises(HTTPException):
        _valor_principal(tipo, dict(enviados, id_caso=8), campos, contexto=ctx)
    with pytest.raises(HTTPException):
        _valor_principal(tipo, dict(enviados, fecha_captura="fecha-invalida"), campos, contexto=ctx)

    actuales = {"numero": "+524441234567"}
    limpios, _ = _atributos_edicion(
        tipo, actuales, {"numero": "+524441234567", "id_caso": 7}, campos, contexto=ctx
    )
    assert "id_caso" not in limpios


# --- Nuevos tests sexta auditoría (puntos 1 al 7) --------------------------


def test_mapeo_siete_plantillas_a_nueve_tipos_y_subtipos():
    from app.routers.evidencias import _valor_principal

    plantillas_e5 = [
        {"id": "persona", "tipo_entidad": "persona", "version": 1, "campos": [{"nombre": "nombre_completo", "tipo_dato": "texto", "obligatorio": True}]},
        {"id": "cuenta", "tipo_entidad": "cuenta", "version": 1, "campos": [
            {"nombre": "nombre_usuario", "tipo_dato": "texto", "obligatorio": True},
            {"nombre": "plataforma", "tipo_dato": "lista", "obligatorio": True, "opciones": ["Instagram", "X (Twitter)"]},
            {"nombre": "url_perfil", "tipo_dato": "url", "obligatorio": True},
        ]},
        {"id": "correo", "tipo_entidad": "correo", "version": 1, "campos": [{"nombre": "direccion", "tipo_dato": "correo", "obligatorio": True}]},
        {"id": "telefono", "tipo_entidad": "telefono", "version": 1, "campos": [{"nombre": "numero", "tipo_dato": "telefono", "obligatorio": True}]},
        {"id": "dominio_ip", "tipo_entidad": "dominio_ip", "version": 1, "campos": [
            {"nombre": "valor", "tipo_dato": "texto", "obligatorio": True},
            {"nombre": "tipo", "tipo_dato": "lista", "obligatorio": True, "opciones": ["Dominio", "Subdominio", "IPv4", "IPv6"]},
        ]},
        {"id": "organizacion", "tipo_entidad": "organizacion", "version": 1, "campos": [
            {"nombre": "nombre", "tipo_dato": "texto", "obligatorio": True},
            {"nombre": "rfc", "tipo_dato": "texto", "obligatorio": False},
        ]},
        {"id": "ubicacion", "tipo_entidad": "ubicacion", "version": 1, "campos": [{"nombre": "nombre_lugar", "tipo_dato": "texto", "obligatorio": True}]},
    ]
    por_id = {p["id"]: p for p in plantillas_e5}
    tipos = [
        _tipo_local("PERSONA", "Persona", 1, False, [{"nombre": "nombre_completo", "tipo": "texto", "principal": True}]),
        _tipo_local("ALIAS", "Alias", 2, False, [{"nombre": "usuario", "tipo": "texto", "principal": True}]),
        _tipo_local("CORREO", "Correo", 3, False, [{"nombre": "correo", "tipo": "correo", "principal": True}]),
        _tipo_local("TELEFONO", "Teléfono", 4),
        _tipo_local("DOMINIO", "Dominio", 5, False, [{"nombre": "dominio", "tipo": "dominio", "principal": True}]),
        _tipo_local("IP", "IP", 6, False, [{"nombre": "direccion_ip", "tipo": "ip", "principal": True}]),
        _tipo_local("PERFIL_RED_SOCIAL", "Perfil", 7, False, [{"nombre": "url_perfil", "tipo": "url", "principal": True}]),
        _tipo_local("UBICACION", "Ubicación", 8, False, [{"nombre": "descripcion", "tipo": "texto", "principal": True}]),
        _tipo_local("ORGANIZACION", "Organización", 9, False, [{"nombre": "nombre", "tipo": "texto", "principal": True}]),
        _tipo_local("VEHICULO", "Vehículo", 10, False, [{"nombre": "placa", "tipo": "texto", "principal": True}]),
        _tipo_local("IMAGEN", "Imagen", 11, True, [{"nombre": "titulo", "tipo": "texto", "principal": True}]),
        _tipo_local("DOCUMENTO", "Documento", 12, True, [{"nombre": "titulo", "tipo": "texto", "principal": True}]),
    ]

    with patch("app.services.plantillas.consultar_listado_e5", return_value=[{"id": k} for k in por_id]), \
         patch("app.services.plantillas.consultar_detalle_e5", side_effect=lambda pid, *a, **k: por_id.get(pid)):
        cat = {item["clave"]: item for item in construir_catalogo_tipos(tipos, None)}

    e5_claves = {k for k, v in cat.items() if v["origen_plantilla"] == "EQUIPO_5"}
    local_claves = {k for k, v in cat.items() if v["origen_plantilla"] == "CATALOGO_LOCAL"}
    assert e5_claves == {
        "PERSONA", "ALIAS", "PERFIL_RED_SOCIAL", "CORREO", "TELEFONO",
        "DOMINIO", "IP", "ORGANIZACION", "UBICACION",
    }
    assert local_claves == {"VEHICULO", "IMAGEN", "DOCUMENTO"}
    assert all(c["nombre"] != "rfc" for c in cat["ORGANIZACION"]["campos"])

    # ALIAS no exige url_perfil; PERFIL_RED_SOCIAL exige url_perfil y no nombre_usuario
    _, p_alias = _valor_principal(tipos[1], {"nombre_usuario": "@demo", "plataforma": "Instagram"}, cat["ALIAS"]["campos"])
    assert p_alias == "Instagram:@demo"
    _, p_perfil = _valor_principal(
        tipos[6],
        {"url_perfil": "https://instagram.com/demo", "plataforma": "Instagram"},
        cat["PERFIL_RED_SOCIAL"]["campos"],
    )
    assert p_perfil == "https://instagram.com/demo"

    # DOMINIO rechaza IPs; IP rechaza dominios y valida versión IPv4/IPv6
    with pytest.raises(HTTPException):
        _valor_principal(tipos[4], {"valor": "192.0.2.1", "tipo": "Dominio"}, cat["DOMINIO"]["campos"])
    _, p_dom = _valor_principal(tipos[4], {"valor": "sub.ficticio.example", "tipo": "Subdominio"}, cat["DOMINIO"]["campos"])
    assert p_dom == "sub.ficticio.example"
    with pytest.raises(HTTPException):
        _valor_principal(tipos[5], {"valor": "192.0.2.1", "tipo": "IPv6"}, cat["IP"]["campos"])
    _, p_ip = _valor_principal(tipos[5], {"valor": "192.0.2.1", "tipo": "IPv4"}, cat["IP"]["campos"])
    assert p_ip == "192.0.2.1"


def test_camino_antiguo_y_metadatos_danados_no_se_enmascaran():
    tipo = _tipo_telefono_local()

    # Camino heredado con plantilla_id incompatible o inactiva se bloquea (no cae a local)
    inactiva = dict(_e5_institucional(), activa=False)
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=inactiva):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(tipo, None, plantilla_id_e5="telefono")
    assert exc.value.status_code == 503

    incompatible = dict(_e5_institucional(), id="correo", tipo_entidad="correo")
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=incompatible):
        with pytest.raises(HTTPException) as exc:
            resolver_plantilla_creacion(tipo, None, plantilla_id_e5="correo")
    assert exc.value.status_code == 422

    # Metadatos dañados o desconocidos nunca se clasifican como SIN_REFERENCIA ni CATALOGO_LOCAL
    for corrupto in (
        {"_plantilla": "corrupto"},
        {"_plantilla": {"origen": "OTRO_ORIGEN"}},
        {"_plantilla": {"origen": "EQUIPO_5", "id": "", "version": "x"}},
        {"_plantilla": {"origen": "CATALOGO_LOCAL", "id": "falso", "version": 1}},
    ):
        estado, _ = clasificar_metadatos_plantilla(corrupto)
        assert estado == "INVALIDA"
        with pytest.raises(ErrorPlantillaHistorica):
            resolver_plantilla_edicion(tipo, corrupto, None)
