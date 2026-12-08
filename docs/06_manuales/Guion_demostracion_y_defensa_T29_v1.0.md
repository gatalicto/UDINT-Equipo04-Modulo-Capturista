# T29 — Guion definitivo de demostración y defensa

**UDINT · Equipo 4 · Ingeniería de Software II · UPSLP**  
**Responsable:** Héctor Josué Gómez Salazar — Analista y diseñador.  
**Fecha:** 8 de diciembre de 2026 · **Versión documental:** 1.0.  
**Código funcional:** `22aa690` · **Contrato final:** OpenAPI 1.5.0 (`dfb9ba1`).

## 1. Preparación

Reanudar el mismo Codespace de la rama demo-equipo4, no eliminarlo ni recrear los datos. Desde la raíz:

```bash
docker compose up -d
docker compose ps
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:5173/health
```

Abrir el puerto privado 5173, iniciar sesión con la cuenta ficticia autorizada y acceder a /evidencias. No mostrar contraseñas, tokens ni .env. Mantener JWT real y delegación deshabilitada. E5 original utiliza /capturista. Comprobar evidencias 9, 10 y 12 antes de exponer. No ejecutar down -v, prune ni reinicializar la base existente.

## 2. Demostración (8–10 minutos)

| Tiempo | Acción | Explicación |
|---|---|---|
| 0:00–0:50 | Presentar el módulo y arquitectura | React/Vite, FastAPI, PostgreSQL; ocho RF y siete RNF; infraestructura común y autorización por caso. |
| 0:50–1:40 | Casos asignados y filtros | Administrador global; capturista con asignación activa. INVESTIGADOR contextual solo lectura; pausa/cierre no permiten escritura. |
| 1:40–3:00 | Abrir evidencia 9 del caso 1 | Correo ficticio, procedencia, autor, V2; formulario dinámico y edición trazable. Mostrar catálogo de 12 tipos. |
| 3:00–4:10 | Mostrar adjuntos y cadena de custodia | SHA-256, verificación y descarga autorizada; explicar prueba negativa previa del archivo 5 y restauración. No alterar nuevamente el archivo. |
| 4:10–5:40 | Mostrar etiquetas, filtro y grafo | Etiqueta demo-eq04, nodos activos y aristas. Explicar unicidad del par y tipo, custodia de ambos extremos y baja histórica de relación 2. |
| 5:40–6:30 | Mostrar evidencia 10 incluyendo bajas | V4 inactiva; conserva adjunto e historial, queda fuera del grafo activo. |
| 6:30–7:40 | Mostrar evidencia 12 del caso 3 | Referencia correo E5 V1, evidencia V2, valores múltiples, recuperación histórica. Explicar rechazo 409 comprobado cuando no se recupera la definición. |
| 7:40–8:40 | Mostrar GitHub, contrato y reporte | 182 pruebas E4 backend, 7 frontend, 221 general SQLite, 5 contrato final; suites superpuestas, 12 casos Consultor PG pendientes. |
| 8:40–10:00 | Defensa y preguntas | Justificar diseño y limitaciones; no improvisar modificaciones al ambiente. |

Se prioriza mostrar registros ficticios ya comprobados y evitar mutaciones innecesarias en vivo. Si el docente solicita un alta, utilizar un caso editable, datos ficticios nuevos y la referencia explícita ofrecida por el catálogo. No repetir pruebas destructivas ni manipular el almacenamiento físico.

## 3. Defensa individual

| Tarea | Evidencia y argumento |
|---|---|
| T02 | [Minuta](../07_gestion/Minuta_de_dudas_y_decisiones_T02_v0.5.md): acuerdos y dependencias. |
| T03 | [Catálogo](../02_requerimientos/catalogo_de_tipos_de_entidades_v0.5.md): 12 tipos, 44 campos locales, definición frente a valores JSONB. |
| T08 | [Requerimientos](../02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md): ocho RF, siete RNF, diez HU. |
| T09 | [Modelo](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia_v0.5.md): siete tablas, restricciones y custodia. |
| T13 | [OpenAPI 1.5.0](../04_integracion/openapi_eq04.json): 19 rutas y 21 operaciones, incluyendo health compartido; cinco pruebas aprobadas. |
| T18 | [Plan](../05_pruebas/plan_de_pruebas_v0.5.md) y [reporte](../05_pruebas/04_Reporte_de_Pruebas.md): 112 escenarios diseñados, resultados comprobados diferenciados. |
| T24 | [Relaciones y etiquetas](../04_integracion/NOTAS_TAREA24_RF0406.md): unicidad simétrica, grafo, transacciones y custodia. |
| T29 | Manuales PDF de entrega y este guion: preparación, uso, operación y defensa. |

## 4. Preguntas frecuentes

- **¿Por qué JSONB?** Los tipos de entidad tienen atributos heterogéneos; el catálogo define campos y el backend valida valores. La referencia técnica de plantilla se conserva separada de los atributos públicos.
- **¿Por qué SHA-256?** Detecta diferencias respecto de los bytes registrados; no prueba por sí solo autenticidad ni procedencia.
- **¿Por qué baja lógica?** Preserva trazabilidad y evita eliminación física de evidencia. El historial sigue consultable bajo autorización.
- **¿Qué evita duplicados inversos?** Índice único parcial del par no ordenado de evidencias y tipo; se conserva la dirección original de la relación.
- **¿Cómo funciona la seguridad?** JWT, rol general, asignación contextual y estatus; la UI no sustituye las validaciones del servidor.
- **¿Qué pasa si E5 no responde?** El catálogo local está disponible para nuevas altas locales; una referencia E5 histórica no se reemplaza silenciosamente. La edición puede quedar bloqueada con HTTP 409.
- **¿Cómo se conserva la consistencia?** Transacciones, bloqueos y compensación de archivos ante fallos controlados; no se promete atomicidad absoluta disco/BD.
- **¿Qué queda pendiente?** A23 búsqueda de metadatos, concurrencia global de etiquetas, accesibilidad/grafos densos, reconciliación ante caída abrupta y homologación externa de E5. Delegación E9/E10 deshabilitada.

## 5. Contingencias y cierre

Si expira JWT, volver a iniciar sesión. Si el entorno no responde, consultar health y logs sin exponer secretos; no borrar volúmenes. Mostrar resultados y capturas reales previas, declarando cualquier paso no reproducible. No afirmar que la exposición se ejecutó antes de realizarla. Los PDF de manuales se entregan separadamente; no se presupone su publicación en este repositorio. La duración es orientativa.

Referencias: asignación docente, documentos de alcance y diseño, [reporte final](../05_pruebas/04_Reporte_de_Pruebas.md), [compatibilidad E5](../04_integracion/COMPATIBILIDAD_E5_DEMO.md), ejecución comunicada por el equipo el 8 de diciembre. Este guion no crea una etiqueta Git ni modifica responsabilidades originales.
