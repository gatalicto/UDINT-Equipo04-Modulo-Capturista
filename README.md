# UDINT — Equipo 4 | Módulo Capturista de Evidencias

Repositorio académico de entregables, documentación, código fuente y pruebas del Equipo 4 para la Plataforma de Inteligencia UDINT, asignatura Ingeniería de Software II.

**Institución:** Universidad Politécnica de San Luis Potosí (UPSLP).  
**Estado:** preparación e integración del módulo. Los acuerdos funcionales no equivalen a funcionalidades implementadas o probadas.

## Objetivo

Gestionar las evidencias de casos de investigación autorizados: captura de entidades, procedencia, archivos, integridad SHA-256, cadena de custodia, relaciones, etiquetas, búsqueda y formularios dinámicos.

## Alcance y dependencias

El módulo comparte base de datos, almacenamiento, auditoría y autenticación con UDINT. La autorización considera el rol general, la asignación al caso cuando corresponde y el estatus del expediente. La escritura se limita a ABIERTO y EN INVESTIGACION; EN PAUSA y CERRADO son de solo lectura. No se contempla eliminación física de evidencias.

| Equipo | Relación con el módulo | Estado del alcance |
|---|---|---|
| 1 | Arquitectura, integración y recursos comunes | Acuerdos principales establecidos |
| 2 | JWT, roles generales y API Keys | Alcance acordado; interfaz técnica pendiente |
| 3 | Casos, asignaciones y resumen de evidencias | Acuerdos cerrados |
| 5 | Plantillas OSINT y referencias a evidencias | Acuerdos principales establecidos |
| 6 | Herramientas OSINT | Sin integración directa acordada |
| 7 | Consultas restringidas | Adecuaciones específicas pendientes de delimitar |
| 8 | Reportes mediante tablas compartidas | Acuerdo establecido |
| 9 | API de consulta para RAG, incluyendo contenido autorizado | Acuerdo establecido; implementación y consumo pendientes |
| 10 | Resumen para chatbot | Consumo pospuesto por acuerdo |
| 11 | Otros servicios de la plataforma | Sin integración directa acordada |

## Organización del repositorio

| Ruta | Contenido previsto |
|---|---|
| [docs/01_alcance](docs/01_alcance/) | Alcance propio e intermodular |
| [docs/02_requerimientos](docs/02_requerimientos/) | Requerimientos, historias de usuario y catálogo |
| [docs/03_diseno](docs/03_diseno/) | Diseño, modelo de datos y custodia |
| [docs/04_integracion](docs/04_integracion/) | Contrato OpenAPI y documentación de interfaces |
| [docs/05_pruebas](docs/05_pruebas/) | Plan y resultados de pruebas |
| [docs/06_manuales](docs/06_manuales/) | Manual técnico y de usuario |
| [docs/07_gestion](docs/07_gestion/) | Minutas, matriz de adecuaciones y bitácoras |
| [backend](backend/) | Código backend propio del Equipo 4 |
| [frontend](frontend/) | Código frontend propio del Equipo 4 |
| [database/migrations](database/migrations/) | Migración SQL aprobada |
| [tests](tests/) | Pruebas automatizadas del módulo |
| [evidencias](evidencias/) | Evidencias académicas de pruebas, con datos ficticios |

Las carpetas iniciales vacías contienen archivos de control de Git; no representan entregables terminados.

## Referencias técnicas e integración

- [Repositorio central UDINT](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software): fuente oficial de las migraciones aprobadas y del backend vigente.
- [Rama de integración del Equipo 4](https://github.com/gatalicto/Modulo-1-Ingenieria-de-software/tree/integracion-equipo4): desarrollo y pruebas de integración.
- [Migración SQL del módulo](database/migrations/V202611250401__eq04_capturista_evidencias.sql): copia de la versión aprobada en el repositorio central.

Este repositorio contiene únicamente aportaciones y entregables del Equipo 4. No constituye una distribución autónoma de toda la plataforma. Las instrucciones de ejecución y el contrato OpenAPI del módulo se publicarán conforme se consolide la integración. Los contratos preliminares no sustituyen las interfaces vigentes del backend central.

## Seguridad y manejo de información

- Utilizar exclusivamente datos ficticios en las pruebas y evidencias académicas.
- No publicar contraseñas, JWT, API Keys, archivos de entorno con secretos ni archivos de evidencia operativa.
- Coordinar las modificaciones a infraestructura y migraciones compartidas con el Equipo 1.
- Registrar cambios y distinguir versiones preliminares, acuerdos y resultados efectivamente comprobados.

**Última actualización de esta estructura inicial:** 6 de diciembre de 2026.
