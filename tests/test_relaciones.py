"""RF-04.06: relaciones entre entidades y etiquetas."""

from tests.conftest import CAPTURISTA, OTRO_CAPTURISTA
from app.models import BitacoraAuditoria, EvidenciaEtiqueta, MovimientoCustodia, RelacionEvidencia
from app.routers import relaciones

BASE = "/api/v1/capturista"


def relacionar(cliente, origen, destino, tipo="USA_CORREO"):
    return cliente.post(
        f"{BASE}/evidencias/{origen}/relaciones",
        json={"id_evidencia_destino": destino, "tipo_relacion": tipo},
        headers=CAPTURISTA,
    )


def test_relaciona_persona_correo_dominio(cliente, crear):
    persona = crear("PERSONA", {"nombre_completo": "Persona Ficticia"})
    correo = crear()
    dominio = crear("DOMINIO", {"dominio": "boletos-ficticios.example"})
    assert relacionar(cliente, persona, correo).status_code == 201
    assert relacionar(cliente, correo, dominio, "pertenece a").status_code == 201

    detalle = cliente.get(f"{BASE}/evidencias/{correo}", headers=CAPTURISTA).json()[
        "data"
    ]
    tipos = {r["tipo_relacion"]: r["direccion"] for r in detalle["relaciones"]}
    assert tipos == {"USA_CORREO": "ENTRANTE", "PERTENECE_A": "SALIENTE"}

    grafo = cliente.get(f"{BASE}/casos/1/grafo", headers=CAPTURISTA).json()["data"]
    assert len(grafo["nodos"]) == 3 and len(grafo["aristas"]) == 2


