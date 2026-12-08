# T29 — Guion de demostración y defensa individual

**Responsable:** Héctor Josué Gómez Salazar — Analista y Diseñador, Equipo 4.  
**Fecha:** 8 de diciembre de 2026.  
**Corte de referencia:** `54167d567c8aee9bc39bbe48534f71bdbe354177`.  
**Estado:** propuesta para ensayo y revisión conjunta; demostración no ejecutada. T29 sigue abierta hasta recibir y revisar manuales finales y ensayar. T30 (demostración en vivo y versión etiquetada) corresponde a Juan; este documento no crea una etiqueta ni reasigna tareas.

## 1. Objetivo y alcance

La asignación original T29 exige manual técnico, manual de usuario y preparación de demostración. La distribución de cierre acordada con Juan conserva la elaboración de manuales por sus responsables. Héctor revisa coherencia, consolida sus entregables y prepara su defensa. El código E4 permanece en la rama exclusiva por cierre de recepción de código del central. La entrega central será documental; no afirmar integración final ni cumplimiento del 100% solicitado originalmente por el docente. La migración SQL previamente incorporada es una excepción histórica, no incorporación del backend/frontend.

## 2. Control de manuales y condiciones de cierre

Base de revisión: ZIP Equipo04_Documentacion_Final entregado por Juan, manuales Markdown 02 y 03, reporte 04 y limitaciones 05. Al corte de la rama, docs/06_manuales contiene únicamente .gitkeep y docs/Equipo04 contiene README y .gitkeep. No se dispone de versiones corregidas publicadas allí. Conservar originales y solicitar confirmación de responsables; no publicar sus documentos sin revisión.

| Documento | Adecuaciones prioritarias | Estado |
| --- | --- | --- |
| Manual técnico (Juan/Arturo) | Entorno integrado local, OpenAPI objetivo v1.4.0 vs probado v1.3.1, permisos, configuración, A24–A26/A31/A33, no usar down -v ordinariamente, separar terminales y ruta de Node, distinguir esbuild de Vite y navegador | Auditoría realizada; versión corregida pendiente |
| Manual usuario (Moi) | /evidencias local, roles contextuales, sesión, excluir instrucciones DEV institucionales, campos obligatorios, E5 parcial, archivos, catálogo admin y H24-06 pendiente, capturas ficticias reales | Auditoría realizada; versión corregida pendiente |
| Reporte (Juan) | SHA exacto del entorno, resultados y omisiones, fallo contractual que interrumpe la función, trazabilidad parcial, advertencias y compilación | Revisión realizada; actualización pendiente |
| Limitaciones (equipo) | A25 atomicidad/compensación y A26 bloqueo, A27 firma, A28–A30 históricos, A32/A33, H24-06, E9/E10 fuera de entrega | Revisión realizada; actualización pendiente |
| README | Índice final, enlaces relativos y evidencia del paquete completo | Publicado; enlaces pendientes de consolidar |

## 3. Preparación del ambiente (antes de exponer)

- Coordinar con Juan una copia local integrada reproducible; identificar commit E4, baseline central, cambios locales, dependencias, configuración y migraciones. El repo exclusivo no se presume autónomo: evidencias_catalogo.py busca V202611250401__eq04_capturista_evidencias.sql en la raíz indicada por UDINT_RAIZ_REPO, raíz host o /repo; el archivo en la rama exclusiva está en database/migrations. Verificar estructura de la copia integrada, contrato histórico y montaje de solo lectura si corresponde, sin alterar SQL.
- Usar base PostgreSQL y almacenamiento desechables, separados de datos reales. No ejecutar docker compose down -v sobre volúmenes que deban conservarse. Configurar DATABASE_URL, ALMACEN_DIR o EVIDENCIAS_DIR, MAX_ARCHIVO_MB y VITE_API_URL según ambiente; no registrar secretos.
- Para sesión institucional exigir JWT_AUTH_ENABLED=true y EVIDENCIAS_DELEGACION_HABILITADA=false. Verificar login con cuentas ficticias autorizadas y asignaciones activas. El script evidencias_semilla.py utiliza X-Dev-User-Id/X-Dev-Rol y usuarios con password_hash de marcador sin acceso de login; solo sirve como opción de datos en entorno DEV aislado previamente comprobado, no autentica usuarios institucionales. No desactivar JWT para simular una prueba de seguridad exitosa. Si falta login institucional, declarar la limitación y usar evidencia histórica o demo DEV claramente identificada.
- Verificar /health, /docs, /evidencias (E4) y separación de /capturista (E5). App.jsx de la rama monta /evidencias exacta. Comprobar en navegador permisos, navegación, consola y respuesta real antes de la exposición. No asumir que todas las rutas funcionan solo por existir en código.
- Preparar caso ficticio ABIERTO o EN INVESTIGACION, usuario CAPTURISTA asignado, otro caso no autorizado y, si se dispone, INVESTIGADOR contextual. Utilizar catálogo local, sin depender de API E5 real. No sustituir referencia E5 seleccionada de manera silenciosa.
- Preparar archivo TXT inocuo con contenido ficticio y PNG válido si se demuestra IMAGEN; elegir fecha de obtención anterior a la ejecución. Obtener IDs reales del ambiente, no fijarlos. Guardar capturas sin tokens ni secretos.

