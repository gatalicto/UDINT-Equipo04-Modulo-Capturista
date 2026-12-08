# Reporte final de pruebas — Equipo 04 UDINT

**Universidad Politécnica de San Luis Potosí · Ingeniería de Software II**  
**Fecha:** 8 de diciembre de 2026 · **Versión:** 1.0  
**Módulo:** Capturista — casos asignados y gestión de evidencias.  
**Rama:** `demo-equipo4` · **Código funcional probado:** `22aa690b55b014159026973d89181cd463de03f3` · **Contrato final:** `1.5.0`, commit documental `dfb9ba1`.

## 1. Objetivo y ambiente

Verificar la implementación del módulo en escenarios académicos ficticios, con pruebas automatizadas, comprobaciones manuales y revisión de persistencia. Ambiente GitHub Codespaces, Docker Compose, Python 3.12.16, pytest 9.2.0, PostgreSQL 16 con pgvector, Node 24.23.0 y Vite 8.4.0. Backend puerto 8000, frontend 5173, UI E4 /evidencias. JWT real habilitado en demostración; las suites emplean configuración aislada de prueba, no sustituyen las comprobaciones de autenticación real.

## 2. Resultados de regresión

| Suite | Aprobadas | Fallidas | Omitidas | Tiempo |
|---|---:|---:|---:|---|
| E4 SQLite | 164 | 0 | 18 | 13.97 s |
| E4 PostgreSQL aislado | 182 | 0 | 0 | 23.63 s |
| Frontend: geometría del grafo | 7 | 0 | 0 | 97.35 ms |
| E6 diagnóstico corregido | 23 | 0 | 0 | 0.80 s |
| Backend general SQLite | 221 | 0 | 30 | 20.38 s |
| Contrato 1.4.0 | 5 | 0 | 0 | No registrada |
| Contrato 1.5.0 | 5 | 0 | 0 | No registrada |

Las suites se superponen: 182 casos backend E4 y 7 frontend distintos aprobados. Las 18 omisiones E4 en SQLite se ejecutaron satisfactoriamente con PostgreSQL; las otras 12 omisiones de la suite general corresponden al Consultor y no se ejecutaron. No se midió cobertura de sentencias. El plan v0.5 contiene 112 escenarios diseñados (66 PU, 23 PI, 23 PA); no existe una correspondencia completa acreditada de cada ID con las ejecuciones. No afirmar 112 escenarios aprobados ni cobertura del 100%.

Build Vite de producción exitoso: 2255 módulos, 2.51 s; JS 608.69 kB (gzip 165.10 kB). Advertencia de paquete superior a 500 kB y directorio temporal externo, sin fallo. Geometría: siete casos, incluidos nodos aislados, aristas recíprocas, entradas inválidas y distribución de 80 nodos; no equivale a validación visual de grafos grandes.

## 3. Escenarios funcionales comprobados

| RF | Evidencia observada | Resultado del escenario |
|---|---|---|
| 04.01 Casos asignados | JWT real; rechazo de caso ajeno y CONSULTOR 403; lectura contextual INVESTIGADOR, escritura denegada; pausa/cierre 409 para escritura | Satisfactorio |
| 04.02 Entidades | Catálogo de 12 tipos; alta y edición de persona/correo ficticios | Satisfactorio |
| 04.03 Procedencia | Fuente, herramienta, fecha y autor comprobados en UI y SQL | Satisfactorio |
| 04.04 Archivos | Adjuntar, verificar, descargar y cotejar SHA-256; alteración controlada del archivo 5 detectada y descarga bloqueada 409; restauración verificada | Satisfactorio |
| 04.05 Custodia | Evidencia 10 V4 inactiva; archivo 3 conservado, historial y rechazo de edición 409 | Satisfactorio |
| 04.06 Relaciones | Relación 2 creada y retirada, duplicados directo/inverso rechazados, etiqueta 4 asignada y retirada, grafo actualizado | Satisfactorio |
| 04.07 Búsqueda | 14 escenarios seleccionados de texto, tipo, etiqueta, fecha, autor, archivo, bajas y combinación | Satisfactorio |
| 04.08 Plantillas | Evidencia 12 caso 3, correo E5 V1, evidencia V2 tras editar; atributos múltiples y referencia preservada; caída simulada: 12 tipos locales, consulta histórica disponible y edición bloqueada 409 | Satisfactorio |

Estos resultados son escenarios seleccionados, no aceptación exhaustiva de cada requisito.

## 4. Integridad y trazabilidad

