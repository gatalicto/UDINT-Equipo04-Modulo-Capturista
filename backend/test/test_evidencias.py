"""Pruebas del Equipo 4 contra PostgreSQL (triggers, JSONB, INET).

Requiere una base DESECHABLE con las migraciones ya aplicadas:
    TEST_DATABASE_URL=postgresql+psycopg://udint_user:udint_pass@db:5432/udint_test
"""

import hashlib
import os
import uuid
from unittest.mock import patch

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app import auth_jwt
from app.database import get_db
from app.main import app

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="Sin TEST_DATABASE_URL")
B = "/api/v1/capturista"
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def _token(id_usuario, rol):
    return {
        "Authorization": "Bearer "
        + jwt.encode(
            {"id_usuario": id_usuario, "rol": rol}, auth_jwt.JWT_SECRET, "HS256"
        )
    }


@pytest.fixture
def e(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_jwt, "JWT_AUTH_ENABLED", True)
    monkeypatch.setenv("EVIDENCIAS_DIR", str(tmp_path))
    engine = create_engine(URL)
    Sesion = sessionmaker(bind=engine, autoflush=False)
    with engine.begin() as con:
        ids = [
            con.execute(
                text(
                    "INSERT INTO usuarios (usuario, nombre, password_hash, id_rol)"
                    " VALUES (:u, 'Usuario de prueba', 'x', 2)"
                    " RETURNING id_usuario"
                ),
                {"u": f"t{uuid.uuid4().hex[:12]}"},
            ).scalar_one()
            for _ in range(4)
        ]
        cap, inv, ajeno, admin = ids

        def caso(estatus):
            return con.execute(
                text(
                    "INSERT INTO casos (titulo, descripcion, categoria_delito,"
                    " prioridad, estatus, id_usuario_creador) VALUES ('Caso',"
                    " 'Caso de pruebas', 'Fraude', 'ALTA', :e, :u)"
                    " RETURNING id_caso"
                ),
                {"e": estatus, "u": admin},
            ).scalar_one()

        abierto, pausa = caso("ABIERTO"), caso("EN PAUSA")
        for c in (abierto, pausa):
            for u, rol in ((cap, "CAPTURISTA"), (inv, "INVESTIGADOR")):
                con.execute(
                    text(
                        "INSERT INTO asignaciones_caso (id_caso, id_usuario,"
                        " rol_en_caso, id_usuario_asigno) VALUES (:c,:u,:r,:a)"
                    ),
                    {"c": c, "u": u, "r": rol, "a": admin},
                )
    Sesion_ = Sesion

    def sesion():
        with Sesion_() as db:
            yield db

    anterior = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = sesion

    class Ctx:
        api = TestClient(app)
        caso, caso_pausa = abierto, pausa
        h_cap = _token(cap, "CAPTURISTA")
        h_inv = _token(inv, "CAPTURISTA")
        h_ajeno = _token(ajeno, "CAPTURISTA")
        h_admin = _token(admin, "ADMINISTRADOR")
        h_consultor = _token(ajeno, "CONSULTOR")
        carpeta = tmp_path
        bd = engine
        id_cap = cap

        def crear_clave(self, clave):
            with engine.begin() as con:
                con.execute(
                    text(
                        "INSERT INTO credenciales_servicio (nombre, hash_clave,"
                        " alcance) VALUES ('prueba e9', :h, 'evidencias:leer')"
                        " ON CONFLICT DO NOTHING"
                    ),
                    {"h": hashlib.sha256(clave.encode()).hexdigest()},
                )

        def correo(self, headers=None, caso=None, **extra):
            cuerpo = {
                "clave_tipo": "CORREO",
                "atributos": {"correo": "contacto@ficticio.example"},
                "fuente": "Registro de prueba",
                "herramienta": "Revision manual",
                "fecha_obtencion": "2026-12-01T10:00:00Z",
                **extra,
            }
            return self.api.post(
                f"{B}/casos/{caso or self.caso}/evidencias",
                json=cuerpo,
                headers=headers or self.h_cap,
            )

    yield Ctx()
    if anterior:
        app.dependency_overrides[get_db] = anterior
    else:
        app.dependency_overrides.pop(get_db)
    engine.dispose()


