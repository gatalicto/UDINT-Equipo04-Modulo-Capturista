"""Configuración de pruebas: SQLite en memoria y almacenamiento temporal.

Las variables se definen antes de importar la aplicación porque la
configuración se lee al iniciar.
"""

import hashlib
import os
from datetime import datetime, timezone
import tempfile

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ["JWT_SECRETO"] = "secreto-de-pruebas-de-al-menos-32-bytes"
os.environ["ALMACEN_DIR"] = tempfile.mkdtemp(prefix="almacen_eq04_")
os.environ["PLANTILLAS_URL"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, event, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.capturista.catalogo import tipos_de_migracion  # noqa: E402
from app.capturista.config import config  # noqa: E402
from app.capturista.database import Base, get_db  # noqa: E402
from app import auth_jwt  # noqa: E402
from app.main import app  # noqa: E402
from app.capturista.models import (
    AsignacionCaso,
    Caso,
    TipoEntidad,
    Usuario,
)  # noqa: E402

# La configuración se lee al importar la app; si otro archivo de pruebas la
# importó antes, se fija aquí para que estas pruebas no dependan del orden.
config.almacen_dir = __import__("pathlib").Path(os.environ["ALMACEN_DIR"])
config.plantillas_url = ""

# Sesión de desarrollo de app/auth_jwt.py (JWT_AUTH_ENABLED=false)
CAPTURISTA = {"X-Dev-User-Id": "2", "X-Dev-Rol": "CAPTURISTA"}
OTRO_CAPTURISTA = {"X-Dev-User-Id": "3", "X-Dev-Rol": "CAPTURISTA"}
# INVESTIGADOR es rol dentro del caso: el usuario 4 tiene rol general CAPTURISTA
INVESTIGADOR = {"X-Dev-User-Id": "4", "X-Dev-Rol": "CAPTURISTA"}
CONSULTOR = {"X-Dev-User-Id": "9", "X-Dev-Rol": "CONSULTOR"}
ADMIN = {"X-Dev-User-Id": "1", "X-Dev-Rol": "ADMINISTRADOR"}
API_KEY_DEV = {"X-API-Key": auth_jwt.DEV_SERVICE_API_KEY}


# Claves de servicio ficticias (tabla credenciales_servicio del Eq. 2)
CLAVE_EQ9 = "clave-ficticia-eq9-pruebas"
CLAVE_OTRO_ALCANCE = "clave-ficticia-reportes"
CLAVE_INACTIVA = "clave-ficticia-inactiva"


def _credenciales_servicio(engine):
    with engine.begin() as con:
        con.execute(text("""
                CREATE TABLE credenciales_servicio (
                    id_credencial INTEGER PRIMARY KEY,
                    nombre TEXT, alcance TEXT, activa BOOLEAN,
                    hash_clave TEXT, expira_en TIMESTAMP
                )
                """))
        for i, (clave, alcance, activa) in enumerate(
            [
                (CLAVE_EQ9, "evidencias:leer", True),
                (CLAVE_OTRO_ALCANCE, "reportes:leer", True),
                (CLAVE_INACTIVA, "evidencias:leer", False),
            ],
            start=1,
        ):
            con.execute(
                text(
                    "INSERT INTO credenciales_servicio VALUES "
                    "(:i, :n, :a, :act, :h, NULL)"
                ),
                {
                    "i": i,
                    "n": f"servicio-{i}",
                    "a": alcance,
                    "act": activa,
                    "h": hashlib.sha256(clave.encode()).hexdigest(),
                },
            )


@pytest.fixture()
def sesion_bd():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    # SQLite no tiene NOW(); auth_jwt.requerir_api_key lo usa en su consulta.
    event.listen(
        engine,
        "connect",
        lambda con, _: con.create_function(
            "NOW", 0, lambda: datetime.now(timezone.utc).isoformat(" ")
        ),
    )
    Base.metadata.create_all(bind=engine)
    _credenciales_servicio(engine)
    Sesion = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    with Sesion() as db:
        for tipo in tipos_de_migracion():
            db.add(TipoEntidad(**tipo, activo=True))
        for id_usuario in (1, 2, 3, 4, 9):
            db.add(Usuario(id_usuario=id_usuario))
        casos = [
            (
                "UDINT-2026-0001",
                "Fraude con boletos falsos",
                "EN INVESTIGACION",
                [2, 4],
            ),
            ("UDINT-2026-0002", "Suplantación de tienda", "ABIERTO", [2]),
            ("UDINT-2026-0003", "Caso de otro capturista", "ABIERTO", [3]),
            ("UDINT-2026-0004", "Caso cerrado", "CERRADO", [2]),
            ("UDINT-2026-0005", "Caso en pausa", "EN PAUSA", [2]),
        ]
        for numero, titulo, estatus, usuarios in casos:
            caso = Caso(
                numero_caso=numero,
                titulo=titulo,
                descripcion="Caso ficticio",
                categoria_delito="Fraude Informático",
                prioridad="ALTA",
                estatus=estatus,
                id_usuario_creador=1,
            )
            db.add(caso)
            db.flush()
            for id_usuario in usuarios:
                db.add(
                    AsignacionCaso(
                        id_caso=caso.id_caso,
                        id_usuario=id_usuario,
                        rol_en_caso="INVESTIGADOR" if id_usuario == 4 else "CAPTURISTA",
                        id_usuario_asigno=1,
                        activo=True,
                    )
                )
        db.commit()
    yield Sesion
    engine.dispose()


@pytest.fixture()
def cliente(sesion_bd, monkeypatch):
    monkeypatch.setattr(auth_jwt, "JWT_SECRET", os.environ["JWT_SECRETO"])
    monkeypatch.setattr(auth_jwt, "JWT_AUTH_ENABLED", False)

    def _get_db():
        db = sesion_bd()
        try:
            yield db
        finally:
            db.close()

    anterior = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = _get_db
    with TestClient(app) as c:
        yield c
    # Restaurar el override de los demás equipos en lugar de borrarlo todo
    if anterior is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = anterior


def datos_evidencia(clave="CORREO", atributos=None, **extra):
    datos = {
        "clave_tipo": clave,
        "atributos": atributos or {"correo": "ventas@boletos-ficticios.example"},
        "fuente": "Biografía del perfil de la red social",
        "herramienta": "Holehe",
        "fecha_obtencion": "2026-11-20T10:30:00Z",
    }
    datos.update(extra)
    return datos


@pytest.fixture()
def crear(cliente):
    """Crea una evidencia en el caso 1 como capturista y devuelve su id."""

    def _crear(clave="CORREO", atributos=None, caso=1, **extra):
        r = cliente.post(
            f"/api/v1/capturista/casos/{caso}/evidencias",
            json=datos_evidencia(clave, atributos, **extra),
            headers=CAPTURISTA,
        )
        assert r.status_code == 201, r.text
        return r.json()["data"]["id_evidencia"]

    return _crear


@pytest.fixture()
def jwt_obligatorio(monkeypatch):
    """Como en el ambiente integrado: JWT_AUTH_ENABLED=true."""
    monkeypatch.setattr(auth_jwt, "JWT_AUTH_ENABLED", True)
