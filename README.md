# UDINT — Equipo 4 | Módulo Capturista de Evidencias

**Universidad Politécnica de San Luis Potosí · Ingeniería de Software II**  
**Entrega final:** 8 de diciembre de 2026 · **Rama de demostración:** `demo-equipo4`  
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

Usar Docker Compose con un archivo .env local no versionado, credenciales propias de prueba y JWT_SECRET aleatorio. Mantener JWT real y delegación deshabilitada. En el ambiente existente no modificar credenciales de PostgreSQL ni reinicializar sus datos.

```bash
docker compose up -d
docker compose ps
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:5173/health
```

Abrir el frontend en localhost:5173 o mediante el puerto privado del Codespace y acceder a /evidencias después de iniciar sesión. La configuración E5 versionada requiere inicialización explícita en PostgreSQL y la URL indicada en su [documentación](docs/04_integracion/COMPATIBILIDAD_E5_DEMO.md). No ejecutar nuevamente la inicialización sobre datos existentes sin revisar sus condiciones.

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
