# Módulo Capturista (Equipo 4)

Router integrado al backend común: `app.include_router(capturista.router)` en `app/main.py`.
Prefijo `/api/v1/capturista`. Contrato: `openapi_eq04.json` (validado por `tests/capturista/test_contrato_openapi.py`; no lo sustituyan por el que exporta FastAPI).

## Base de datos
Migraciones en la raíz del repo, después de las comunes:
- `V202611250401__eq04_capturista_evidencias.sql`: tablas `evidencias`, `cap_*` y catálogo de 12 tipos de entidad.
- El Eq. 8 consulta directo `evidencias`, `cap_tipos_entidad` y `cap_archivos_evidencia` (acuerdo A08), sin vistas.

## Sesión
Usa el mismo `JWT_SECRET` del backend común (reclamos `id_usuario` y `rol`). Con `JWT_AUTH_ENABLED=false` también acepta los encabezados `X-Id-Usuario` y `X-Rol` (solo desarrollo). Solo el CAPTURISTA asignado al caso escribe; INVESTIGADOR lee sus casos; ADMINISTRADOR, CONSULTOR y SERVICIO leen todos.

## Archivos
Se guardan en `EVIDENCIAS_DIR` (en Docker `/data/evidencias`, montado desde `data/evidencias/`; fuera de Docker `./almacen_evidencias`), con hash SHA-256 verificado al descargar. Nunca servir esa carpeta como pública.

## Comandos (desde `backend/`)
```bash
python -m app.capturista.semilla     # casos y evidencia ficticios de demostración
pytest tests/capturista              # 77 pruebas del módulo
```
Frontend: `frontend/src/modules/capturista/` (ruta `/capturista` del frontend unificado).
