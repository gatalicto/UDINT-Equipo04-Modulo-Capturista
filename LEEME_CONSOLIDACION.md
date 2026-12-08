# Consolidación del Equipo 4: parte de Juan

Seguridad, infraestructura compartida, montaje, fixtures y concurrencia, ya en la estructura aprobada. Probado sobre el `main` central `ae02a5b`.

## 1. Qué subir a `consolidacion-equipo4` (carpeta `archivos/`)

| Archivo | Qué es |
|---|---|
| `backend/app/services/evidencias_seguridad.py` | UsuarioActual, obtener_usuario_actual, verificar_lectura, verificar_escritura (con bloqueo por concurrencia), requerir_roles |
| `backend/app/services/evidencias_config.py` | EVIDENCIAS_DIR, MAX_ARCHIVO_MB, PLANTILLAS_URL, zona horaria |
| `backend/app/services/evidencias_respuestas.py` | `ok()`; los errores son `{"detail"}` de FastAPI |
| `backend/app/services/evidencias_catalogo.py` | Lee los 12 tipos de entidad de nuestra migración SQL (lo usan los fixtures) |
| `backend/app/services/evidencias_semilla.py` | Datos ficticios: `python -m app.services.evidencias_semilla` |
| `backend/app/routers/casos_asignados.py` | GET /casos-asignados |
| `backend/app/routers/evidencias_integracion.py` | Resumen (Eq. 3) y estadísticas |
| `backend/app/main.py` | **Montaje**: 5 imports y un bloque `include_router`. Nada más del central cambia |
| `frontend/src/App.jsx` | **Montaje**: ruta `/evidencias` y enlace "Evidencias" en el menú. `/capturista` sigue siendo del Eq. 5 |
| `backend/requirements.txt`, `.env.example`, `.gitignore` | `jsonschema`, variables del módulo, ignorar evidencias |
| `backend/tests/capturista/conftest.py` | Fixtures `cliente`, `crear` y `sesion_bd` (SQLite o PostgreSQL aislado) |
| `backend/tests/capturista/test_seguridad.py`, `test_integracion.py`, `test_casos_asignados.py`, `test_concurrencia.py` | Mis pruebas |

**Importante con `main.py` y `App.jsx`:** si en `consolidacion-equipo4` ya son distintos a los del central, no los reemplacen. Copien solo las líneas marcadas como "Equipo 4".

## 2. Interfaz para Arturo, Moi y Héctor

```python
from app.database import Base, get_db                       # una sola Base y un solo get_db
from app.models import Caso, AsignacionCaso, BitacoraAuditoria  # del central, NO duplicar
from app.models_evidencias import Evidencia, TipoEntidad, ...   # nuestros 7 modelos (Arturo)
from app.services.evidencias_seguridad import (
    UsuarioActual, obtener_usuario_actual, verificar_lectura, verificar_escritura, requerir_roles,
)
from app.services.evidencias_respuestas import ok
from app.services.evidencias_config import config
```

- **`models_evidencias.py` (Arturo):** usa `from app.database import Base` y ya **no** define `Usuario`, `Caso`, `AsignacionCaso` ni `BitacoraAuditoria`. Los ids de usuario son `Integer` sin `ForeignKey` en el ORM (la FK real está en la migración SQL), igual que en el central.
- **`verificar_escritura`:** no hagan `db.commit()` entre esta función y la escritura. El bloqueo dura hasta el commit del router.
- **`migrar_imports.py`:** convierte los imports viejos (`app.capturista.*`) de sus versiones más recientes:

```bash
python migrar_imports.py backend/app/routers/relaciones.py backend/app/services/evidencias_custodia.py ...
```

Avisa si algo debe importarse del central o si queda un `Usuario`. Lo probé con las versiones anteriores de evidencias, archivos, relaciones, custodia y semilla.

**Héctor, para tu Tarea 24:**

```python
def test_algo(cliente, crear, sesion_bd):
    id_ev = crear("PERSONA", {"nombre_completo": "Persona Ficticia"})
    r = cliente.get(f"/api/v1/capturista/evidencias/{id_ev}", headers=CAPTURISTA)
    with sesion_bd() as db:
        ...
```

Las sesiones de prueba están en `capturista.conftest` (`CAPTURISTA`, `OTRO_CAPTURISTA`, `INVESTIGADOR`, `CONSULTOR`, `ADMIN`), junto con `datos_evidencia()`, las claves `CLAVE_EQ9` y demás. Hay 5 casos ficticios: 1 EN INVESTIGACION, 2 ABIERTO, 3 de otro capturista, 4 CERRADO y 5 EN PAUSA.

## 3. Concurrencia

`verificar_escritura` hace `SELECT ... FOR SHARE` sobre el caso y sobre la asignación que autoriza la escritura:

- Si E3 cambia el estatus o alguien revoca la asignación **mientras** escribimos, su UPDATE espera a que terminemos.
- Si ellos van **primero**, nuestra escritura espera y después ve el estatus nuevo (409 o 403). Nunca escribe sobre un caso ya cerrado.

`test_concurrencia.py` lo comprueba con dos conexiones reales (solo en PostgreSQL).

## 4. Pruebas

```bash
cd backend
python -m pytest tests/capturista                     # SQLite: 100 correctas, 3 omitidas (concurrencia)
EQ04_TEST_POSTGRES_URL=postgresql+psycopg://usuario:clave@localhost:5432/postgres \
  python -m pytest tests/capturista                   # PostgreSQL aislado: 103 correctas
python -m pytest                                      # backend completo: 157 correctas, 15 omitidas, 0 fallas
```

Con PostgreSQL se crea una base temporal `udint_eq04_test_<pid>` y se aplican **las migraciones reales en el orden del docker-compose** (sin la semilla). Cada prueba corre en una transacción que se revierte, y la base se borra al final. Con Docker basta `docker compose up db` y usar el usuario del compose.

Las salidas están en `evidencias_pruebas/`. La prueba se hizo en una rama local (`4f21c8c`) con todo el módulo ya movido a la estructura nueva.

## 5. Pendientes para cerrar (de todos)

- `openapi_eq04.json` quedó en `backend/tests/capturista/` porque lo usa `test_contrato_openapi.py`. Héctor: reemplácenlo por el v1.3.0 oficial.
- Cuando todo esté en la rama, se borran `backend/app/capturista/`, `backend/test/`, `tests/` y `frontend/src/components/`, después de confirmar que no falta nada.