La última verificación SQL posterior a la regresión PostgreSQL E4 confirmó evidencia 9 activa V2, evidencia 10 inactiva V4 y evidencia 12 activa V2, 34 movimientos de custodia con máximo ID 34 y ausencia de bases temporales residuales E4. La evidencia 12 tiene movimientos 33 (ALTA V1) y 34 (MODIFICACION V2); el rechazo histórico no generó cambios. La carga de archivos no incrementa la versión en la implementación actual; se conserva el historial anterior a la corrección. La verificación negativa registra VERIFICACION_HASH y no una descarga exitosa. SHA-256 verifica coincidencia de bytes respecto de la huella registrada, no autenticidad de origen.

## 5. Incidencias y resolución

- Regresión general inicial: 199 aprobadas, 22 fallidas, 30 omitidas. E6 aislado: 1 aprobada y 22 fallidas con HTTP 401. La clave JWT de prueba no coincidía con la configuración esperada por los tests. Al inyectar exclusivamente la clave ficticia esperada en el contenedor temporal, E6 pasó 23/23 y la general 221/221 ejecutadas. No se modificó la autenticación real.
- Referencias de plantilla: separación de metadatos reservados de atributos de respuesta y recuperación histórica; contrato 1.4.0 y 1.5.0 aprobados 5/5 cada uno.
- Archivos: corrección del incremento indebido de versión, compensación ante fallos controlados y bloqueo concurrente común. Se mantiene la limitación de atomicidad entre disco y BD ante caída abrupta o commit incierto.
- Advertencias: Starlette/httpx, constante HTTP 422 obsoleta, longitud de clave ficticia HMAC en tests E6 y tamaño de paquete Vite. No son fallos de ejecución.

## 6. Reproducción

Desde la raíz de la rama de demostración, con Docker Compose disponible. No usar pytest sin ruta (existe suite histórica backend/test). No utilizar la BD de demostración para fixtures destructivos.

```bash
docker compose run --rm --no-deps \
  -e DATABASE_URL=sqlite:// -e EQ04_TEST_POSTGRES_URL= \
  -e TEST_POSTGRES_ADMIN_URL= -e JWT_AUTH_ENABLED=false \
  -e JWT_SECRET=udint_mock_dev_secret_no_prod \
  -e EVIDENCIAS_DELEGACION_HABILITADA=false \
  -e PLANTILLAS_URL= -e EQUIPO5_API_URL= \
  -e EVIDENCIAS_DIR=/tmp/evidencias_regresion_general \
  backend python -m pytest tests -q --tb=short -ra
docker compose exec -T frontend node --test tests/geometriaGrafo.test.mjs
docker compose exec -T frontend npm run build -- --outDir /tmp/udint_eq04_build
```

Para E4 SQLite cambiar la ruta pytest a tests/capturista; para contrato, a tests/capturista/test_contrato_openapi.py. PostgreSQL requiere EQ04_TEST_POSTGRES_URL apuntando a la base administrativa de un servidor de pruebas autorizado, nunca a udint_demo; las fixtures crean/eliminan bases temporales y aplican migraciones. La ejecución acreditada utilizó el servicio db local con bases temporales separadas y verificó su limpieza. No exponer secretos ni modificar .env real para ejecutar las suites.

## 7. Conclusión y límites

El código funcional de referencia superó las regresiones propias E4, las pruebas frontend y los escenarios manuales principales. El contrato definitivo 1.5.0 conserva 19 rutas y 21 operaciones (incluida /health compartida), y sus cinco pruebas existentes pasaron. No se acredita validación formal exhaustiva OpenAPI, cobertura medida, aceptación completa del plan ni integración institucional con un servicio E5 independiente. Pendientes: búsqueda sin coincidencias en metadatos internos, concurrencia global de etiquetas, accesibilidad y visualización densa, reconciliación ante caída abrupta, revisión de indicadores UI y origen IP de auditoría. Delegación E9/E10 deshabilitada; E7 sin consumo directo E4.

## 8. Referencias y procedencia de resultados

- [Plan de pruebas v0.5](plan_de_pruebas_v0.5.md).
- [Contrato final OpenAPI](../04_integracion/openapi_eq04.json).
- [Compatibilidad E5 de demostración](../04_integracion/COMPATIBILIDAD_E5_DEMO.md).
- [Código funcional de referencia](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/22aa690b55b014159026973d89181cd463de03f3).
- Salidas de terminal, consultas SQL y comprobaciones de navegador comunicadas por Héctor el 8 de diciembre de 2026. Este reporte consolida esos resultados, no constituye una nueva ejecución. Las salidas originales completas no se incorporan en este commit; no se inventan archivos de evidencia ni tiempos faltantes.