def test_flujo_completo(e):
    tipos = e.api.get(f"{B}/tipos-entidad", headers=e.h_cap).json()["data"]
    assert len(tipos) == 12 and tipos[0]["origen_plantilla"] == "CATALOGO_LOCAL"

    r = e.correo()
    assert r.status_code == 201, r.text
    evid = r.json()["data"]
    assert evid["valor_principal"] == "contacto@ficticio.example"
    assert evid["id_capturista"] == e.id_cap and evid["version"] == 1
    ruta = f"{B}/evidencias/{evid['id_evidencia']}"

    det = e.api.get(ruta, headers=e.h_cap).json()["data"]
    assert det["referencia_plantilla"] == {"origen": "CATALOGO_LOCAL"}
    assert det["edicion_habilitada"] is True and det["error_plantilla_historica"] is None
    d = det["definicion_plantilla"]
    assert set(d) == {"origen", "id", "version", "clave_tipo", "campos"}
    assert d["origen"] == "CATALOGO_LOCAL" and d["clave_tipo"] == "CORREO"
    assert d["id"] is None and d["version"] is None

    lista = e.api.get(f"{B}/casos/{e.caso}/evidencias", headers=e.h_cap).json()
    assert lista["data"]["total"] == 1
    assert "atributos" not in lista["data"]["items"][0]

    r = e.api.post(
        f"{ruta}/archivos",
        files={"archivo": ("../../captura.png", PNG, "text/plain")},
        headers=e.h_cap,
    )
    assert r.status_code == 201, r.text
    arch = r.json()["data"]
    assert arch["nombre_original"] == "captura.png"
    assert arch["tipo_mime"] == "image/png"
    assert arch["hash_sha256"] == hashlib.sha256(PNG).hexdigest()
    base = f"{B}/archivos/{arch['id_archivo']}"

    r = e.api.get(f"{base}/descarga", headers=e.h_cap)
    assert r.status_code == 200 and r.content == PNG
    assert r.headers["X-Hash-SHA256"] == arch["hash_sha256"]
    ver = e.api.get(f"{base}/verificacion", headers=e.h_cap).json()["data"]
    assert ver["integro"] is True

    fisico = next(p for p in e.carpeta.rglob("*.png"))
    fisico.write_bytes(b"alterado")
    assert e.api.get(f"{base}/descarga", headers=e.h_cap).status_code == 409
    fisico.unlink()
    assert e.api.get(f"{base}/descarga", headers=e.h_cap).status_code == 410

    r = e.api.put(
        ruta,
        json={"motivo": "Dato corregido", "notas": "Revisada"},
        headers=e.h_cap,
    )
    assert r.status_code == 200 and r.json()["data"]["version"] == 2
    detalle = e.api.get(ruta, headers=e.h_cap).json()["data"]
    assert detalle["notas"] == "Revisada" and len(detalle["archivos"]) == 1

    r = e.api.patch(f"{ruta}/baja", json={"motivo": "Dup"}, headers=e.h_cap)
    assert r.status_code == 422
    r = e.api.patch(
        f"{ruta}/baja", json={"motivo": "Captura duplicada"}, headers=e.h_cap
    )
    assert r.json()["data"] == {"id_evidencia": evid["id_evidencia"], "activo": False}
    r = e.api.put(ruta, json={"motivo": "Otro cambio", "notas": "x"}, headers=e.h_cap)
    assert r.status_code == 409
    lista = e.api.get(f"{B}/casos/{e.caso}/evidencias", headers=e.h_cap).json()
    assert lista["data"]["total"] == 0

    custodia = e.api.get(f"{ruta}/custodia", headers=e.h_cap).json()["data"]
    assert [m["accion"] for m in custodia] == [
        "ALTA",
        "CARGA_ARCHIVO",
        "DESCARGA_ARCHIVO",
        "VERIFICACION_HASH",
        "VERIFICACION_HASH",
        "VERIFICACION_HASH",
        "MODIFICACION",
        "BAJA_LOGICA",
    ]
    assert custodia[-2]["datos_anteriores"]["notas"] is None


