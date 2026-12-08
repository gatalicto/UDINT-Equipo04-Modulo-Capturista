# UDINT — Equipo 4 | Módulo Capturista de Evidencias


> **Rama definitiva de entrega:** [demo-equipo4](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/demo-equipo4). Esta es la rama que debe consultar el evaluador para el código ejecutable, documentación final y [historial de aportaciones](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/commits/demo-equipo4/). Las demás ramas son antecedentes de desarrollo; no equivalen a esta entrega. No se afirma fusión final al repositorio central ni creación de etiqueta v1.0.

**Universidad Politécnica de San Luis Potosí · Ingeniería de Software II**  
**Entrega final:** 8 de diciembre de 2026 · **Rama definitiva de entrega del Equipo 4:** `demo-equipo4`  
**Código funcional de referencia:** [22aa690](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/22aa690b55b014159026973d89181cd463de03f3) · **Contrato:** OpenAPI 1.5.0.

## Objetivo

Gestionar evidencias estructuradas de expedientes autorizados: casos asignados, doce tipos de entidad, procedencia, archivos SHA-256, cadena de custodia, relaciones, etiquetas, búsqueda y formularios dinámicos con referencia versionada de plantilla.

## Arquitectura y alcance

La rama de demostración incorpora la infraestructura común de UDINT para ejecutar el módulo con React/Vite, FastAPI, SQLAlchemy y PostgreSQL 16 mediante Docker Compose. La UI E4 es `/evidencias`; E5 conserva `/capturista`. La API E4 utiliza el prefijo `/api/v1/capturista`.

| Equipo | Interfaz o dependencia |
|---|---|
| E1 | Infraestructura, base de datos, auditoría y health compartidos. |
| E2 | Autenticación JWT común; controles comprobados en escenarios seleccionados. |
| E3 | Casos, asignaciones y resumen humano autorizado. |
| E5 | Catálogo dinámico y referencia histórica; adaptador versionado propio de la demostración, no servicio original independiente. |
| E7 | Sin consumo directo E4; mantiene sus propias consultas. |
| E8 | Compatibilidad de tablas compartidas; indicadores bajo responsabilidad de E8. |
| E9/E10 | Delegación deshabilitada; trabajo futuro condicionado. |
| E6/E11 | Sin interfaz directa requerida por E4. |

ADMINISTRADOR tiene alcance global; CAPTURISTA requiere asignación activa, con rol contextual CAPTURISTA para escritura o INVESTIGADOR para lectura. Escritura únicamente en ABIERTO y EN INVESTIGACION. EN PAUSA y CERRADO son de solo lectura. CONSULTOR no accede directamente a E4. No existe eliminación física de evidencias mediante la API.

## Documentación de entrega

| Documento | Enlace |
|---|---|
| T02 — Minuta de dudas | [Minuta v0.5](docs/07_gestion/Minuta_de_dudas_y_decisiones_T02_v0.5.md) |
| T24 — Relaciones y etiquetas | [Notas y cierre RF-04.06](docs/04_integracion/NOTAS_TAREA24_RF0406.md) |
| Alcance v0.6 | [Alcance y delimitación](docs/01_alcance/01_Alcance_y_Delimitacion_v0.6.md) |
| Requerimientos e historias | [Requerimientos](docs/02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md) |
| Catálogo v0.5 | [Tipos de entidad](docs/02_requerimientos/catalogo_de_tipos_de_entidades_v0.5.md) |
| Modelo de datos v0.5 | [Modelo y custodia](docs/03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia_v0.5.md) |
| Contrato definitivo | [OpenAPI 1.5.0](docs/04_integracion/openapi_eq04.json) |
| Compatibilidad E5 | [Configuración del adaptador](docs/04_integracion/COMPATIBILIDAD_E5_DEMO.md) |
| Plan de pruebas | [Plan v0.5](docs/05_pruebas/plan_de_pruebas_v0.5.md) |
| Resultados | [Reporte final de pruebas](docs/05_pruebas/04_Reporte_de_Pruebas.md) |
| Manual técnico | [PDF definitivo](docs/06_manuales/Manual_Tecnico_Equipo04_Final.pdf) |
| Manual de usuario | [PDF definitivo](docs/06_manuales/Manual_Usuario_Equipo04_Final.pdf) |
| Gestión | [Documentos de gestión](docs/07_gestion/) |
| Equipo y responsabilidades | [Índice del Equipo 4](docs/Equipo04/README.md) |

