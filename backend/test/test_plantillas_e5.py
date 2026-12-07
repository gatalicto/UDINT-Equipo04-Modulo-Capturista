"""Pruebas unitarias y de integración del adaptador de plantillas Equipo 5."""

from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app.services.plantillas import (
    ErrorPlantillaHistorica,
    construir_catalogo_tipos,
    inyectar_metadatos_plantilla,
    normalizar_plantilla_e5,
    resolver_plantilla_creacion,
    resolver_plantilla_edicion,
    sanitizar_atributos_cliente,
)
from app.services.validacion import validar_valor


def _tipo_telefono_local():
    return SimpleNamespace(
        id_tipo_entidad=4,
        clave="TELEFONO",
        nombre="Teléfono",
        descripcion="Número telefónico",
        requiere_archivo=False,
        activo=True,
        atributos=[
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
        ],
    )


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

    # Valida opción normalizada {valor, etiqueta}
    validar_valor(norm["campos"][1], "telcel")
    with pytest.raises(HTTPException):
        validar_valor(norm["campos"][1], "invalido")


def test_proteccion_metadatos_contra_spoofing_cliente():
    atributos_maliciosos = {
        "numero": "+524441234567",
        "_plantilla": {"origen": "FALSO", "id": "hack", "version": 999},
    }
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

    # Si E5 devuelve 404 / None para la versión histórica, NO hace fallback local; bloquea con 409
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
        assert alta["version"] == 1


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


def test_e5_401_403_no_se_oculta():
    import httpx
    from app.services import plantillas as pl

    class R:
        status_code = 403

    class C:
        def __init__(self, *a, **k): ...
        def __enter__(self): return self
        def __exit__(self, *a): ...
        def get(self, *a, **k): return R()

    with patch.object(pl, "_base_url_plantillas", return_value="http://e5/plantillas"), \
         patch.object(httpx, "Client", C):
        with pytest.raises(HTTPException) as exc:
            pl.consultar_detalle_e5("telefono", "Bearer x")
    assert exc.value.status_code == 403