def test_permisos(e):
    ruta = f"{B}/casos/{e.caso}/evidencias"
    assert e.api.get(ruta).status_code == 401
    assert e.api.get(ruta, headers=e.h_ajeno).status_code == 403
    assert e.api.get(ruta, headers=e.h_consultor).status_code == 403
    assert e.api.get(ruta, headers=e.h_inv).status_code == 200
    assert e.api.get(ruta, headers=e.h_admin).status_code == 200
    assert e.correo(e.h_ajeno).status_code == 403
    assert e.correo(e.h_consultor).status_code == 403
    assert e.correo(e.h_admin).status_code == 201
    assert e.correo(caso=e.caso_pausa).status_code == 409
    assert e.correo(e.h_admin, caso=e.caso_pausa).status_code == 409
    assert e.correo(caso=999999).status_code == 404
    url = f"{B}/casos/{e.caso}/evidencias?incluir_contenido=true"
    assert e.api.get(url, headers=e.h_admin).status_code == 401
    mala = {**e.h_admin, "X-API-Key": "clave-invalida"}
    assert e.api.get(url, headers=mala).status_code == 403
    assert e.api.get(f"{B}/casos/{e.caso}/evidencias", headers=mala).status_code == 403
    assert (
        e.api.get(f"{B}/casos/{e.caso}/evidencias", headers=e.h_ajeno).status_code
        == 403
    )

    ev = e.correo().json()["data"]["id_evidencia"]
    e.crear_clave("clave-de-prueba-e9")
    buena = {**e.h_inv, "X-API-Key": "clave-de-prueba-e9"}
    r = e.api.get(url, headers=buena)
    assert r.status_code == 200, r.text
    assert r.json()["data"]["items"][0]["atributos"]["correo"]
    assert e.api.get(f"{B}/evidencias/{ev}", headers=buena).status_code == 200
    assert e.api.get(url, headers={**e.h_ajeno, "X-API-Key": "clave-de-prueba-e9"}).status_code == 403  # fmt: skip
    for metodo, url in (("get", f"/evidencias/{ev}/custodia"),):
        assert getattr(e.api, metodo)(B + url, headers=e.h_ajeno).status_code == 403
    assert e.api.patch(f"{B}/evidencias/{ev}/baja", json={"motivo": "Intento"},
                       headers=_token(0, "CAPTURISTA")).status_code == 403  # fmt: skip


def test_validaciones(e, monkeypatch):
    for extra, codigo in [
        ({"atributos": {}}, 422),
        ({"atributos": {"correo": "no-es-correo"}}, 422),
        ({"atributos": {"correo": "a@b.example", "x": 1}}, 422),
        ({"fecha_obtencion": "2099-01-01T00:00:00Z"}, 422),
        ({"fecha_obtencion": "2026-12-01T10:00:00"}, 422),
        ({"fuente": "ab"}, 422),
        ({"clave_clave": "x"}, 422),
        ({"clave_tipo": "NOEXISTE"}, 422),
        ({"id_tipo_entidad": 999, "clave_tipo": "CORREO"}, 404),
    ]:
        r = e.correo(**extra)
        assert r.status_code == codigo, (extra, r.text)

    ev = e.correo().json()["data"]["id_evidencia"]
    ruta = f"{B}/evidencias/{ev}"
    sin = e.api.put(ruta, json={"motivo": "Sin cambios"}, headers=e.h_cap)
    assert sin.status_code == 400
    ok_ = e.api.put(
        ruta, json={"motivo": "Cambia correo",
                    "atributos": {"correo": "nuevo@ficticio.example"}},
        headers=e.h_cap,
    )  # fmt: skip
    assert ok_.json()["data"]["valor_principal"] == "nuevo@ficticio.example"

    def sube(nombre, contenido):
        return e.api.post(
            f"{ruta}/archivos",
            files={"archivo": (nombre, contenido, "image/png")},
            headers=e.h_cap,
        )

    assert sube("v.png", b"").status_code == 422
    assert sube("falso.png", b"MZ no es una imagen").status_code == 415
    assert sube("x.exe", b"MZ").status_code == 415
    monkeypatch.setenv("EVIDENCIAS_MAX_MB", "0")
    assert sube("g.png", PNG).status_code == 413
    assert not [p for p in e.carpeta.rglob("*") if p.is_file()]


