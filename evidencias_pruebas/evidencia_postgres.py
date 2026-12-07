"""Evidencia de ejecución del Módulo Capturista contra PostgreSQL.

Uso (desde backend/, con la base migrada en el orden del docker-compose):
    DATABASE_URL=postgresql+psycopg://USUARIO@/BASE?host=/tmp \
    JWT_AUTH_ENABLED=true JWT_SECRET=<secreto de 32+ bytes> \
    EVIDENCIAS_DIR=/tmp/evidencias python evidencia_postgres.py

Usa los datos de seed_datos_prueba.sql (12_) y registra una API Key ficticia
en credenciales_servicio. No imprime tokens, claves ni el secreto.
"""

import hashlib
import io
import os
import sys
from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.capturista.semilla import png_demo
from app.capturista.seguridad import crear_jwt
from app.database import SessionLocal
from app.main import app

SECRETO = os.environ["JWT_SECRET"]
B = "/api/v1/capturista"
CLAVE = "clave-ficticia-evidencia-eq04"
c = TestClient(app)
resultados = []


def jwt(id_usuario, rol, clave=None):
    h = {"Authorization": "Bearer " + crear_jwt({"id_usuario": id_usuario, "rol": rol}, SECRETO)}
    if clave is not None:
        h["X-API-Key"] = clave
    return h


def caso(desc, metodo, ruta, esperado, headers=None, **kw):
    r = getattr(c, metodo)(B + ruta if ruta.startswith("/") and not ruta.startswith("/api") else ruta, headers=headers or {}, **kw)
    estado = "OK " if r.status_code == esperado else "FALLA"
    resultados.append(estado == "OK ")
    print(f"[{estado}] {desc:<68} {metodo.upper():<6} {ruta:<42} esperado {esperado} obtenido {r.status_code}")
    return r


with SessionLocal() as db:
    db.execute(text("DELETE FROM credenciales_servicio WHERE nombre = 'eq09-evidencia-ficticia'"))
    db.execute(
        text(
            "INSERT INTO credenciales_servicio (nombre, hash_clave, alcance, activa) "
            "VALUES ('eq09-evidencia-ficticia', :h, 'evidencias:leer', TRUE)"
        ),
        {"h": hashlib.sha256(CLAVE.encode()).hexdigest()},
    )
    db.commit()
    print("Base:", db.execute(text("select current_database(), version()")).one()[1].split(",")[0])

ADMIN, CAPT, CONS = jwt(1, "ADMINISTRADOR"), jwt(2, "CAPTURISTA"), jwt(3, "CONSULTOR")
print("\n== Autenticación (auth_jwt.py del Eq. 1, JWT_AUTH_ENABLED=true) ==")
caso("Sin token", "get", "/casos-asignados", 401)
caso("Solo cabeceras de desarrollo X-Dev-*", "get", "/casos-asignados", 401, {"X-Dev-User-Id": "1", "X-Dev-Rol": "ADMINISTRADOR"})
caso("Rol general INVESTIGADOR (no existe como rol general)", "get", "/casos-asignados", 403, jwt(2, "INVESTIGADOR"))
caso("Rol general SERVICIO", "get", "/casos-asignados", 403, jwt(2, "SERVICIO"))
caso("CONSULTOR aunque tenga asignación (usuario 3, caso 3)", "get", "/casos/3/evidencias", 403, CONS)

print("\n== Lectura y escritura por asignación y estatus ==")
r = caso("Capturista: casos asignados", "get", "/casos-asignados", 200, CAPT)
print("     ", [(x["numero_caso"], x["roles_en_caso"], x["estatus"], x["puede_capturar"]) for x in r.json()["data"]])
r = caso("Administrador: ve todos los casos", "get", "/casos-asignados", 200, ADMIN)
print("      casos visibles:", len(r.json()["data"]))
caso("Filtro de estatus no válido", "get", "/casos-asignados?estatus=TERMINADO", 422, CAPT)
caso("Investigador contextual lee (usuario 2, caso 3)", "get", "/casos/3/evidencias", 200, CAPT)
datos = {"clave_tipo": "CORREO", "atributos": {"correo": "evidencia@ejemplo.invalid"},
         "fuente": "Evidencia de pruebas", "herramienta": "Holehe", "fecha_obtencion": "2026-12-01T10:00:00Z"}
