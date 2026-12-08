"""RF-04.08: formularios dinámicos con las plantillas del Equipo 5."""

import httpx

from app.services.evidencias_config import config
from app.services import evidencias_plantillas as plantillas
from capturista.conftest import CAPTURISTA, datos_evidencia

PLANTILLA_EQ5 = {
    "ok": True,
    "data": [
        {
            "clave_tipo": "CORREO",
            "campos": [
                {
                    "nombre": "correo",
                    "etiqueta": "Correo",
                    "tipo": "correo",
                    "requerido": True,
                    "principal": True,
                },
                {
                    "nombre": "fuga_conocida",
                    "etiqueta": "Aparece en filtración",
                    "tipo": "booleano",
                    "requerido": True,
                },
            ],
        }
    ],
}


class _Respuesta:
    def __init__(self, datos):
        self._datos = datos

    def raise_for_status(self):
        return None

    def json(self):
        return self._datos


def _usar_plantillas(monkeypatch, funcion_get):
    monkeypatch.setattr(config, "plantillas_url", "http://eq5.local/api/v1/plantillas")
    monkeypatch.setattr(plantillas, "_CACHE", {"momento": 0.0, "datos": {}})
    monkeypatch.setattr(plantillas.httpx, "get", funcion_get)


def test_usa_campos_del_equipo_5_cuando_estan_disponibles(cliente, monkeypatch):
    _usar_plantillas(monkeypatch, lambda *a, **k: _Respuesta(PLANTILLA_EQ5))
    tipos = {
        t["clave"]: t
        for t in cliente.get(
            "/api/v1/capturista/tipos-entidad", headers=CAPTURISTA
        ).json()["data"]
    }
    assert tipos["CORREO"]["origen_plantilla"] == "EQUIPO_5"
    assert [c["nombre"] for c in tipos["CORREO"]["campos"]] == [
        "correo",
        "fuga_conocida",
    ]
    assert tipos["IP"]["origen_plantilla"] == "CATALOGO_LOCAL"

    # El backend valida contra la plantilla del Eq. 5: el campo nuevo es obligatorio
    falta = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(),
        headers=CAPTURISTA,
    )
    assert falta.status_code == 422
    completa = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(
            atributos={"correo": "a@b.example", "fuga_conocida": True}
        ),
        headers=CAPTURISTA,
    )
    assert completa.status_code == 201


def test_si_el_equipo_5_no_responde_usa_el_catalogo_local(cliente, monkeypatch):
    def falla(*_, **__):
        raise httpx.ConnectError("sin conexión")

    _usar_plantillas(monkeypatch, falla)
    tipos = cliente.get("/api/v1/capturista/tipos-entidad", headers=CAPTURISTA).json()[
        "data"
    ]
    assert all(t["origen_plantilla"] == "CATALOGO_LOCAL" for t in tipos)
    assert (
        cliente.post(
            "/api/v1/capturista/casos/1/evidencias",
            json=datos_evidencia(),
            headers=CAPTURISTA,
        ).status_code
        == 201
    )