def test_filtros_y_pendiente_de_archivo(e):
    e.correo()
    r = e.api.post(
        f"{B}/casos/{e.caso}/evidencias",
        json={
            "clave_tipo": "DOMINIO",
            "atributos": {"dominio": "boletos-ficticios.example"},
            "fuente": "WHOIS de prueba",
            "herramienta": "whois",
            "fecha_obtencion": "2026-11-20T10:00:00Z",
        },
        headers=e.h_cap,
    )
    assert r.status_code == 201
    r = e.api.post(
        f"{B}/casos/{e.caso}/evidencias",
        json={
            "clave_tipo": "IMAGEN",
            "atributos": {"titulo": "Captura"},
            "fuente": "Sitio ficticio",
            "herramienta": "Navegador",
            "fecha_obtencion": "2026-11-25T10:00:00Z",
        },
        headers=e.h_cap,
    )
    assert r.json()["data"]["pendiente_archivo"] is True

    def total(consulta):
        r = e.api.get(f"{B}/casos/{e.caso}/evidencias?{consulta}", headers=e.h_cap)
        assert r.status_code == 200, r.text
        return r.json()["data"]["total"]

    assert total("") == 3
    assert total("tipo=dominio") == 1
    assert total("q=boletos") == 1
    assert total("q=%25") == 0
    assert total("desde=2026-11-24&hasta=2026-11-30") == 1
    assert total("con_archivo=false") == 3 and total("con_archivo=true") == 0
    assert total(f"id_capturista={e.id_cap}") == 3 and total("id_capturista=0") == 0
    r = e.api.get(f"{B}/casos/{e.caso}/evidencias?desde=2026-12-02&hasta=2026-12-01",
                  headers=e.h_cap)  # fmt: skip
    assert r.status_code == 422


def test_relaciones_de_companero_usan_mis_interfaces(e):
    """El router relaciones.py (Eq 4) debe montarse sobre estas interfaces."""
    from pathlib import Path

    if not Path("app/routers/relaciones.py").exists():
        pytest.skip("relaciones.py aún no está en el repo")
    from app.routers import relaciones

    app.include_router(relaciones.router)
    a = e.correo().json()["data"]["id_evidencia"]
    b = e.correo(atributos={"correo": "otro@ficticio.example"}).json()["data"][
        "id_evidencia"
    ]
    r = e.api.post(
        f"{B}/evidencias/{a}/relaciones",
        json={"id_evidencia_destino": b, "tipo_relacion": "asociado con"},
        headers=e.h_cap,
    )
    assert r.status_code == 201, r.text
    assert e.api.get(f"{B}/casos/{e.caso}/grafo", headers=e.h_cap).json()["data"][
        "aristas"
    ]
    det = e.api.get(f"{B}/evidencias/{a}", headers=e.h_cap).json()["data"]
    assert det["relaciones"][0]["direccion"] == "SALIENTE"


def test_atributos_historicos_y_referencias(e):
    r = e.correo(referencia_plantilla={"origen": "CATALOGO_LOCAL", "id": "correo", "version": 1})
    assert r.status_code == 422
    ev = e.correo().json()["data"]["id_evidencia"]
    ruta = f"{B}/evidencias/{ev}"
    with e.bd.begin() as con:
        con.execute(
            text(
                "UPDATE evidencias SET atributos = (atributos - '_plantilla')"
                " || '{\"legacy\": \"x\"}'::jsonb WHERE id_evidencia = :i"
            ),
            {"i": ev},
        )
    det = e.api.get(ruta, headers=e.h_cap).json()["data"]
    assert det["referencia_plantilla"] == {"origen": "SIN_REFERENCIA"}

    def put(atr):
        return e.api.put(ruta, json={"motivo": "Prueba atributos", "atributos": atr}, headers=e.h_cap)

    assert put({"correo": "nuevo@ficticio.example", "legacy": "y"}).status_code == 422
    assert put({"correo": "nuevo@ficticio.example", "inventado": 1}).status_code == 422
    assert put({"correo": "nuevo@ficticio.example"}).status_code == 200
    det = e.api.get(ruta, headers=e.h_admin).json()["data"]
    assert det["atributos"]["legacy"] == "x"
    assert det["referencia_plantilla"] == {"origen": "SIN_REFERENCIA"}
    assert put({"correo": "nuevo@ficticio.example", "legacy": "x"}).status_code == 400


