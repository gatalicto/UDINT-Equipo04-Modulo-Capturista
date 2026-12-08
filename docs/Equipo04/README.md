# Equipo 4: Módulo Capturista de Evidencias (UDINT)


> **Rama definitiva de entrega:** [demo-equipo4](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/demo-equipo4). Esta es la rama que debe consultar el evaluador para el código ejecutable, documentación final y [historial de aportaciones](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/commits/demo-equipo4/). Las demás ramas son antecedentes de desarrollo; no equivalen a esta entrega. No se afirma fusión final al repositorio central ni creación de etiqueta v1.0.

**Universidad Politécnica de San Luis Potosí (UPSLP)**  
**Materia:** Ingeniería de Software II · **Docente:** Mtro. Rafael Llamas C.  
**Estado:** entrega documental final · 8 de diciembre de 2026.

## 1. Integrantes y responsabilidades

Los roles y las actividades de referencia corresponden a las secciones 6.1 y 6.2 de la asignación del proyecto final del Equipo 4. La coordinación de cierre redistribuye la preparación de documentos sin borrar las aportaciones individuales.

| Integrante | Rol de referencia | Responsabilidades y actividades asignadas en el cronograma |
|---|---|---|
| Juan Francisco Ortega Jiménez (líder) | Líder de equipo e integrador | Coordinación, tablero, requisitos de datos, arquitectura, autenticación y casos, integración y entrega (T01, T05, T06, T11, T14, T16, T22, T27, T30). |
| Héctor Josué Gómez Salazar | Analista y diseñador | Análisis y dudas (T02), catálogo (T03), requerimientos e historias de usuario (T08), modelo de datos y custodia (T09), OpenAPI (T13), plan de pruebas (T18), relaciones y etiquetas (T24), manuales y demostración (T29). |
| Luis Arturo Rocha Zarazúa | Desarrollador backend | Requisitos preliminares y casos de uso (T04), migraciones (T12), API de evidencia (T15), archivos (T19), custodia (T23), formularios dinámicos E5 (T26). |
| Moisés Medina Ávila | Desarrollador frontend y QA | Entorno (T07), prototipos (T10), casos asignados (T17), pantallas de captura (T20), pruebas y defectos (T21), búsqueda (T25), pruebas de integración y aceptación (T28). |

La asignación permite redistribuir actividades; los commits, documentos y evidencias de ejecución permiten comprobar las contribuciones efectivas. Para el cierre, Juan Francisco coordina el reporte y manual técnico, Arturo apoya la sección de archivos y custodia, Moisés actualiza el manual de usuario y Héctor actualiza alcance, requerimientos y contrato, además de revisar la coherencia documental.

## 2. Módulo y alcance

El Equipo 4 gestiona evidencias OSINT estructuradas de expedientes autorizados. Se conservan los ocho RF: casos asignados, entidades, procedencia, adjuntos SHA-256, cadena de custodia, relaciones/etiquetas/grafo, búsqueda y formularios dinámicos. Los escenarios principales de los ocho RF fueron comprobados; no equivalen a aceptación exhaustiva.

## 3. Código y resultados

- [Rama de entrega y demostración](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/demo-equipo4).
- [Historial de commits](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/commits/demo-equipo4/).
- Código funcional probado: 22aa690; contrato final 1.5.0: dfb9ba1.
- Backend E4 PostgreSQL: 182 aprobadas; SQLite: 164 aprobadas y 18 omitidas cubiertas en PG. Frontend: 7 aprobadas. Backend general SQLite: 221 aprobadas y 30 omitidas. Contrato final: 5 aprobadas. Build Vite exitoso. Suites superpuestas; 12 pruebas Consultor PG no ejecutadas. Cobertura no medida.
- La rama usa infraestructura común de UDINT; la compatibilidad E5 versionada corresponde al adaptador de demostración, no a una certificación de integración externa. Delegación E9/E10 deshabilitada y E7 sin acceso directo E4.

## 4. Índice definitivo de documentación

| Documento | Ubicación |
|---|---|
| T02 — Minuta de dudas | [Minuta v0.5](../07_gestion/Minuta_de_dudas_y_decisiones_T02_v0.5.md) |
| T24 — Relaciones y etiquetas | [Notas y cierre RF-04.06](../04_integracion/NOTAS_TAREA24_RF0406.md) |
| Alcance | [v0.6](../01_alcance/01_Alcance_y_Delimitacion_v0.6.md) |
| Requerimientos | [RF e historias](../02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md) |
| Catálogo | [v0.5](../02_requerimientos/catalogo_de_tipos_de_entidades_v0.5.md) |
| Modelo y custodia | [v0.5](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia_v0.5.md) |
| OpenAPI | [1.5.0](../04_integracion/openapi_eq04.json) |
| Plan | [v0.5](../05_pruebas/plan_de_pruebas_v0.5.md) |
| Manual técnico | [PDF definitivo](../06_manuales/Manual_Tecnico_Equipo04_Final.pdf) |
| Manual de usuario | [PDF definitivo](../06_manuales/Manual_Usuario_Equipo04_Final.pdf) |
| Reporte final | [Resultados y limitaciones](../05_pruebas/04_Reporte_de_Pruebas.md) |

Los manuales definitivos están disponibles en el repositorio y se entregan también en PDF. El acceso docente requiere autorización si el repositorio permanece privado. Los resultados corresponden al entorno de demostración identificado, no a una certificación de toda la plataforma.
