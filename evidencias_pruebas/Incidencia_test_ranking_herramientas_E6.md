# Incidencia: `test_ranking_herramientas_catalogo_equipo6` falla en main

- **Commit probado:** `ae226a8` en `main` ("Merge pull request #24 … feature/eq11-integracion-eq2", 2026-12-07 12:52). Se reprodujo también en `7966bb8`.
- **Sin el módulo del Equipo 4:** se probó en un checkout limpio de `main`.
- **Entorno:** Python 3.13, pytest 9.1, SQLite en memoria (configuración por defecto de las pruebas).

## Cómo reproducir

```bash
cd backend
python -m pytest -q                                                     # 1 failed, 37 passed, 12 skipped
python -m pytest -q tests/test_herramientas.py tests/test_reportes.py   # 1 failed, 15 passed
python -m pytest -q tests/test_reportes.py                              # 12 passed
python -m pytest -q tests/test_reportes.py::test_ranking_herramientas_catalogo_equipo6   # 1 failed
```

## Traceback (suite completa)

```
__________________ test_ranking_herramientas_catalogo_equipo6 __________________
E   sqlite3.IntegrityError: UNIQUE constraint failed: herramientas_osint.nombre

The above exception was the direct cause of the following exception:
tests/test_reportes.py:222: in test_ranking_herramientas_catalogo_equipo6
<sqlalchemy generated _go() wrapper for sqlalchemy.orm.session.SessionTransaction.commit>:2: in commit
<sqlalchemy generated _go() wrapper for sqlalchemy.orm.session.SessionTransaction._prepare_impl>:2: in _prepare_impl
<sqlalchemy generated warned() wrapper for sqlalchemy.orm.session.Session._flush>:2: in _flush
E   sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: herramientas_osint.nombre
E   [SQL: INSERT INTO herramientas_osint (nombre, descripcion, categoria, url, tipo_dato_entrada, modelo_costo, notas_uso_etico_legal, activa) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id_herramienta, fecha_creacion, fecha_actualizacion]
E   [parameters: ('WhatsMyName', 'Buscador de perfiles por usuario', 'Personas', 'https://whatsmyname.app/', 'Nombre de usuario', 'Gratuita', 'Uso autorizado', 1)]
E   (Background on this error at: https://sqlalche.me/e/21/gkpj)

During handling of the above exception, another exception occurred:
tests/test_reportes.py:234: in test_ranking_herramientas_catalogo_equipo6
<sqlalchemy generated _go() wrapper for sqlalchemy.orm.session.SessionTransaction._connection_for_bind>:2: in _connection_for_bind
E   sqlalchemy.exc.PendingRollbackError: This Session's transaction has been rolled back due to a previous exception during flush. To begin a new transaction with this Session, first issue Session.rollback(). Original exception was: (sqlite3.IntegrityError) UNIQUE constraint failed: herramientas_osint.nombre
E   [SQL: INSERT INTO herramientas_osint (nombre, descripcion, categoria, url, tipo_dato_entrada, modelo_costo, notas_uso_etico_legal, activa) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id_herramienta, fecha_creacion, fecha_actualizacion]
E   [parameters: ('WhatsMyName', 'Buscador de perfiles por usuario', 'Personas', 'https://whatsmyname.app/', 'Nombre de usuario', 'Gratuita', 'Uso autorizado', 1)]
E   (Background on this error at: https://sqlalche.me/e/21/gkpj) (Background on this error at: https://sqlalche.me/e/21/7s2a)
```

## Traceback (prueba sola)

```
E   sqlite3.OperationalError: no such table: herramientas_osint
E   sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: herramientas_osint
E   sqlalchemy.exc.PendingRollbackError: This Session's transaction has been rolled back due to a previous exception during flush. To begin a new transaction with this Session, first issue Session.rollback(). Original exception was: (sqlite3.OperationalError) no such table: herramientas_osint
```

## Causa probable

1. **Con la suite completa:** cada archivo de pruebas registra `app.dependency_overrides[get_db]` al importarse, así que el último override registrado lo usan todos. `test_herramientas.py::test_catalogo_carga_csv_y_filtros` carga `catalogo_herramientas_osint_eq06.csv`, que incluye WhatsMyName, y esos datos quedan en la misma base que usa `test_reportes.py`. Después, `test_ranking_herramientas_catalogo_equipo6` vuelve a insertar `WhatsMyName` y choca con la restricción UNIQUE de `herramientas_osint.nombre`.
2. **Sola:** la prueba usa `TestingSessionLocal` antes de cualquier petición, y las tablas solo se crean dentro de `override_get_db` (`Base.metadata.create_all`). Por eso falla con `no such table: herramientas_osint`. Depende del orden de las pruebas.

No tiene relación con el módulo del Equipo 4: falla igual sin `backend/app/capturista`.

## Corrección sugerida (para E1, E6 o E8, no para nosotros)

- Crear las tablas al cargar el módulo o en un fixture (`Base.metadata.create_all(bind=engine)`) antes de usar `TestingSessionLocal` directamente.
- Antes de insertar, borrar o reutilizar las herramientas con esos nombres, o usar nombres únicos para la prueba (p. ej. `WhatsMyName-prueba-e8`).
- A mediano plazo, registrar `dependency_overrides` en un fixture que restaure el override anterior, para que las pruebas de un equipo no compartan base con las de otro.