def test_no_duplica_ni_autorrelaciona(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.1"})
    assert relacionar(cliente, a, b).status_code == 201
    assert relacionar(cliente, a, b).status_code == 409
    assert relacionar(cliente, b, a).status_code == 409  # mismo vínculo al revés
    assert relacionar(cliente, a, a).status_code == 422
    assert relacionar(cliente, a, b, "no valido!").status_code == 422


def test_solo_relaciona_evidencias_del_mismo_caso(cliente, crear):
    a = crear()
    b = crear(caso=2)
    assert relacionar(cliente, a, b).status_code == 422


def test_baja_de_relacion_queda_en_custodia(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.1"})
    id_rel = relacionar(cliente, a, b).json()["data"]["id_relacion"]
    r = cliente.patch(
        f"{BASE}/relaciones/{id_rel}/baja",
        json={"motivo": "Vínculo erróneo"},
        headers=CAPTURISTA,
    )
    assert r.status_code == 200
    acciones = [
        m["accion"]
        for m in cliente.get(
            f"{BASE}/evidencias/{a}/custodia", headers=CAPTURISTA
        ).json()["data"]
    ]
    assert sorted(acciones) == sorted(["ALTA", "RELACION", "BAJA_RELACION"])
    assert (
        cliente.get(f"{BASE}/casos/1/grafo", headers=CAPTURISTA).json()["data"][
            "aristas"
        ]
        == []
    )


def test_etiquetas_asignar_filtrar_y_quitar(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.1"})
    r = cliente.post(
        f"{BASE}/evidencias/{a}/etiquetas",
        json={"nombre": "Sospechoso", "color": "rose"},
        headers=CAPTURISTA,
    )
    assert r.status_code == 201 and r.json()["data"]["nombre"] == "sospechoso"
    assert (
        cliente.post(
            f"{BASE}/evidencias/{a}/etiquetas",
            json={"nombre": "sospechoso"},
            headers=CAPTURISTA,
        ).status_code
        == 409
    )
    assert (
        cliente.post(
            f"{BASE}/evidencias/{b}/etiquetas",
            json={"nombre": "<b>x</b>"},
            headers=CAPTURISTA,
        ).status_code
        == 422
    )

    filtrado = cliente.get(
        f"{BASE}/casos/1/evidencias",
        params={"etiqueta": "sospechoso"},
        headers=CAPTURISTA,
    ).json()["data"]
    assert [e["id_evidencia"] for e in filtrado["items"]] == [a]
    assert (
        cliente.get(f"{BASE}/etiquetas", headers=CAPTURISTA).json()["data"][0]["nombre"]
        == "sospechoso"
    )

    id_etq = r.json()["data"]["id_etiqueta"]
    assert (
        cliente.delete(
            f"{BASE}/evidencias/{a}/etiquetas/{id_etq}", headers=CAPTURISTA
        ).status_code
        == 200
    )
    acciones = [
        m["accion"]
        for m in cliente.get(
            f"{BASE}/evidencias/{a}/custodia", headers=CAPTURISTA
        ).json()["data"]
    ]
    assert sorted(acciones) == sorted(["ALTA", "ETIQUETA", "QUITAR_ETIQUETA"])


# Escenarios adicionales v0.2. Los fixtures de identidad de conftest deben
# homologarse con Juan antes de ejecutar en el backend central.

def test_ambos_extremos_y_realta_relacion(cliente, crear, sesion_bd):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.2"})
    r = relacionar(cliente, a, b)
    assert r.status_code == 201
    id_rel = r.json()["data"]["id_relacion"]
    assert relacionar(cliente, a, b, "ASOCIADO_CON").status_code == 201
    assert cliente.patch(
        f"{BASE}/relaciones/{id_rel}/baja",
        json={"motivo": "Corrección ficticia"}, headers=CAPTURISTA,
    ).status_code == 200
    assert relacionar(cliente, b, a).status_code == 201
    with sesion_bd() as db:
        for eid in (a, b):
            movimientos = db.query(MovimientoCustodia).filter_by(
                id_evidencia=eid, accion="BAJA_RELACION"
            ).all()
            assert len(movimientos) == 1
            assert movimientos[0].datos_anteriores["activo"] is True
            assert movimientos[0].datos_nuevos["activo"] is False
            assert movimientos[0].id_usuario == 2


def test_motivo_vacio_despues_de_sanitizar(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.3"})
    id_rel = relacionar(cliente, a, b).json()["data"]["id_relacion"]
    r = cliente.patch(
        f"{BASE}/relaciones/{id_rel}/baja",
        json={"motivo": "     "}, headers=CAPTURISTA,
    )
    assert r.status_code == 422
    grafo = cliente.get(f"{BASE}/casos/1/grafo", headers=CAPTURISTA).json()["data"]
    assert len(grafo["aristas"]) == 1


def test_evidencia_inactiva_no_admite_etiquetas_y_no_aparece_en_grafo(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.4"})
    assert relacionar(cliente, a, b).status_code == 201
    etiqueta = cliente.post(
        f"{BASE}/evidencias/{b}/etiquetas",
        json={"nombre": "prueba"}, headers=CAPTURISTA,
    ).json()["data"]["id_etiqueta"]
    assert cliente.patch(
        f"{BASE}/evidencias/{b}/baja",
        json={"motivo": "Dato de prueba dado de baja"}, headers=CAPTURISTA,
    ).status_code == 200
    assert cliente.post(
        f"{BASE}/evidencias/{b}/etiquetas", json={"nombre": "nueva"},
        headers=CAPTURISTA,
    ).status_code == 409
    assert cliente.delete(
        f"{BASE}/evidencias/{b}/etiquetas/{etiqueta}", headers=CAPTURISTA,
    ).status_code == 409
    assert relacionar(cliente, b, a).status_code == 409
    grafo = cliente.get(f"{BASE}/casos/1/grafo", headers=CAPTURISTA).json()["data"]
    assert {n["id"] for n in grafo["nodos"]} == {a}
    assert grafo["aristas"] == []


def test_caso_ajeno_no_permite_grafo_ni_mutacion(cliente, crear):
    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.5"})
    assert cliente.get(f"{BASE}/casos/1/grafo", headers=OTRO_CAPTURISTA).status_code == 403
    assert cliente.post(
        f"{BASE}/evidencias/{a}/relaciones",
        json={"id_evidencia_destino": b, "tipo_relacion": "ASOCIADO_CON"},
        headers=OTRO_CAPTURISTA,
    ).status_code == 403
    assert cliente.post(
        f"{BASE}/evidencias/{a}/etiquetas", json={"nombre": "prueba"},
        headers=OTRO_CAPTURISTA,
    ).status_code == 403


def test_grafo_auditado_sin_datos_sensibles(cliente, crear, sesion_bd):
    crear()
    assert cliente.get(f"{BASE}/casos/1/grafo", headers=CAPTURISTA).status_code == 200
    with sesion_bd() as db:
        eventos = db.query(BitacoraAuditoria).filter_by(
            accion="CONSULTAR_GRAFO", id_caso=1, id_usuario=2,
        ).all()
        assert len(eventos) == 1
        assert eventos[0].modulo == "CAPTURISTA"
        assert eventos[0].detalle == {"total_nodos": 1, "total_aristas": 0}


def test_rollback_si_falla_custodia_relacion(cliente, crear, sesion_bd, monkeypatch):
    import pytest

    a, b = crear(), crear("IP", {"direccion_ip": "192.0.2.6"})
    original = relaciones.registrar_movimiento

    def falla_segundo(db, evidencia, *args, **kwargs):
        if evidencia.id_evidencia == b:
            raise RuntimeError("fallo simulado")
        return original(db, evidencia, *args, **kwargs)

    monkeypatch.setattr(relaciones, "registrar_movimiento", falla_segundo)
    # TestClient por defecto propaga excepciones no manejadas del servidor.
    with pytest.raises(RuntimeError, match="fallo simulado"):
        relacionar(cliente, a, b)
    with sesion_bd() as db:
        assert db.query(RelacionEvidencia).count() == 0
        assert db.query(MovimientoCustodia).filter_by(accion="RELACION").count() == 0
        assert db.query(BitacoraAuditoria).filter_by(accion="RELACIONAR_EVIDENCIA").count() == 0


def test_rollback_si_falla_custodia_etiqueta(cliente, crear, sesion_bd, monkeypatch):
    import pytest

    a = crear()

    def falla(*args, **kwargs):
        raise RuntimeError("fallo simulado")

    monkeypatch.setattr(relaciones, "registrar_movimiento", falla)
    with pytest.raises(RuntimeError, match="fallo simulado"):
        cliente.post(
            f"{BASE}/evidencias/{a}/etiquetas",
            json={"nombre": "prueba"}, headers=CAPTURISTA,
        )
    with sesion_bd() as db:
        assert db.query(EvidenciaEtiqueta).count() == 0
        assert db.query(MovimientoCustodia).filter_by(accion="ETIQUETA").count() == 0
