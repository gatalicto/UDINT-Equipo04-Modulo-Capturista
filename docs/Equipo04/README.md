# Equipo 4: Módulo Capturista de Evidencias (UDINT)

**Universidad Politécnica de San Luis Potosí (UPSLP)**  
**Materia:** Ingeniería de Software II · **Docente:** Mtro. Rafael Llamas C.  
**Estado:** propuesta de cierre documental para revisión del equipo · 8 de diciembre de 2026.

## 1. Integrantes y responsabilidades

Los roles y las actividades de referencia corresponden a las secciones 6.1 y 6.2 de la asignación del proyecto final del Equipo 4. La coordinación de cierre redistribuye la preparación de documentos sin borrar las aportaciones individuales.

| Integrante | Rol de referencia | Responsabilidades y actividades asignadas en el cronograma |
|---|---|---|
| Juan Francisco Ortega Jiménez (líder) | Líder de equipo e integrador | Coordinación, tablero, requisitos de datos, arquitectura, autenticación y casos, integración y entrega (T01, T05, T06, T11, T14, T16, T22, T27, T30). |
| Héctor Josué Gómez Salazar | Analista y diseñador | Análisis y dudas (T02), catálogo (T03), requerimientos e historias de usuario (T08), modelo de datos y custodia (T09), OpenAPI (T13), plan de pruebas (T18), relaciones y etiquetas (T24), manuales y demostración (T29). |
| Luis Arturo Rocha Zarazúa | Desarrollador backend | Requisitos preliminares y casos de uso (T04), migraciones (T12), API de evidencia (T15), archivos (T19), custodia (T23), formularios dinámicos E5 (T26). |
| Moisés Medina Ávila | Desarrollador frontend y QA | Entorno (T07), prototipos (T10), casos asignados (T17), pantallas de captura (T20), pruebas y defectos (T21), búsqueda (T25), pruebas de integración y aceptación (T28). |

La asignación permite redistribuir actividades; los commits, documentos y evidencias de ejecución permiten comprobar las contribuciones efectivas. Para el cierre, Juan Francisco coordina el reporte y manual técnico, Arturo apoya la sección de archivos y custodia, Moisés actualiza el manual de usuario y Héctor actualiza alcance, requerimientos y contrato, además de revisar la coherencia documental.

## 2. Qué hace el módulo

El módulo permite registrar y administrar evidencia OSINT estructurada y trazable de expedientes autorizados. El alcance comprometido conserva los ocho requisitos funcionales (seis M y dos S adoptados) y los siete requisitos no funcionales de la asignación. La siguiente tabla expresa objetivos, no certificación de cumplimiento integral.

| Requisito | Funcionalidad |
|---|---|
| RF-04.01 | Consultar casos asignados y autorizados. |
| RF-04.02 | Capturar y consultar evidencias de doce tipos de entidad. |
| RF-04.03 | Registrar fuente, herramienta, fecha de obtención y responsable. |
| RF-04.04 | Adjuntar archivos, calcular SHA-256, verificar integridad y proteger descargas. |
| RF-04.05 | Conservar cadena de custodia, cambios y bajas lógicas. |
| RF-04.06 | Relacionar evidencias, asignar etiquetas y visualizar el grafo del caso. |
| RF-04.07 | Buscar y filtrar evidencias autorizadas. |
| RF-04.08 | Formularios dinámicos con catálogo local y compatibilidad con plantillas del Equipo 5, incluyendo su procedencia histórica. |

Se conserva la integración funcional con E3 y E5; la implementación de plantillas E5 es parcial. E1 y la autenticación existente de E2 son dependencias institucionales. E7 no requiere consumo directo de la API E4; E8 conserva compatibilidad SQL y responsabilidad sobre sus indicadores. La delegación E9/E10 queda fuera de la entrega activa (deshabilitada por defecto), sin retirar el resumen humano E3. E6 y E11 no requieren interfaz directa E4. Consultar el alcance y las limitaciones para detalles.

## 3. Modalidad de entrega y código fuente

