import hashlib
import io
from fastapi import status


def test_denegar_consultor_403(cliente, crear):
    headers = crear.headers_usuario(rol="CONSULTOR", user_id=99)
    resp = cliente.get("/api/v1/capturista/evidencias", headers=headers)
    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_sin_credenciales_401(cliente):
    resp = cliente.get("/api/v1/capturista/evidencias")
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


def test_flujo_completo_evidencia_archivo_y_custodia(cliente, crear, tmp_path, monkeypatch):
    from app.services import evidencias_validacion

    monkeypatch.setattr(evidencias_validacion, "EVIDENCIAS_DIR", tmp_path.resolve())
    headers = crear.headers_usuario(
        rol="CAPTURISTA", user_id=10, expedientes_asignados=[101]
    )

    payload = {
        "folio": "EV-2026-0001",
        "expediente_id": 101,
        "titulo": "Captura de pantalla de mensaje",
        "descripcion": "Evidencia digital inicial",
        "tipo_evidencia": "DOCUMENTO_DIGITAL",
        "atributos": {
            "_plantilla": {"codigo": "PLT-01", "version": "1.0"},
            "fuente": "Dispositivo asegurado",
        },
        "motivo_custodia": "Alta inicial en carpeta",
    }
    resp_create = cliente.post("/api/v1/capturista/evidencias", json=payload, headers=headers)
    assert resp_create.status_code == status.HTTP_201_CREATED
    ev = resp_create.json()
    ev_id = ev["id"]

    # Subida de PDF válido con magic bytes %PDF-
    contenido_pdf = b"%PDF-1.4\n%Prueba de evidencia\n"
    sha_esperado = hashlib.sha256(contenido_pdf).hexdigest()
    files = {"archivo": ("prueba.pdf", io.BytesIO(contenido_pdf), "application/pdf")}
    resp_up = cliente.post(
        f"/api/v1/capturista/evidencias/{ev_id}/archivos",
        files=files,
        data={"motivo": "Adjunto PDF pericial"},
        headers=headers,
    )
    assert resp_up.status_code == status.HTTP_201_CREATED
    arch = resp_up.json()
    assert arch["sha256"] == sha_esperado

    # Verificación de integridad
    resp_ver = cliente.get(
        f"/api/v1/capturista/evidencias/{ev_id}/archivos/{arch['id']}/verificar",
        headers=headers,
    )
    assert resp_ver.status_code == status.HTTP_200_OK
    assert resp_ver.json()["integro"] is True

    # Actualización preservando _plantilla
    resp_upd = cliente.put(
        f"/api/v1/capturista/evidencias/{ev_id}",
        json={
            "atributos": {"observacion": "Validado por perito"},
            "motivo_custodia": "Complemento de metadatos",
        },
        headers=headers,
    )
    assert resp_upd.status_code == status.HTTP_200_OK
    assert resp_upd.json()["atributos"]["_plantilla"]["codigo"] == "PLT-01"
    assert resp_upd.json()["version"] == 2

    # Baja lógica (sin borrado físico)
    resp_del = cliente.request(
        "DELETE",
        f"/api/v1/capturista/evidencias/{ev_id}",
        json={"motivo": "Duplicado administrativo"},
        headers=headers,
    )
    assert resp_del.status_code == status.HTTP_200_OK
    assert resp_del.json()["activo"] is False

    # Cadena de custodia debe tener 4 eventos append-only
    resp_cus = cliente.get(
        f"/api/v1/capturista/evidencias/{ev_id}/custodia", headers=headers
    )
    assert resp_cus.status_code == status.HTTP_200_OK
    acciones = [item["accion"] for item in resp_cus.json()]
    assert acciones == ["CREACION", "CARGA_ARCHIVO", "VERIFICACION_HASH", "BAJA_LOGICA"]
