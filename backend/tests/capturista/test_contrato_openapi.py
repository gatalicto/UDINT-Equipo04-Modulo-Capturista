"""El contrato docs/04_integracion/openapi_eq04.json debe describir lo que la API responde.

Si alguien cambia una respuesta del backend o sobrescribe el OpenAPI con el
que exporta FastAPI (que no trae los esquemas de respuesta), esta prueba falla.
"""

import io
import json
import re
from pathlib import Path

import pytest
from jsonschema import FormatChecker
from jsonschema import Draft202012Validator

from app.services.evidencias_semilla import png_demo
from capturista.conftest import CAPTURISTA, ADMIN, datos_evidencia

CONTRATO = json.loads(
    (
        Path(__file__).resolve().parents[3] / "docs" / "04_integracion" / "openapi_eq04.json"
    ).read_text(encoding="utf-8")
)
B = "/api/v1/capturista"


def _esquema(metodo: str, url: str, codigo: int):
    for ruta, operaciones in CONTRATO["paths"].items():
        if re.fullmatch(re.sub(r"\{[^}]+\}", r"[^/]+", ruta), url.split("?")[0]):
            respuesta = operaciones[metodo]["responses"].get(str(codigo))
            assert respuesta, f"{metodo.upper()} {ruta}: código {codigo} no documentado"
            if "$ref" in respuesta:
                nombre = respuesta["$ref"].split("/")[-1]
                respuesta = CONTRATO["components"]["responses"][nombre]
            return respuesta["content"]["application/json"]["schema"]
    pytest.fail(f"Ruta no documentada: {url}")


def _validar(metodo, url, respuesta):
    esquema = _esquema(metodo, url, respuesta.status_code)
    validador = Draft202012Validator({**esquema, "components": CONTRATO["components"]}, format_checker=FormatChecker())
    errores = [
        f"{'/'.join(map(str, e.path))}: {e.message}"
        for e in validador.iter_errors(respuesta.json())
    ]
    assert not errores, f"{metodo.upper()} {url} {respuesta.status_code}: {errores[:3]}"


def test_respuestas_coinciden_con_el_contrato(cliente, crear, monkeypatch):
    def llamar(metodo, url, headers=CAPTURISTA, esperado=200, **kw):
        r = getattr(cliente, metodo)(url, headers=headers, **kw)
        assert r.status_code == esperado, (metodo, url, r.text)
        _validar(metodo, url, r)
        return r

    persona = crear("PERSONA", {"nombre_completo": "Persona Ficticia"})
    imagen = crear("IMAGEN", {"titulo": "Captura"})
    llamar("get", f"{B}/casos-asignados")
    from app import auth_jwt
    with monkeypatch.context() as m:
        m.setattr(auth_jwt, "JWT_AUTH_ENABLED", True)
        llamar("get", f"{B}/casos-asignados", headers={}, esperado=401)
    llamar("get", f"{B}/tipos-entidad")
    llamar("get", f"{B}/tipos-relacion")
    nuevo = llamar("post", f"{B}/casos/1/evidencias", json=datos_evidencia(), esperado=201).json()[
        "data"
    ]
    llamar(
        "post",
        f"{B}/casos/1/evidencias",
        json=datos_evidencia(atributos={"correo": "x"}), esperado=422,
    )
    llamar("post", f"{B}/casos/1/evidencias", json={"fuente": 1}, esperado=422)
    llamar("post", f"{B}/casos/4/evidencias", json=datos_evidencia(), esperado=409)
    llamar("get", f"{B}/casos/1/evidencias", params={"q": "ficticia"})
    llamar("get", f"{B}/casos/999/evidencias", esperado=404)
    llamar(
        "put",
        f"{B}/evidencias/{nuevo['id_evidencia']}",
        json={"notas": "n", "motivo": "agregar nota"},
    )
    archivo = llamar(
        "post",
        f"{B}/evidencias/{imagen}/archivos",
        files={"archivo": ("c.png", io.BytesIO(png_demo()), "image/png")}, esperado=201,
    ).json()["data"]
    llamar("get", f"{B}/archivos/{archivo['id_archivo']}/verificacion")
    rel = llamar(
        "post",
        f"{B}/evidencias/{persona}/relaciones",
        json={
            "id_evidencia_destino": nuevo["id_evidencia"],
            "tipo_relacion": "USA_CORREO",
        }, esperado=201,
    ).json()["data"]
    etq = llamar(
        "post", f"{B}/evidencias/{persona}/etiquetas", json={"nombre": "sospechoso"}, esperado=201
    ).json()["data"]
    llamar("get", f"{B}/etiquetas")
    llamar("get", f"{B}/evidencias/{persona}")
    llamar("get", f"{B}/evidencias/{persona}/custodia")
    llamar("get", f"{B}/casos/1/grafo")
    llamar("delete", f"{B}/evidencias/{persona}/etiquetas/{etq['id_etiqueta']}")
    llamar(
        "patch",
        f"{B}/relaciones/{rel['id_relacion']}/baja",
        json={"motivo": "vínculo erróneo"},
    )
    llamar("get", f"{B}/casos/1/resumen", headers=ADMIN)
    llamar("get", f"{B}/estadisticas", headers=ADMIN)
    llamar("get", f"{B}/estadisticas", esperado=403)
    llamar("patch", f"{B}/evidencias/{persona}/baja", json={"motivo": "dato duplicado"})


def test_descarga_documenta_el_hash():
    respuesta = CONTRATO["paths"][f"{B}/archivos/{{id_archivo}}/descarga"]["get"][
        "responses"
    ]["200"]
    assert "X-Hash-SHA256" in respuesta["headers"]


def test_rutas_montadas_sin_duplicados():
    from app.main import app
    from fastapi.routing import APIRoute
    from collections import Counter
    metodos = {"get", "post", "put", "patch", "delete", "head", "options"}
    objetivo = {(ruta, metodo.upper()) for ruta, ops in CONTRATO["paths"].items()
                for metodo in ops if metodo in metodos}
    montadas = Counter((r.path, m) for r in app.routes if isinstance(r, APIRoute)
                        for m in r.methods)
    for ruta, metodo in objetivo:
        assert montadas[(ruta, metodo)] == 1, (ruta, metodo, montadas[(ruta, metodo)])


def test_baja_historica_contrato(cliente, crear):
    a, b = crear(), crear("PERSONA", {"nombre_completo": "Persona ficticia"})
    url = f"{B}/evidencias/{a}/relaciones"
    r = cliente.post(url, json={"id_evidencia_destino": b, "tipo_relacion": "ASOCIADO_CON"}, headers=CAPTURISTA)
    assert r.status_code == 201, r.text
    _validar("post", url, r)
    rid = r.json()["data"]["id_relacion"]
    url = f"{B}/evidencias/{b}/baja"
    r = cliente.patch(url, json={"motivo": "Baja ficticia"}, headers=CAPTURISTA)
    assert r.status_code == 200, r.text
    _validar("patch", url, r)
    url = f"{B}/relaciones/{rid}/baja"
    r = cliente.patch(url, json={"motivo": "Retirar vínculo histórico"}, headers=CAPTURISTA)
    assert r.status_code == 200, r.text
    _validar("patch", url, r)
