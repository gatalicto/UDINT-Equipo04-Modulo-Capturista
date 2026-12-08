"""RF-04.04: archivos con hash SHA-256, validación y acceso sin URL pública."""

import hashlib
import io

from app.services.evidencias_config import config
from app.models_evidencias import ArchivoEvidencia
from app.services.evidencias_semilla import png_demo
from app.services import evidencias_almacenamiento as almacenamiento
from capturista.conftest import CAPTURISTA, OTRO_CAPTURISTA

BASE = "/api/v1/capturista"
PNG = png_demo()
PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"


def subir(cliente, id_ev, nombre, contenido, headers=CAPTURISTA):
    return cliente.post(
        f"{BASE}/evidencias/{id_ev}/archivos",
        files={"archivo": (nombre, io.BytesIO(contenido), "application/octet-stream")},
        headers=headers,
    )


def test_carga_calcula_sha256(cliente, crear):
    id_ev = crear("IMAGEN", {"titulo": "Captura"})
    r = subir(cliente, id_ev, "captura.png", PNG)
    assert r.status_code == 201, r.text
    data = r.json()["data"]
    assert data["hash_sha256"] == hashlib.sha256(PNG).hexdigest()
    assert data["tamano_bytes"] == len(PNG)
    assert data["tipo_mime"] == "image/png"
    detalle = cliente.get(f"{BASE}/evidencias/{id_ev}", headers=CAPTURISTA).json()[
        "data"
    ]
    assert detalle["pendiente_archivo"] is False and len(detalle["archivos"]) == 1


def test_descarga_requiere_sesion_y_entrega_mismo_contenido(
    cliente, crear, monkeypatch
):
    id_ev = crear("DOCUMENTO", {"titulo": "Acta"})
    id_archivo = subir(cliente, id_ev, "acta.pdf", PDF).json()["data"]["id_archivo"]
    url = f"{BASE}/archivos/{id_archivo}/descarga"
    from app import auth_jwt

    monkeypatch.setattr(auth_jwt, "JWT_AUTH_ENABLED", True)
    assert cliente.get(url).status_code == 401
    monkeypatch.setattr(auth_jwt, "JWT_AUTH_ENABLED", False)
    assert cliente.get(url, headers=OTRO_CAPTURISTA).status_code == 403
    r = cliente.get(url, headers=CAPTURISTA)
    assert r.status_code == 200
    assert r.content == PDF
    assert r.headers["x-hash-sha256"] == hashlib.sha256(PDF).hexdigest()


def test_detecta_archivo_alterado_y_bloquea_descarga(cliente, crear, sesion_bd):
    id_ev = crear("DOCUMENTO", {"titulo": "Acta"})
    id_archivo = subir(cliente, id_ev, "acta.pdf", PDF).json()["data"]["id_archivo"]
    with sesion_bd() as db:
        clave = db.get(ArchivoEvidencia, id_archivo).clave_almacenamiento
    ruta = almacenamiento.ruta_archivo(clave)
    ruta.write_bytes(PDF + b"alterado")

    verif = cliente.get(
        f"{BASE}/archivos/{id_archivo}/verificacion", headers=CAPTURISTA
    )
    assert verif.json()["data"]["integro"] is False
    r = cliente.get(f"{BASE}/archivos/{id_archivo}/descarga", headers=CAPTURISTA)
    assert r.status_code == 409
    acciones = [
        m["accion"]
        for m in cliente.get(
            f"{BASE}/evidencias/{id_ev}/custodia", headers=CAPTURISTA
        ).json()["data"]
    ]
    assert acciones.count("VERIFICACION_HASH") == 2


def test_verificacion_de_archivo_integro(cliente, crear):
    id_ev = crear("DOCUMENTO", {"titulo": "Acta"})
    id_archivo = subir(cliente, id_ev, "acta.pdf", PDF).json()["data"]["id_archivo"]
    data = cliente.get(
        f"{BASE}/archivos/{id_archivo}/verificacion", headers=CAPTURISTA
    ).json()["data"]
    assert data["integro"] is True and data["hash_actual"] == data["hash_registrado"]


def test_rechaza_extension_no_permitida(cliente, crear):
    id_ev = crear("DOCUMENTO", {"titulo": "Programa"})
    assert subir(cliente, id_ev, "virus.exe", b"MZ\x90\x00").status_code == 415


def test_rechaza_contenido_que_no_coincide_con_extension(cliente, crear):
    id_ev = crear("DOCUMENTO", {"titulo": "Falso PDF"})
    assert subir(cliente, id_ev, "falso.pdf", b"esto no es un pdf").status_code == 415


def test_imagen_solo_acepta_imagenes(cliente, crear):
    id_ev = crear("IMAGEN", {"titulo": "Captura"})
    assert subir(cliente, id_ev, "doc.pdf", PDF).status_code == 415


def test_respeta_tamano_maximo(cliente, crear, monkeypatch):
    monkeypatch.setattr(config, "max_archivo_mb", 1)
    id_ev = crear("DOCUMENTO", {"titulo": "Grande"})
    grande = b"%PDF" + b"0" * (1024 * 1024 + 10)
    assert subir(cliente, id_ev, "grande.pdf", grande).status_code == 413
    # No deja archivos a medias en el almacenamiento
    assert not list(config.almacen_dir.rglob("*.parcial"))


def test_archivo_vacio_es_rechazado(cliente, crear):
    id_ev = crear("DOCUMENTO", {"titulo": "Vacío"})
    assert subir(cliente, id_ev, "vacio.txt", b"").status_code == 422


def test_nombre_de_archivo_no_permite_recorrer_rutas(cliente, crear, sesion_bd):
    id_ev = crear("DOCUMENTO", {"titulo": "Ruta"})
    r = subir(cliente, id_ev, "../../etc/notas.txt", b"texto simple")
    assert r.status_code == 201
    assert r.json()["data"]["nombre_original"] == "notas.txt"
    with sesion_bd() as db:
        clave = db.query(ArchivoEvidencia).one().clave_almacenamiento
    assert ".." not in clave and clave.startswith("caso_1/")
