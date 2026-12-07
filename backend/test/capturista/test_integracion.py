"""API que el Equipo 4 provee a los Equipos 3 y 8 (y lectura para 5, 7, 9 y 10)."""

import io

from app.capturista.semilla import png_demo
from capturista.conftest import CAPTURISTA, ADMIN

BASE = "/api/v1/capturista"


def test_resumen_por_caso_para_equipo_3(cliente, crear):
    persona = crear("PERSONA", {"nombre_completo": "Persona Ficticia"})
    correo = crear()
    crear()
    cliente.post(
        f"{BASE}/evidencias/{persona}/relaciones",
        json={"id_evidencia_destino": correo, "tipo_relacion": "USA_CORREO"},
        headers=CAPTURISTA,
    )
    r = cliente.get(f"{BASE}/casos/1/resumen", headers=ADMIN)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total_evidencias"] == 3
    assert data["total_relaciones"] == 1
    assert data["por_tipo_entidad"][0] == {
        "clave": "CORREO",
        "tipo": "Correo electrónico",
        "cantidad": 2,
    }
    assert data["capturistas"] == [2]


def test_estadisticas_con_formato_del_equipo_8(cliente, crear):
    imagen = crear("IMAGEN", {"titulo": "Captura"})
    cliente.post(
        f"{BASE}/evidencias/{imagen}/archivos",
        files={"archivo": ("c.png", io.BytesIO(png_demo()), "image/png")},
        headers=CAPTURISTA,
    )
    crear()
    r = cliente.get(f"{BASE}/estadisticas", headers=ADMIN)
    body = r.json()
    assert body["ok"] is True
    assert body["data"]["total_evidencias"] == 2
    assert {"tipo", "cantidad"} == set(body["data"]["por_tipo_entidad"][0])
    formato = body["data"]["por_formato_archivo"]
    assert formato == [
        {"formato": "image/png", "cantidad": 1, "tamano_total_bytes": len(png_demo())}
    ]
    capturista = body["data"]["por_capturista"][0]
    assert capturista == {
        "id_capturista": 2,
        "nombre": "Capturista #2",
        "capturas": 2,
        "archivos_sha256": 1,
    }


def test_estadisticas_restringidas_por_rol(cliente):
    assert cliente.get(f"{BASE}/estadisticas", headers=CAPTURISTA).status_code == 403


def test_servicio_lee_evidencia_de_cualquier_caso(cliente, crear):
    crear()
    r = cliente.get(f"{BASE}/casos/1/evidencias", headers=ADMIN)
    assert r.status_code == 200 and r.json()["data"]["total"] == 1


def test_health(cliente):
    assert cliente.get("/health").json()["status"] == "ok"


def test_respuestas_siguen_la_guia_de_estilos(cliente):
    body = cliente.get(f"{BASE}/tipos-entidad", headers=CAPTURISTA).json()
    assert set(body) == {"ok", "data", "mensaje"}
    error = cliente.post(
        f"{BASE}/casos/1/evidencias", json={"fuente": 1}, headers=CAPTURISTA
    ).json()
    assert error["ok"] is False and isinstance(error["data"], list)
