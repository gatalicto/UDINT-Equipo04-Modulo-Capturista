"""El contrato docs/openapi_eq04.json debe describir lo que la API responde.

Si alguien cambia una respuesta del backend o sobrescribe el OpenAPI con el
que exporta FastAPI (que no trae los esquemas de respuesta), esta prueba falla.
"""

import io
import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from app.capturista.semilla import png_demo
from capturista.conftest import CAPTURISTA, ADMIN, datos_evidencia

CONTRATO = json.loads(
    (
        Path(__file__).resolve().parents[2] / "app" / "capturista" / "openapi_eq04.json"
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
    validador = Draft202012Validator({**esquema, "components": CONTRATO["components"]})
    errores = [
        f"{'/'.join(map(str, e.path))}: {e.message}"
        for e in validador.iter_errors(respuesta.json())
    ]
    assert not errores, f"{metodo.upper()} {url} {respuesta.status_code}: {errores[:3]}"


def test_respuestas_coinciden_con_el_contrato(cliente, crear):
    def llamar(metodo, url, headers=CAPTURISTA, **kw):
        r = getattr(cliente, metodo)(url, headers=headers, **kw)
        _validar(metodo, url, r)
        return r

    persona = crear("PERSONA", {"nombre_completo": "Persona Ficticia"})
    imagen = crear("IMAGEN", {"titulo": "Captura"})
    llamar("get", f"{B}/casos-asignados")
    llamar("get", f"{B}/casos-asignados", headers={})
    llamar("get", f"{B}/tipos-entidad")
    llamar("get", f"{B}/tipos-relacion")
    nuevo = llamar("post", f"{B}/casos/1/evidencias", json=datos_evidencia()).json()[
        "data"
    ]
    llamar(
        "post",
        f"{B}/casos/1/evidencias",
        json=datos_evidencia(atributos={"correo": "x"}),
    )
    llamar("post", f"{B}/casos/1/evidencias", json={"fuente": 1})
    llamar("post", f"{B}/casos/4/evidencias", json=datos_evidencia())
    llamar("get", f"{B}/casos/1/evidencias", params={"q": "ficticia"})
    llamar("get", f"{B}/casos/999/evidencias")
    llamar(
        "put",
        f"{B}/evidencias/{nuevo['id_evidencia']}",
        json={"notas": "n", "motivo": "agregar nota"},
    )
    archivo = llamar(
        "post",
        f"{B}/evidencias/{imagen}/archivos",
        files={"archivo": ("c.png", io.BytesIO(png_demo()), "image/png")},
    ).json()["data"]
    llamar("get", f"{B}/archivos/{archivo['id_archivo']}/verificacion")
    rel = llamar(
        "post",
        f"{B}/evidencias/{persona}/relaciones",
        json={
            "id_evidencia_destino": nuevo["id_evidencia"],
            "tipo_relacion": "USA_CORREO",
        },
    ).json()["data"]
    etq = llamar(
        "post", f"{B}/evidencias/{persona}/etiquetas", json={"nombre": "sospechoso"}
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
    llamar("get", f"{B}/estadisticas")
    llamar("patch", f"{B}/evidencias/{persona}/baja", json={"motivo": "dato duplicado"})


def test_descarga_documenta_el_hash():
    respuesta = CONTRATO["paths"][f"{B}/archivos/{{id_archivo}}/descarga"]["get"][
        "responses"
    ]["200"]
    assert "X-Hash-SHA256" in respuesta["headers"]
