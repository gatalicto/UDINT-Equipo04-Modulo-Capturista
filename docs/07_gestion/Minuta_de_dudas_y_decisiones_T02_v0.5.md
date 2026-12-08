# T02 — Minuta retrospectiva de dudas y decisiones de análisis

> **Actualización de cierre — 8 de diciembre de 2026 (T02).** Minuta retrospectiva definitiva; no acredita reunión ni aprobación docente no documentada. Catálogo y modelo v0.5, alcance v0.6, contrato 1.5.0, plan v0.5 y reporte final publicados. JWT, custodia y E5 versionado comprobados en escenarios seleccionados. Rama definitiva de entrega: `demo-equipo4`; código funcional `22aa690`; contrato final `1.5.0` (`dfb9ba1`). Véase [reporte final de pruebas](../05_pruebas/04_Reporte_de_Pruebas.md). Los cortes, propuestas, incidencias y resultados anteriores que se conservan en el cuerpo son antecedentes históricos o criterios de diseño; no describen por sí solos el estado actual ni acreditan aceptación exhaustiva.


**UDINT · Equipo 4 · Módulo Capturista de Evidencias**  
**Responsable:** Héctor Josué Gómez Salazar — Analista y diseñador  
**Fecha de consolidación:** 8 de diciembre de 2026 · **Versión:** 0.5 (entrega final)  
**Corte del repositorio:** `2634d7e993c4911a8175b22f04e220ed39b128ac`.

## 1. Objeto y procedencia

La asignación docente, secciones 6.2 y 6.4, establece la actividad 2, «Análisis del documento UDINT y aclaración de dudas con el docente», prevista del 9 al 10 de noviembre, con entregable «Minuta de dudas» (WBS 2.1). Este documento reconstruye los asuntos de análisis a partir de la asignación y los acuerdos documentados posteriormente. No es un acta contemporánea de una reunión de noviembre, ni una transcripción de preguntas y respuestas del profesor. No atribuye aprobaciones docentes sin evidencia directa. Las preguntas se formulan retrospectivamente para explicar las decisiones.

## 2. Línea base del análisis

El objetivo de E4 es consultar casos asignados y gestionar evidencia estructurada y trazable, con una API para consumidores institucionales. Se conservan los ocho RF y siete RNF de la asignación. RF-04.06 y RF-04.08, originalmente priorizados como S, permanecen adoptados por el equipo; no se eliminan para ajustar la entrega. La generación de reportes en formato de plantillas y la ejecución automática de herramientas OSINT están fuera de alcance propio. La delimitación técnica posterior no sustituye la evaluación académica original.

## 3. Registro retrospectivo de dudas

