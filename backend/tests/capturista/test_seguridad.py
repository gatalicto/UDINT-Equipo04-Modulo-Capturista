"""RNF de seguridad: sesión válida y rol validado en el backend."""

import time

from app.capturista.seguridad import crear_jwt
from capturista.conftest import (
    ADMIN,
    API_KEY_DEV,
    CAPTURISTA,
    CONSULTOR,
    INVESTIGADOR,
    OTRO_CAPTURISTA,
    datos_evidencia,
)

SECRETO = "secreto-de-pruebas-de-al-menos-32-bytes"
EVIDENCIAS = "/api/v1/capturista/casos/{}/evidencias"

URL_CASOS = "/api/v1/capturista/casos-asignados"


def test_sin_sesion_responde_401(cliente, jwt_obligatorio):
    r = cliente.get(URL_CASOS)
    assert r.status_code == 401
    assert r.json() == {"detail": "Token Bearer requerido"}


def test_cabeceras_de_desarrollo_no_valen_con_jwt_activo(cliente, jwt_obligatorio):
    assert cliente.get(URL_CASOS, headers=CAPTURISTA).status_code == 401


def test_rol_desconocido_responde_403(cliente):
    r = cliente.get(URL_CASOS, headers={"X-Dev-User-Id": "2", "X-Dev-Rol": "HACKER"})
    assert r.status_code == 403


def test_jwt_valido_es_aceptado(cliente, jwt_obligatorio):
    token = crear_jwt(
        {"id_usuario": 2, "rol": "CAPTURISTA", "exp": time.time() + 60},
        SECRETO,
    )
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()["data"]) == 4


def test_jwt_con_firma_incorrecta_es_rechazado(cliente):
    token = crear_jwt({"id_usuario": 2, "rol": "CAPTURISTA"}, "otro-secreto")
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_jwt_expirado_es_rechazado(cliente):
    token = crear_jwt(
        {"id_usuario": 2, "rol": "CAPTURISTA", "exp": time.time() - 10},
        SECRETO,
    )
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Token expirado"


def test_capturista_no_asignado_no_puede_ver_ni_capturar(cliente):
    assert (
        cliente.get(
            "/api/v1/capturista/casos/1/evidencias", headers=OTRO_CAPTURISTA
        ).status_code
        == 403
    )
    r = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(),
        headers=OTRO_CAPTURISTA,
    )
    assert r.status_code == 403


def test_investigador_asignado_lee_pero_no_captura(cliente, crear):
    crear()
    assert (
        cliente.get(
            "/api/v1/capturista/casos/1/evidencias", headers=INVESTIGADOR
        ).status_code
        == 200
    )
    r = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(),
        headers=INVESTIGADOR,
    )
    assert r.status_code == 403


def test_caso_cerrado_no_admite_captura(cliente):
    r = cliente.post(
        "/api/v1/capturista/casos/4/evidencias",
        json=datos_evidencia(),
        headers=CAPTURISTA,
    )
    assert r.status_code == 409


def test_caso_inexistente_responde_404(cliente):
    r = cliente.get("/api/v1/capturista/casos/999/evidencias", headers=CAPTURISTA)
    assert r.status_code == 404


# ---- Reglas acordadas: administrador, estatus, consultor y API Keys ----


def test_administrador_lee_y_captura_sin_asignacion(cliente):
    assert cliente.get(EVIDENCIAS.format(3), headers=ADMIN).status_code == 200
    r = cliente.post(EVIDENCIAS.format(3), json=datos_evidencia(), headers=ADMIN)
    assert r.status_code == 201


def test_en_pausa_y_cerrado_son_solo_lectura_incluso_para_admin(cliente):
    for id_caso in (4, 5):
        for sesion in (CAPTURISTA, ADMIN):
            assert (
                cliente.get(EVIDENCIAS.format(id_caso), headers=sesion).status_code
                == 200
            )
            r = cliente.post(
                EVIDENCIAS.format(id_caso), json=datos_evidencia(), headers=sesion
            )
            assert r.status_code == 409


def test_consultor_no_tiene_acceso_global(cliente):
    assert cliente.get(EVIDENCIAS.format(1), headers=CONSULTOR).status_code == 403
    assert (
        cliente.get("/api/v1/capturista/casos/1/resumen", headers=CONSULTOR).status_code
        == 403
    )