caso("Investigador contextual no captura (caso 3)", "post", "/casos/3/evidencias", 403, CAPT, json=datos)
caso("Sin asignación no lee (usuario 2, caso 2)", "get", "/casos/2/evidencias", 403, CAPT)
r = caso("Capturista asignado captura (caso 1)", "post", "/casos/1/evidencias", 201, CAPT, json=datos)
id_ev = r.json()["data"]["id_evidencia"]
r = caso("Capturista sube archivo con SHA-256", "post", f"/evidencias/{id_ev}/archivos", 201, CAPT,
         files={"archivo": ("captura.png", io.BytesIO(png_demo()), "image/png")})
id_arch = r.json()["data"]["id_archivo"]
caso("Admin captura sin asignación (caso 2, ABIERTO)", "post", "/casos/2/evidencias", 201, ADMIN, json=datos)
caso("EN PAUSA: admin no escribe (caso 4)", "post", "/casos/4/evidencias", 409, ADMIN, json=datos)
caso("CERRADO: admin no escribe (caso 5)", "post", "/casos/5/evidencias", 409, ADMIN, json=datos)
caso("EN PAUSA: admin sí lee (caso 4)", "get", "/casos/4/evidencias", 200, ADMIN)

print("\n== Consultas delegadas del Eq. 9 (JWT + X-API-Key) ==")
D = jwt(2, "CAPTURISTA", CLAVE)
caso("Clave vacía", "get", "/casos/1/evidencias", 401, jwt(2, "CAPTURISTA", ""))
caso("Clave inexistente", "get", "/casos/1/evidencias", 403, jwt(2, "CAPTURISTA", "no-existe"))
caso("Clave válida: listado de caso asignado", "get", "/casos/1/evidencias", 200, D)
caso("Clave válida: detalle de evidencia", "get", f"/evidencias/{id_ev}", 200, D)
caso("Clave válida: caso no asignado", "get", "/casos/2/evidencias", 403, D)
caso("Clave válida + admin: caso no asignado", "get", "/casos/2/evidencias", 200, jwt(1, "ADMINISTRADOR", CLAVE))
for ruta in (f"/archivos/{id_arch}/descarga", f"/archivos/{id_arch}/verificacion", f"/evidencias/{id_ev}/custodia",
             "/estadisticas", "/casos/1/grafo", "/casos/1/resumen", "/casos-asignados", "/tipos-entidad", "/etiquetas"):
    caso("Clave válida: ruta no permitida", "get", ruta, 403, D)
caso("Clave válida: escritura", "post", "/casos/1/evidencias", 403, D, json=datos)

print("\n== Integración ==")
r = caso("Resumen del caso 1 (Eq. 3)", "get", "/casos/1/resumen", 200, CAPT)
d = r.json()["data"]
print("     ", {k: d[k] for k in ("numero_caso", "estatus", "admite_captura", "total_evidencias", "total_archivos", "total_relaciones")})
hoy = date.today().isoformat()
r = caso("Estadísticas de hoy (solo admin)", "get", f"/estadisticas?desde={hoy}&hasta={hoy}", 200, ADMIN)
print("      por_capturista:", r.json()["data"]["por_capturista"])
caso("Estadísticas: capturista", "get", "/estadisticas", 403, CAPT)
caso("Estadísticas: rango invertido", "get", "/estadisticas?desde=2026-12-07&hasta=2026-12-01", 422, ADMIN)
caso("Eq. 8 lee nuestras tablas (su endpoint)", "get", "/api/v1/reportes/estadisticas/evidencias", 200, ADMIN)

print(f"\nResultado: {sum(resultados)} de {len(resultados)} comprobaciones correctas")
sys.exit(0 if all(resultados) else 1)