## 4. Guion de demostración propuesto (8–10 minutos, duración ajustable al docente)

| Tiempo orientativo | Acción | Resultado esperado y criterio |
| --- | --- | --- |
| 0:00–1:00 | Presentar alcance, arquitectura y repositorios | Ocho RF, siete RNF; aclarar entrega documental y código exclusivo. |
| 1:00–2:00 | Abrir casos asignados, filtrar y seleccionar caso ficticio | Solo casos autorizados; administrador global. RF-04.01, PU-04, PA-01. |
| 2:00–3:30 | Crear PERSONA (nombre_completo: Persona Demo), CORREO (correo: demo@example.com), DOMINIO (dominio: example.com) y opcional IP (direccion_ip: 192.0.2.25); completar todos los campos requeridos que muestre catálogo, fuente Demo ficticia, herramienta Captura manual, fecha anterior | Alta válida y procedencia/autoría; usar IDs devueltos. RF-04.02/03, PU-07/09, PA-06. Referencia de plantilla objetivo no acreditada por flujo activo. |
| 3:30–5:00 | Crear PERSONA → CORREO USA_CORREO y CORREO → DOMINIO PERTENECE_A; abrir grafo y nodo | Aristas dirigidas, nodos activos e IP aislada si se creó. Intentar relación inversa del mismo tipo vía API si UI no la permite: 409 esperado. PU-24/25, PA-15. |
| 5:00–6:00 | Asignar etiqueta demo-t24, filtrar y retirar asociación | Asociación y custodia, no borrar catálogo/evidencia. No demostrar concurrencia global como resuelta. PU-26/48. |
| 6:00–7:00 | Dar de baja relación con motivo Corrección de vínculo ficticio, consultar grafo y custodia de ambos extremos | Arista deja de mostrarse; historial permanece, versión de evidencia no cambia por relación. PU-40/65. |
| 7:00–8:00 | Mostrar archivo ficticio, SHA-256 y verificación, si el ensayo funciona | Integridad respecto a huella; no autenticidad de origen. A24: carga incrementa versión indebidamente, no afirmar que este criterio pasa. RF-04.04. |
| 8:00–9:00 | Mostrar pruebas reportadas, limitaciones y contrato | 38/38 T24 PG y 7/7 geometría reportadas; falla referencia_plantilla; E5 parcial y H24-06 pendiente. |
| 9:00–10:00 | Preguntas y cierre | Justificar diseño, restricciones, transacciones y alcance. |

Si el tiempo es menor, priorizar alcance, modelo de datos, creación de relación, duplicado inverso, grafo, baja/custodia y evidencia T24. Los tiempos son propuesta, no duración oficial confirmada.

## 5. Evidencia, comandos y contingencias

Comandos previstos desde backend de la copia integrada correctamente configurada: `python -m pytest tests/capturista/test_relaciones.py -v`, con EQ04_TEST_POSTGRES_URL apuntando a servidor exclusivamente desechable si se quieren las ocho variantes PG; el fixture crea y elimina bases temporales, requiere permisos y no debe ejecutarse sobre servidor compartido. Desde frontend: `node --test tests/geometriaGrafo.test.mjs`. Registrar comando, SHA, entorno, resultados y omisiones. No se ejecutaron en esta revisión.

Resultados históricos del ZIP de Juan (central 0e37578 + ZIP E4 7 dic 23:09 y correcciones locales; SHA E4 exacto no acreditado): PG 162/1/0, SQLite 150/1/12, backend completo 207/1/24 (aprobadas/fallidas/omitidas); T24 38/38 PG, 30 aprobadas y 8 omitidas SQLite; geometría 7/7 Node. Suites superpuestas. Contrato probado v1.3.1: falla GET /tipos-entidad por referencia_plantilla y corta comprobaciones posteriores. No atribuir a v1.4.0. Esbuild no equivale a Vite/Playwright; cobertura 80% es meta no medida.