def test_investigador_es_rol_dentro_del_caso(cliente):
    """El usuario 4 entra con rol general CAPTURISTA, pero en el caso 1 es INVESTIGADOR."""
    sesion = {"X-Dev-User-Id": "4", "X-Dev-Rol": "CAPTURISTA"}
    assert cliente.get(EVIDENCIAS.format(1), headers=sesion).status_code == 200
    r = cliente.post(EVIDENCIAS.format(1), json=datos_evidencia(), headers=sesion)
    assert r.status_code == 403


def test_api_key_no_amplia_permisos_del_usuario(cliente):
    delegada = {**API_KEY_DEV, **INVESTIGADOR}
    assert cliente.get(EVIDENCIAS.format(1), headers=delegada).status_code == 200
    assert cliente.get(EVIDENCIAS.format(3), headers=delegada).status_code == 403


def test_api_key_es_solo_lectura(cliente):
    delegada = {**API_KEY_DEV, **CAPTURISTA}
    r = cliente.post(EVIDENCIAS.format(1), json=datos_evidencia(), headers=delegada)
    assert r.status_code == 403
    detalle = cliente.get(EVIDENCIAS.format(1), headers=delegada)
    assert detalle.status_code == 200


def test_api_key_solo_lista_y_detalle_de_evidencias(cliente, crear):
    """Eq. 9 delegado: nada de casos, resumen, grafo, custodia, archivos ni catálogo."""
    delegada = {**API_KEY_DEV, **CAPTURISTA}
    id_ev = crear()
    permitidas = [EVIDENCIAS.format(1), f"/api/v1/capturista/evidencias/{id_ev}"]
    for url in permitidas:
        assert cliente.get(url, headers=delegada).status_code == 200, url
    bloqueadas = [
        URL_CASOS,
        "/api/v1/capturista/casos/1/resumen",
        "/api/v1/capturista/casos/1/grafo",
        "/api/v1/capturista/tipos-entidad",
        f"/api/v1/capturista/evidencias/{id_ev}/custodia",
    ]
    for url in bloqueadas:
        assert cliente.get(url, headers=delegada).status_code == 403, url


def test_consultor_sin_acceso_aunque_tenga_asignacion(cliente, sesion_bd):
    from app.capturista.models import AsignacionCaso

    with sesion_bd() as db:
        db.add(
            AsignacionCaso(
                id_caso=1,
                id_usuario=9,
                rol_en_caso="CAPTURISTA",
                id_usuario_asigno=1,
                activo=True,
            )
        )
        db.commit()
    assert cliente.get(EVIDENCIAS.format(1), headers=CONSULTOR).status_code == 403


def test_roles_generales_validos(cliente):
    for rol in ("INVESTIGADOR", "SERVICIO"):
        r = cliente.get(URL_CASOS, headers={"X-Dev-User-Id": "4", "X-Dev-Rol": rol})
        assert r.status_code == 403


def test_api_key_invalida_es_rechazada(cliente, monkeypatch):
    from app import auth_jwt

    class _Vacia:
        def mappings(self):
            return self

        def first(self):
            return None

    monkeypatch.setattr(
        "sqlalchemy.orm.Session.execute", lambda *a, **k: _Vacia(), raising=True
    )
    r = cliente.get(
        EVIDENCIAS.format(1), headers={"X-API-Key": "clave-falsa", **INVESTIGADOR}
    )
    assert r.status_code == 403


def test_casos_asignados_indica_si_puede_capturar(cliente):
    casos = {
        c["id_caso"]: c
        for c in cliente.get(URL_CASOS, headers=CAPTURISTA).json()["data"]
    }
    assert casos[1]["puede_capturar"] and casos[2]["puede_capturar"]
    assert not casos[4]["puede_capturar"] and not casos[5]["puede_capturar"]
    casos = {
        c["id_caso"]: c
        for c in cliente.get(URL_CASOS, headers=INVESTIGADOR).json()["data"]
    }
    assert (
        casos[1]["roles_en_caso"] == ["INVESTIGADOR"] and not casos[1]["puede_capturar"]
    )


def test_administrador_ve_todos_los_casos(cliente):
    casos = cliente.get(URL_CASOS, headers=ADMIN).json()["data"]
    assert {c["id_caso"] for c in casos} == {1, 2, 3, 4, 5}


def test_estadisticas_solo_administrador(cliente):
    assert (
        cliente.get("/api/v1/capturista/estadisticas", headers=ADMIN).status_code == 200
    )
    for sesion in (CAPTURISTA, CONSULTOR):
        assert (
            cliente.get("/api/v1/capturista/estadisticas", headers=sesion).status_code
            == 403
        )