Los manuales definitivos están disponibles en el repositorio y se entregan también en PDF. Los documentos anteriores se conservan como antecedentes; los resultados de ejecución vigentes están en el reporte final.

## Ejecución y demostración

### Requisitos y preparación de una copia nueva

Git, Docker con Compose v2 y acceso al repositorio. Clonar explícitamente la rama definitiva:

```bash
git clone --branch demo-equipo4 --single-branch https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista.git
cd UDINT-Equipo04-Modulo-Capturista
```

Configurar `.env` local con `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB=udint_demo` y `JWT_SECRET` propios; no usar credenciales de producción. `PLANTILLAS_URL=http://127.0.0.1:8000/api/v1/plantillas` activa la compatibilidad E5. En Codespaces ajustar `UDINT_FRONTEND_URL` y `UDINT_FRONTEND_HOST` a la URL HTTPS y host del puerto 5173 cuando corresponda. Las migraciones montadas en Compose se aplican al crear el volumen PostgreSQL vacío; consultar el manual técnico para preparar usuarios ficticios con contraseña válida y la inicialización E5 explícita. La copia recién clonada no contiene los registros privados ni la sesión de la demostración existente.

### Arranque del entorno ya preparado

Usar Docker Compose con un archivo .env local no versionado, credenciales propias de prueba y JWT_SECRET aleatorio. Mantener JWT real y delegación deshabilitada. En el ambiente existente no modificar credenciales de PostgreSQL ni reinicializar sus datos.

```bash
docker compose up -d
docker compose ps
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:5173/health
```

Abrir el frontend en localhost:5173 o mediante el puerto privado del Codespace y acceder a /evidencias después de iniciar sesión. La configuración E5 versionada requiere inicialización explícita en PostgreSQL y la URL indicada en su [documentación](docs/04_integracion/COMPATIBILIDAD_E5_DEMO.md). No ejecutar nuevamente la inicialización sobre datos existentes sin revisar sus condiciones. PostgreSQL persiste en el volumen `pgdata` y adjuntos en `data/evidencias/`. Para reanudar, abrir el mismo Codespace y ejecutar los comandos anteriores; no eliminar el Codespace ni el volumen.

## Resultados

| Verificación | Resultado |
|---|---|
| Backend E4 PostgreSQL | 182 aprobadas, 0 fallos |
| Backend E4 SQLite | 164 aprobadas, 18 omitidas (ejecutadas con PG) |
| Frontend | 7 aprobadas |
| Backend general SQLite | 221 aprobadas, 30 omitidas |
| Contrato final 1.5.0 | 5 aprobadas |
| Compilación Vite | Exitosa |

Los ocho RF tienen escenarios principales comprobados. Las suites se superponen; 12 pruebas PG del Consultor no se ejecutaron. El plan contempla 112 escenarios diseñados, no 112 ejecuciones acreditadas; no se midió cobertura. Consultar el reporte para comandos, incidencias, trazabilidad y límites.

## Seguridad y mantenimiento

Usar exclusivamente datos ficticios. No publicar .env, claves JWT, contraseñas, tokens ni archivos privados. Conservar volúmenes; no utilizar `docker compose down -v` ni `docker system prune` para el cierre ordinario. Pendientes: exclusión de metadatos técnicos de búsqueda, concurrencia global de etiquetas, accesibilidad y grafos densos, reconciliación ante caída abrupta y homologación institucional externa de E5.

**Repositorio central de referencia:** https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software  
**Migración E4:** [SQL](database/migrations/V202611250401__eq04_capturista_evidencias.sql).  
Los resultados describen la rama de demostración, no una certificación de toda la plataforma.