| ID | Pregunta de análisis | Decisión o criterio documentado | Estado y trazabilidad |
|---|---|---|---|
| T02-D01 | ¿Qué debe desarrollar E4 y qué pertenece a otros módulos? | Casos autorizados, evidencia, procedencia, adjuntos, custodia, relaciones, etiquetas, búsqueda y formularios dinámicos. No ejecutar herramientas OSINT ni generar reportes de plantillas. | Asignación §§2–4; alcance v0.5. |
| T02-D02 | ¿Quién administra identidades, casos y asignaciones? | E2 administra autenticación institucional; E3 casos y asignaciones; E4 reutiliza servicios y datos comunes sin duplicarlos. | Delimitación interna v0.5; validación institucional pendiente. |
| T02-D03 | ¿Qué permisos permiten consultar o modificar? | ADMINISTRADOR global; CAPTURISTA general con asignación CAPTURISTA activa escribe en casos habilitados; INVESTIGADOR contextual lee; CONSULTOR sin acceso directo. Escritura en ABIERTO o EN INVESTIGACION; EN PAUSA y CERRADO solo lectura. | Criterio E4; alcance §2.2 y requisitos v0.5. |
| T02-D04 | ¿Cómo se representa la evidencia? | Doce tipos de entidad, atributos específicos y procedencia común. Siete tablas E4; atributos JSONB; sin alterar migración aprobada. | Catálogo y modelo v0.4; alcance §2.1; actualización documental pendiente. |
| T02-D05 | ¿Cómo conservar archivos e integridad? | Almacenamiento privado, límite configurable de 20 MB por defecto, SHA-256 y autorización de descarga; IMAGEN y DOCUMENTO requieren archivo. | Asignación §§3.1–3.2; diseño objetivo; A24–A26/A33 pendientes. |
| T02-D06 | ¿Cómo conservar historial sin borrar evidencia? | Baja lógica, custodia de solo inserción, auditoría institucional y transacción coherente; versión de evidencia aumenta por modificación de datos o baja, no por archivos/relaciones/etiquetas. | Alcance §2.1; A24/A25/A26/A31 limitan garantías de implementación. |
| T02-D07 | ¿Cómo relacionar entidades? | Relaciones del mismo caso, sin autorrelación ni duplicados activos invertidos del mismo tipo; grafo de activos. H24-05 permite baja histórica de relaciones activas con extremos inactivos bajo autorización de escritura. | Diseño E4 y T24; H24-05 implementado según antecedentes y pruebas reportadas. |
| T02-D08 | ¿Cómo compartir etiquetas sin exponer otros casos? | Catálogo global para administrador, visibilidad contextual de etiquetas de evidencias activas para capturistas autorizados. | H24-06.2 implementado; política integral H24-06, concurrencia y riesgo de inferencia pendientes. |
| T02-D09 | ¿Cómo se integran plantillas E5? | Mantener RF-04.08 completo, origen/ID/versión, historial y respaldo local condicionado; no ocultar errores de autorización mediante respaldo. | Alcance v0.5 §3; adaptación parcial, A28–A30/A32; API real por homologar. |
| T02-D10 | ¿Quién consume la evidencia? | E3 conserva resumen humano; E5 integración completa objetivo; E8 compatibilidad SQL con indicadores propios; E7 sin integración directa; E9/E10 delegación fuera de entrega, deshabilitada; E6/E11 sin dependencia directa. | Delimitación interna aprobada según alcance v0.5; no equivale a aprobación docente. |
| T02-D11 | ¿Cómo se documenta la interfaz? | API bajo /api/v1/capturista; frontend E4 /evidencias, E5 /capturista; respuestas comunes y descarga binaria protegida. OpenAPI v1.4.0 objetivo, v1.3.1 antecedente probado. | Contratos publicados; homologación y pruebas de la nueva versión pendientes. |
| T02-D12 | ¿Cómo acreditar cumplimiento? | Mantener trazabilidad RF/RNF/HU/CA y plan de pruebas; distinguir diseño, implementación, pruebas reportadas y pendientes. | T08/T13 actualizados; T18 pendiente de actualización. |
| T02-D13 | ¿Cómo entregar cuando E1 cierra PR de código? | Código conservado en rama exclusiva; PR central previsto exclusivamente documental; migración ya integrada según alcance; acceso docente pendiente. | Comunicación de líder recogida en alcance v0.5; confirmación académica directa no acreditada. |

## 4. Aclaraciones académicas por confirmar

- Confirmación docente de la modalidad documental frente al objetivo original de integración y Definition of Done.
- Confirmación académica de las interfaces externas excluidas de la entrega (E7 y delegación E9/E10), sin eliminar requisitos obligatorios ni reducir E5.
- Fecha definitiva y condiciones de demostración y entrega, sin inferir una fecha a partir de una prórroga reportada.
- Disponibilidad de una minuta original, mensaje o evidencia directa de las aclaraciones realizadas al docente; incorporar referencia y fecha auténticas si se recuperan.

## 5. Relación con los entregables del analista y diseñador

| Actividad | Producto y relación con T02 |
|---|---|
| T03 | Catálogo: delimita los doce tipos y validaciones. |
| T08 | Requisitos e historias: convierte dudas en criterios verificables. |
| T09 | Modelo de evidencia y custodia: traduce requisitos a estructura de datos. |
| T13 | OpenAPI: formaliza interfaces, permisos y respuestas. |
| T18 | Plan: verifica criterios mediante escenarios identificados. |
| T24 | Relaciones, etiquetas y grafo: materializa RF-04.06 y sus restricciones. |
| T29 | Manuales y demostración: comunica uso real, resultados y limitaciones. |

## 6. Fuentes y límites

- Asignación docente `Equipo_04_Capturista_Evidencia_COMPLETO.docx`, §§2–4, 6.1–6.4, 6.8 y 7 (inspeccionada directamente).
- [Alcance y delimitación v0.5](../01_alcance/01_Alcance_y_Delimitacion.md), inspeccionado en copia local.
- [Requerimientos v0.5](../02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md) y [OpenAPI v1.4.0](../04_integracion/openapi_eq04_v1.4.0.json), referencias documentales publicadas.
- `Memoria_de_continuidad_UDINT_Equipo4.txt`, v1.3, antecedente de acuerdos y estados; no es acta docente.
- [Minuta de acuerdos v0.4](Minuta_acuerdos_integracion_Equipo4_v0.4.docx) y [Matriz v0.4](Matriz_adecuaciones_Equipo4_v0.4.xlsx): identificadas en el árbol del repositorio; no se ha reabierto su contenido en esta revisión. Deben contrastarse antes de sustituirlas o actualizarlas.

No se realizaron pruebas nuevas ni modificaciones al repositorio. Los identificadores T02-D01–D13 son nuevos, propuestos para trazabilidad retrospectiva, no numeración histórica. Esta minuta complementa los documentos existentes y no los reemplaza.