Según la comunicación de Juan Francisco del 7 de diciembre de 2026, E1 cerró la recepción de PR de código y admite documentación en `docs/`. La entrega prevista se limita a `docs/Equipo04/`; no se afirma que la implementación E4 haya sido fusionada al central ni que la delimitación tenga aprobación académica independiente. La migración SQL E4 ya fue incorporada mediante el [PR #13](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/13).

- [Repositorio exclusivo E4, rama consolidacion-equipo4](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/consolidacion-equipo4).
- [Corte documental verificado b3a0a94](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/b3a0a9463304fe671e95f3050264879232062e2d): incluye las tres actualizaciones documentales de Héctor; no es el SHA acreditado de la ejecución de pruebas.
- [Repositorio central UDINT](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software).

El repositorio E4 es privado; el profesor necesitará permiso de lectura para consultar código y aportaciones. El acceso está pendiente de confirmación. Para reproducir el entorno integrado se requiere incorporar selectivamente el código E4 en una copia compatible del central; no sobrescribir archivos de otros equipos ni eliminar volúmenes con datos. La ruta frontend prevista de E4 es `/evidencias`, separada de `/capturista` de E5.

## 4. Resultados documentados

Las evidencias originales corresponden a la ejecución integrada local reportada por Juan Francisco el 7 de diciembre de 2026 a las 23:44, sobre `main` central `0e37578` y una copia ZIP de E4 con correcciones locales. El SHA exacto E4 de la ejecución está pendiente de acreditar. No se atribuyen estos resultados a un PR fusionado ni al corte documental posterior.

| Verificación | Aprobadas | Fallidas | Omitidas | Evidencia |
|---|---:|---:|---:|---|
| Módulo en PostgreSQL 16 | 162 | 1 | 0 | [Salida](evidencias/pytest_modulo_postgresql.txt) |
| Módulo en SQLite | 150 | 1 | 12 | [Salida](evidencias/pytest_modulo_sqlite.txt) |
| Backend completo | 207 | 1 | 24 | [Salida](evidencias/pytest_backend_completo.txt) |
| Geometría del grafo (Node.js) | 7 | 0 | 0 | [Salida](evidencias/geometria_grafo.txt) |

Las suites se superponen y no deben sumarse. Los registros también documentan 13 scripts de inicialización SQL satisfactorios ([salida](evidencias/migraciones_postgresql.txt)) y compilación mediante esbuild ([salida](evidencias/build_frontend.txt)); esta última no acredita por sí sola build Vite ni pruebas funcionales de navegador. T24 registra 38 pruebas aprobadas en PostgreSQL; el cierre concurrente de la política global de etiquetas H24-06 sigue pendiente.

La prueba contractual fallida detectó la ausencia de `referencia_plantilla` en `GET /api/v1/capturista/tipos-entidad`. La función se detiene en ese punto, por lo que no acredita las comprobaciones posteriores ni permite afirmar que no existan otras incompatibilidades. Los resultados corresponden al contrato v1.3.1; el v1.4.0 es el contrato objetivo de cierre, no una API certificada mediante esas ejecuciones. Véanse [reporte](04_Reporte_de_Pruebas.md) y [limitaciones](05_Limitaciones_y_Trabajo_Futuro.md). Los datos utilizados deben ser ficticios.

## 5. Índice de entrega documental

| Documento | Contenido |
|---|---|
| [01_Alcance_y_Delimitacion.md](01_Alcance_y_Delimitacion.md) | Alcance v0.5, límites, dependencias y criterios de aceptación. |
| [02_Manual_Tecnico.md](02_Manual_Tecnico.md) | Arquitectura, API, configuración, seguridad, instalación y pruebas. |
| [03_Manual_de_Usuario.md](03_Manual_de_Usuario.md) | Uso del módulo y restricciones de las operaciones. |
| [04_Reporte_de_Pruebas.md](04_Reporte_de_Pruebas.md) | Resultados y cobertura de las ejecuciones documentadas. |
| [05_Limitaciones_y_Trabajo_Futuro.md](05_Limitaciones_y_Trabajo_Futuro.md) | Hallazgos técnicos, dependencias y pendientes. |
| [06_Requerimientos_e_Historias_de_Usuario.md](06_Requerimientos_e_Historias_de_Usuario.md) | Requisitos v0.5, criterios y trazabilidad. |
| [openapi_eq04_v1.4.0.json](openapi_eq04_v1.4.0.json) | Contrato objetivo de la API (OpenAPI 3.1). |
| [evidencias/](evidencias/) | Registros originales de ejecución. |

El contrato histórico empleado en las pruebas permanece en el [repositorio E4, docs/04_integracion/openapi_eq04.json (v1.3.1)](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/b3a0a9463304fe671e95f3050264879232062e2d/docs/04_integracion/openapi_eq04.json). No sustituirlo sin coordinar las pruebas contractuales.

## 6. Cierre y revisión

Este índice es una propuesta para consolidar el paquete final. Los manuales, el reporte y las limitaciones deben incorporar las observaciones de revisión de sus responsables; los resultados nuevos deberán acompañarse de evidencia y commits identificables. Las actualizaciones del catálogo, modelo de datos, plan de pruebas y demás entregables de análisis y diseño se revisarán en el repositorio E4, sin anticipar su inclusión en el paquete central hasta acordarla con el equipo. No se certifica cumplimiento total, integración definitiva ni aprobación docente.
