# Evidencia de pruebas: seguridad, casos asignados e integración (Juan)

- **Fecha:** 2026-12-06 22:21 (America/Mexico_City)
- **Base:** `main` del repo central, commit `cad15b9` ("seed inicial consolidado").
- **Commit probado:** `79de2da`, rama local de prueba con el módulo integrado sobre ese main.
- **Entorno:** Python 3.13.18, FastAPI 0.165.0, SQLAlchemy 2.1.10, pytest 9.1.1, PostgreSQL 16.15.

El commit en el repo de Héctor tiene otro hash, porque los archivos se suben a mano. Para relacionarlo, comparen los SHA-256 de abajo con los archivos subidos (`sha256sum archivo`).

## 1. Pruebas automatizadas (SQLite en memoria)

```bash
cd backend
python -m pytest tests/capturista -v          # salida_pytest.txt → 100 passed
python -m pytest -q                           # backend completo → 136 passed, 12 skipped, 10 warnings in 7.12s
```

## 2. PostgreSQL con JWT activo

```bash
# Base limpia con las 12 migraciones del docker-compose (01_ a 12_ seed_datos_prueba.sql)
createdb udint_ev
for f in <archivos en el orden del docker-compose>; do psql -d udint_ev -v ON_ERROR_STOP=1 -f $f; done
                                              # migraciones.txt → 12 OK

cd backend
DATABASE_URL=postgresql+psycopg://<usuario>@/udint_ev?host=/tmp \
JWT_AUTH_ENABLED=true JWT_SECRET=<secreto de 32+ bytes, no se publica> \
EVIDENCIAS_DIR=/tmp/evidencias \
python evidencia_postgres.py                  # salida_postgres.txt → 38 de 38
```

`evidencia_postgres.py` usa los usuarios, casos y asignaciones de `seed_datos_prueba.sql`. Registra una API Key ficticia (solo su SHA-256) en `credenciales_servicio`. No imprime tokens, claves ni el secreto.

## 3. SHA-256 de los archivos probados

```
c43f8e8c00fe2efe66cbd80f02830ed33fb2bc5668b67d3a895753876da5e198  backend/app/capturista/routers/casos_asignados.py
17ce051d6b5a9022e017cb3e84309c5301e968663a4382365e370931c37305b0  backend/app/capturista/routers/integracion.py
1bd82511b142d37baabf483cf7b216e2acfe6b524a240e7f49de2db622468078  backend/app/capturista/seguridad.py
adcc2f38cb5ec8eec5c450d848930b331aae305e18d750e53944cd752fd9ae71  backend/tests/capturista/conftest.py
26a469c2e1990dca67b4fe8b2a31ecf9400852afdbbf685614a6d6b5030315f0  backend/tests/capturista/test_casos_asignados.py
2b5a608dbebec1e4c63f835415a85f417bc81607b78a098cb80f9fd0ccea65bc  backend/tests/capturista/test_integracion.py
eed848d35833ae2d8c2d9887dff402a623d43720c756aec59871e587c51f46d2  backend/tests/capturista/test_seguridad.py
```

## Observación sobre la semilla consolidada (Eq. 1)

En `seed_datos_prueba.sql`, el usuario 3 (`capturista1`) tiene rol general **CONSULTOR**, pero está asignado como **CAPTURISTA** en el caso 3. Con la regla acordada (CONSULTOR sin acceso a nuestra API), ese usuario no puede capturar. Habría que confirmar con el Eq. 1 si su rol general debe ser CAPTURISTA.