def test_rechazo_metadatos_plantilla_y_campos_ocultos_en_api(e):
    # Cliente intenta inyectar _plantilla en POST -> 422
    r = e.correo(
        atributos={
            "correo": "contacto@ficticio.example",
            "_plantilla": {"origen": "EQUIPO_5", "id": "correo", "version": 1},
        }
    )
    assert r.status_code == 422

    ev = e.correo().json()["data"]["id_evidencia"]
    ruta = f"{B}/evidencias/{ev}"

    # Cliente intenta alterar _plantilla en PUT -> 422
    r = e.api.put(
        ruta,
        json={
            "motivo": "Intento spoof",
            "atributos": {
                "correo": "nuevo@ficticio.example",
                "_plantilla": {"origen": "CATALOGO_LOCAL"},
            },
        },
        headers=e.h_cap,
    )
    assert r.status_code == 422

    # Metadatos dañados en BD -> REFERENCIA_INVALIDA y edición bloqueada (409)
    with e.bd.begin() as con:
        con.execute(
            text(
                "UPDATE evidencias SET atributos = atributos ||"
                " '{\"_plantilla\": {\"origen\": \"DESCONOCIDO\"}}'::jsonb"
                " WHERE id_evidencia = :i"
            ),
            {"i": ev},
        )
    det = e.api.get(ruta, headers=e.h_cap).json()["data"]
    assert det["referencia_plantilla"] == {"origen": "REFERENCIA_INVALIDA"}
    assert det["edicion_habilitada"] is False
    assert det["definicion_plantilla"] is None
    put_bloq = e.api.put(
        ruta,
        json={"motivo": "Intento editar corrupto", "notas": "x"},
        headers=e.h_cap,
    )
    assert put_bloq.status_code == 409
    assert put_bloq.json()["detail"]["codigo"] == "PLANTILLA_HISTORICA_NO_DISPONIBLE"


def test_proyeccion_e5_en_endpoints_postgres(e):
    cuenta_e5 = {
        "id": "cuenta",
        "tipo_entidad": "cuenta",
        "version": 1,
        "activa": True,
        "campos": [
            {"nombre": "id_caso", "tipo_dato": "numero", "obligatorio": True, "solo_lectura": True, "oculto": True},
            {"nombre": "nombre_usuario", "tipo_dato": "texto", "obligatorio": True},
            {"nombre": "plataforma", "tipo_dato": "lista", "obligatorio": True, "opciones": ["Instagram", "X (Twitter)"]},
            {"nombre": "url_perfil", "tipo_dato": "url", "obligatorio": True},
        ],
    }
    with patch("app.services.plantillas.consultar_detalle_e5", return_value=cuenta_e5):
        r_alias = e.api.post(
            f"{B}/casos/{e.caso}/evidencias",
            json={
                "clave_tipo": "ALIAS",
                "referencia_plantilla": {"origen": "EQUIPO_5", "id": "cuenta", "version": 1},
                "atributos": {"nombre_usuario": "@usuario_demo", "plataforma": "Instagram"},
                "fuente": "Perfil público",
                "herramienta": "Sherlock",
                "fecha_obtencion": "2026-12-01T10:00:00Z",
            },
            headers=e.h_cap,
        )
    assert r_alias.status_code == 201, r_alias.text
    data_alias = r_alias.json()["data"]
    assert data_alias["valor_principal"] == "Instagram:@usuario_demo"
    assert data_alias["referencia_plantilla"] == {"origen": "EQUIPO_5", "id": "cuenta", "version": 1}