Si falla ambiente, no improvisar cambios destructivos ni mostrar resultados ficticios como reales. Presentar código, DER, OpenAPI, registros originales y capturas reales previamente obtenidas, declarando qué no pudo reproducirse. Si falla E5, usar catálogo local explícito donde proceda y explicar limitación. No habilitar delegación. Registrar cada incidente y mantener pruebas fallidas.

## 6. Defensa individual: ocho aportaciones

| Tarea | Documento o evidencia | Argumento central |
| --- | --- | --- |
| T02 | [Minuta retrospectiva](../07_gestion/Minuta_de_dudas_y_decisiones_T02_v0.5.md) | Identificación de alcance, dependencias y acuerdos; no inventar aprobación docente. |
| T03 | [Catálogo v0.5](../02_requerimientos/catalogo_de_tipos_de_entidades_v0.5.md) | 12 tipos, 44 campos, definición vs valores JSONB, siete plantillas proyectadas a nueve claves; tres locales. |
| T08 | [Requerimientos v0.5](../02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md) | Ocho RF, siete RNF, diez HU; distinguir alcance de cumplimiento. |
| T09 | [Modelo v0.5](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia_v0.5.md) | Siete tablas, ocho índices, tres triggers propios; integridad relacional y reglas de aplicación. |
| T13 | [OpenAPI v1.4.0](../04_integracion/openapi_eq04_v1.4.0.json) | 19 rutas, 21 operaciones incluyendo health E1, contrato objetivo humano; no certificación runtime. |
| T18 | [Plan v0.5](../05_pruebas/plan_de_pruebas_v0.5.md) | 112 escenarios (66 PU, 23 PI, 23 PA), no confundir con ejecuciones pytest. |
| T24 | [Notas v0.11](../04_integracion/NOTAS_TAREA24_RF0406.md) | Relaciones, etiquetas, grafo, bloqueos, rollback y pruebas; H24-06 integral pendiente. |
| T29 | Este guion y auditorías | Coherencia documental, preparación de demostración y límites; manuales finales y ensayo pendientes. |

Preguntas clave: ¿por qué JSONB? atributos heterogéneos sin duplicar tablas, validación explícita. ¿Por qué custodia y bitácora separadas? historial de evidencia vs auditoría transversal. ¿Cómo impedir duplicado inverso? LEAST/GREATEST y tipo en índice único parcial, además de validación de aplicación. ¿Cómo evitar cambios parciales? transacción común y rollback antes de commit; disco/BD requieren compensación. ¿Por qué BFS? ordenar nodos conectados antes de distribución elíptica; no garantiza legibilidad densa. ¿Qué demuestra SHA-256? coincidencia respecto a huella registrada, no procedencia auténtica. ¿Qué falta? E5, A23–A33, H24-06 y validación real UI/JWT; no afirmar cierre funcional. ¿Por qué no está el código central? cierre comunicado de recepción; mostrar rama exclusiva e historial.

## 7. Checklist de cierre (no ejecutado)

- [ ] Juan y Arturo confirman manual técnico corregido.
- [ ] Moi confirma manual usuario corregido y capturas reales ficticias.
- [ ] Juan confirma reporte y corte exacto o limitación de trazabilidad.
- [ ] Equipo revisa limitaciones y propuesta H24-06 como trabajo futuro.
- [ ] Ensayo local y registro de resultados reales por paso.
- [ ] Consolidar docs/Equipo04 y comprobar enlaces; incorporar entregables individuales como corresponda por acuerdo.
- [ ] Confirmar acceso docente al repositorio privado sin hacerlo público unilateralmente.
- [ ] Coordinar PR exclusivamente documental con Juan y registrar estado de T30; no crear versión etiquetada por cuenta propia.

**Fuentes y límites:** Word Equipo_04_Capturista_Evidencia_COMPLETO, cronograma T29/T30; ZIP original de Juan (02/03/04); código evidencias_semilla.py (04c1aed), evidencias_catalogo.py (deb8cf1), App.jsx (fe5825d), schemas_evidencias.py (c2fe7be), documentos versionados y notas T24. No se ejecutó instalación, pytest, Node, navegador ni demo; no se inspeccionaron nuevas versiones de manuales fuera del ZIP, ni se modificaron código, SQL, manuales ajenos o central. La duración, flujo y checklist son propuestas para ensayo.
