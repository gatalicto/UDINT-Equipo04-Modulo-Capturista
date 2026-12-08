# Tarea 24 — Candidato RF-04.06 v0.3

> **Actualización de cierre — 8 de diciembre de 2026 (T24).** Implementación RF-04.06 montada en demo-equipo4: relaciones dirigidas, unicidad activa por par y tipo, baja lógica, custodia de ambos extremos, etiquetas y grafo. Regresión E4 PostgreSQL 182 aprobadas (incluye pruebas de relaciones), geometría 7 aprobadas, build Vite exitoso y escenarios manuales comprobados. Concurrencia global de etiquetas y validación visual densa siguen pendientes. Rama definitiva de entrega: `demo-equipo4`; código funcional `22aa690`; contrato final `1.5.0` (`dfb9ba1`). Véase [reporte final de pruebas](../05_pruebas/04_Reporte_de_Pruebas.md). Los cortes, propuestas, incidencias y resultados anteriores que se conservan en el cuerpo son antecedentes históricos o criterios de diseño; no describen por sí solos el estado actual ni acreditan aceptación exhaustiva.


**Estado:** código candidato publicado para revisión e integración, NO desplegado. 7 de diciembre de 2026.

Base: router individual `f045e19c073dcb04cf7281df7503f6055bf5ff54`, pruebas `c1667f34ba4ed34d6cdb9b2b5cf1673292e8f0d3`, grafo `d3ca38de61f966276caccbd8595b1017cfef43bc` de la rama integracion-equipo4. Se preservan las seis operaciones propias: tipos-relacion, alta/baja de relación, grafo, asignación/retirada de etiqueta; GET /etiquetas pertenece al router compartido de evidencias y queda pendiente de política de visibilidad.

## Cambios
- Verificar autorización compartida antes de mutar; bloquear evidencias de forma ordenada y volver a comprobar estado y permisos. Rechazar escritura de etiquetas sobre evidencias inactivas.
- Conservar índice SQL aprobado; traducir conflictos de unicidad conocidos a 409, no ocultar otros fallos SQL. Una colisión concurrente en creación del nombre de etiqueta puede exigir reintento.
- Guardar mutaciones, custodia y auditoría en una transacción; revertir ante fallo. Alta y baja de relación registran ambos extremos; baja conserva antes/después y motivo limpio. Se permite limpiar una relación existente si un extremo fue dado de baja, siempre que el caso admita escritura (propuesta técnica a revisar).
- Grafo filtra ambos extremos activos del caso, orden estable, auditoría de lectura sin copiar atributos sensibles. UI descarta aristas huérfanas, maneja vacío y nodo único, mantiene navegación, permite Enter/Espacio y usa marcador SVG único.
- Se conserva versión de evidencia en operaciones de relaciones/etiquetas; el criterio interno v0.4 también conserva versión en cargas; homologación de servicios compartidos pendiente.
- Conserva formato ok/data/mensaje y rutas del OpenAPI. La normalización/validación de campos compartida continúa en los servicios de Arturo.

## Dependencias obligatorias antes de integrar

1. Juan: adaptar app.seguridad (UsuarioActual, obtener_usuario_actual, verificar_lectura, verificar_escritura) a auth_jwt de E1/E2; lectura ADMINISTRADOR global o CAPTURISTA asignado activo, escritura ADMINISTRADOR global o CAPTURISTA con rol contextual CAPTURISTA, solo ABIERTO/EN INVESTIGACION. El router excluye CONSULTOR/SERVICIO/INVESTIGADOR como roles generales, pero NO sustituye la comprobación de asignación/estatus compartida. **No conectar al backend con la antigua seguridad:** no aplica completamente los acuerdos. Coordinar bloqueo/revalidación de casos/asignaciones con las demás mutaciones para evitar carreras de autorización. No habilitar acceso delegado a estas rutas. El candidato v0.3 rechaza toda cabecera X-API-Key (incluso vacía) y contexto servicio explícito; no resuelve identificación de tokens delegados sin cabecera ni el orden de errores 401/403 de la seguridad definitiva.
2. Arturo: homologar modelos, schemas, helper obtener_evidencia, ok, registrar_movimiento/registrar_bitacora, relacion_a_dict y validacion con backend central. El router independiente conserva esas interfaces de trabajo; adaptar imports y montaje según E1, no duplicar modelos o servicios.
3. Moisés: conservar estiloTipo y contrato grafo/onAbrir del componente. Incorporar en la estructura central frontend/src/modules. No sustituye los controles de permiso de la UI.
4. Pendiente E7: consultas directas y máscaras. No otorgar acceso a CONSULTOR. Catálogo global GET /etiquetas y no inferencia por nombres pendientes. Pendiente E3: lecturas sensibles específicas; no modificar aquí.
5. Validar PostgreSQL real con índice uk_rel_activa aprobado, concurrencia (PI-08), atomicidad (PI-10), autorización (PU-31/32/33), grafo (PU-40/PA-15). Las pruebas publicadas reutilizan fixtures históricos cliente, crear, sesion_bd; Juan deberá adaptar identidad y semilla a E2, sin usar encabezados antiguos en producción.

## Verificación
Se conservan casos originales y se añaden siete escenarios de regresión (ambos extremos/realta, motivo limpio, bajas, caso ajeno, auditoría, rollback de relación y etiqueta). Los casos nuevos no certifican ejecución. La prueba PostgreSQL concurrente y la UI integrada siguen pendientes; no reemplazar el plan de pruebas por resultados supuestos.

Archivos candidatos: backend/app/routers/relaciones.py, frontend/src/components/GrafoRelaciones.jsx, tests/test_relaciones.py. No son una aplicación autónoma. No se modifican repositorios de integración, SQL, seguridad de Juan ni servicios de Arturo.

## Actualización v0.3 — 07/12/2026

- `8a16047`: grafo candidato en frontend/src/components/GrafoRelaciones.jsx, agrupación por par no dirigido y carriles separados mediante curvas Bézier, conservando dirección, flechas y accesibilidad. Se comprobó mediante ejecución aislada de la función geométrica JS: tres carriles distintos, relación única recta, dirección inversa y arista huérfana descartada. No se compiló React ni se ejecutó Playwright. Casos densos pueden seguir presentando solapamiento visual.
- `d0fae7a`: 20 funciones / 23 casos previstos con parametrización en tests/test_relaciones.py. Tres nuevas funciones: relaciones múltiples y dirección, versión vigente y orden ascendente de custodia, rollback de baja en segundo extremo. Refuerzo de rollback de etiqueta para comprobar ausencia de etiqueta huérfana y auditoría de éxito. No ejecutado pytest.
- `e33a400`: defensa adicional en las seis operaciones candidatas contra X-API-Key presente y contexto servicio explícito. No sustituye autenticación institucional ni autorización contextual. No habilitar E9/E10.
- Reutilización prevista de backend/tests/capturista/conftest.py de Juan (cliente, crear, sesion_bd), no copiarlo sin homologar Base/get_db/modelos/router montado; usa SQLite y custodia candidata usa SQL PostgreSQL. Alta de fixture deberá enviar referencia CATALOGO_LOCAL explícita. Mantener un solo conjunto de fixtures tras acuerdo. No crear conftest duplicado ni afirmar que el test candidato ya se puede importar.
- Pendientes H24-01–06/08–10: estructura definitiva, imports, seguridad común, concurrencia de caso/asignación, baja con extremo inactivo (propuesta), montaje del grafo en frontend/src/modules/capturista/components, fixtures, ejecución PostgreSQL y UI. H24-07 implementado en candidato, pendiente integración visual. H24-09 avanzado parcialmente.
- No se sustituyen los archivos montados de Juan/Moi ni se elimina ningún duplicado antes del acuerdo. Sin cambios en migración, OpenAPI, plan v0.4, repositorio central ni fork. Pruebas relacionadas: PI-08/10/20/22/23, PU-39/65, PA-15/23.


## Consolidación inicial — 07/12/2026

Acuerdo comunicado por Héctor: los cuatro integrantes adoptan la estructura propuesta por Juan Francisco: modelos y esquemas E4 en app/models_evidencias.py y app/schemas_evidencias.py, routers en app/routers, servicios con prefijo evidencias_, pruebas en backend/tests/capturista y frontend en frontend/src/modules/capturista. Reutilizar Base, get_db, modelos institucionales y autenticación central. La ubicación final de configuración y respuestas sigue pendiente. La baja lógica de relaciones activas con extremo inactivo queda aprobada, condicionada a autorización de escritura y custodia de ambos extremos. Grafo exclusivamente activo. Visibilidad de vínculos históricos en detalle humano pendiente de Arturo/Moi (A10/MO10).

Rama exclusiva `consolidacion-equipo4` creada desde `833087f1b4c4398aee14b576c21892bb3b22d487`:
- `c0f7741`: incorpora grafo v0.3 en frontend/src/modules/capturista/components/GrafoRelaciones.jsx, adapta import de tipos.js.
- `ac479fd`: adapta imports de relaciones.py a modelos/esquemas E4 y servicios prefijados; conserva app.respuestas.ok pendiente de decisión común. Los servicios nuevos deben ser aportados por sus responsables; no es todavía ejecutable.
- `af1a700`: traslada tests/test_relaciones.py a backend/tests/capturista/test_relaciones.py, usa capturista.conftest y modelos compartidos; amplía escenario de extremo inactivo con baja y custodia de ambos extremos. 20 funciones, 23 casos previstos, no ejecutados.

Pendientes: Juan debe homologar conftest (actualmente SQLite y app.capturista), crear explícitamente con CATALOGO_LOCAL, montaje, seguridad y bloqueo caso/asignación; Arturo debe aportar servicios prefijados, modelos y esquemas; Moi debe verificar grafo integrado y resolver MO01–MO11 pendientes. No borrar copias hasta comprobar equivalencias, referencias y pruebas; no recopilar a la vez árboles duplicados. PostgreSQL aislado con migraciones y pruebas de concurrencia/atomicidad pendientes. No se modifica main, fork, central, SQL ni OpenAPI. No se ejecutó pytest ni build.


## Candidato T24 v0.4 — 07/12/2026

- `8e51987`: pasa request.client.host (o None) a las cuatro mutaciones y la consulta auditada de grafo, mediante parámetro ip del servicio compartido candidato. No lee cabeceras de proxy directamente; la configuración de proxy confiable y normalización INET corresponden a infraestructura/custodia. Sin cambio de contrato público.
- `c23fd4c`: 24 funciones y 27 casos previstos (incluidas parametrizaciones anteriores). Nuevas pruebas de baja de relación con ambos extremos inactivos, propagación de IP a la interfaz de custodia y bitácora, dos altas concurrentes de relación inversa y dos asignaciones concurrentes de la misma etiqueta a una evidencia. Las dos pruebas concurrentes requieren PostgreSQL y se omiten explícitamente con SQLite; barrera de inicio de solicitudes no demuestra solapamiento efectivo de transacciones. Se amplía el snapshot de denegaciones/rollback con catálogo de etiquetas y auditorías de mutación. Una prueba envía CATALOGO_LOCAL explícito; el fixture general sigue pendiente de Juan.
- Orden conservado: autorización de caso/asignación antes de evidencias ordenadas por ID, y después fila de relación cuando corresponde. La garantía de bloqueo compartido FOR SHARE y liberación al terminar transacción depende de seguridad/get_db definitivos. No se cambian servicios ajenos.
- Pendientes: pruebas deterministas de cierre/revocación/baja concurrente con dos transacciones coordinadas, persistencia IP INET, timeout SQL de pruebas concurrentes, pruebas de etiqueta nueva compartida por distintas evidencias (política de conflicto por nombre), integración del detalle histórico A10, validación de respuestas y montaje, build y prueba visual de grafo, limpieza de duplicados. No se afirma que se ejecutó pytest, PostgreSQL o build. Servicios prefijados y fixture definitivo aún no presentes en el corte inicial de esta adecuación.


## Candidato T24 v0.5 y autoauditoría inicial — 07/12/2026

- `8fa8519`: dos funciones parametrizadas (seis casos) para PostgreSQL aislado. Primera intercalación: pausa en primera custodia, otra sesión prueba FOR UPDATE NOWAIT sobre caso/asignación/evidencia y exige SQLSTATE 55P03; después del commit se modifica la fila y se verifica denegación de una nueva alta. Segunda intercalación: pausa antes de autorización o bloqueo de evidencia, cambio externo confirmado, continuación y denegación 403/409 sin mutación E4. Cambios externos directos sobre filas desechables, no pruebas de API E3 ni de auditoría E3.
- `ba1192e`: evita joins eager en la consulta NOWAIT de Evidencia. Total 26 funciones/33 casos previstos, sin ejecución. Eventos con espera limitada; timeout de Future no cancela SQL en ejecución, fixture PG debe configurar lock_timeout/statement_timeout y conexiones independientes.
- Autoauditoría inicial del router, grafo, suite y OpenAPI v1.3.0:
  - AT24-01 (alta): dependencia de seguridad común todavía ausente. Guardia X-API-Key a nivel router puede responder 403 antes de autenticación 401; tokens delegados sin key requieren identificación institucional. No modificar hasta disponer de interfaz Juan.
  - AT24-02 (alta): bloqueo compartido de caso/asignación pendiente, verificar intercalaciones con nuevas pruebas. Las consultas de autorización deben refrescar estado.
  - AT24-03 (media): grafo consulta nodos y aristas en dos sentencias; bajo READ COMMITTED pueden observar snapshots distintos. Evaluar una consulta coherente o política de lectura acordada; no afirmar consistencia instantánea.
  - AT24-04 (media): asignación simultánea de mismo nombre global en distintas evidencias puede devolver 409 por unicidad; política global de nombres/color y visibilidad pendiente de equipo, no cambiar unilateralmente.
  - AT24-05 (media): respuesta de alta relación se serializa después de commit; revisar con Arturo datos de respuesta y expiración ORM ante cambios concurrentes. No afirmar rollback tras commit.
  - AT24-06 (media): grafo limita distribución a círculo fijo; muchos nodos/aristas pueden solaparse o quedar fuera del viewBox. Validación de aristas no exige ID único/tipo textual; preparar pruebas independientes y corrección acotada.
  - AT24-07 (alta): OpenAPI aún dice que baja de arista con extremo inactivo es propuesta pendiente; acuerdo posterior de cuatro integrantes registrado en notas, falta sincronizar descripción contractual y documentación en revisión conjunta sin alterar rutas ni migración.
  - AT24-08 (alta): fixtures todavía apuntan a app.capturista/SQLite; no confundir pruebas preparadas con resultados. No montar ambas implementaciones ni recolectar suites duplicadas.
No se cambió router, grafo, SQL, OpenAPI, main, central ni archivos de compañeros en este corte. Pendiente segunda pasada de autoauditoría, pruebas geométricas y ejecución real.


## Candidato T24 v0.6 — 07/12/2026

- `5ca3a5d` y `7d4964d`: extraen normalización, distribución y geometría a frontend/src/modules/capturista/lib/geometriaGrafo.mjs; el componente React importa las funciones puras. IDs positivos seguros, deduplicación por ID, texto no vacío, aristas válidas entre nodos existentes; distribución adaptativa y viewBox que incluye controles de curvas y centros de etiquetas con margen. No garantiza legibilidad en grafos densos ni ausencia de cruces. AT24-06 atendido parcialmente, pendiente de navegador/build.
- `62ba1a1`: frontend/tests/geometriaGrafo.test.mjs, siete comprobaciones. Ejecutadas las funciones recuperadas del repositorio y los cuerpos de las pruebas en un aislado JavaScript con aserciones equivalentes simples: 7/7 satisfactorias. No se ejecutó node --test ni React. Reproducción desde frontend: node --test tests/geometriaGrafo.test.mjs.
- `3f505a0`: AT24-03, consulta de grafo en una sentencia SQL con LEFT JOIN a subconsulta de aristas activas y destinos activos del mismo caso. Conserva nodos aislados, orden de IDs y auditoría. Snapshot único para datos del grafo, no para autorización previa. Sin cambios a contrato o SQL de migración. Pendiente de ejecución y revisión de plan SQL.
- `876ca1e`: añade regresión para nodos aislados, exclusión de otro caso y aristas históricas. Suite backend: 27 funciones, 34 casos previstos, no ejecutados. 
- AT24-01/02/04/05/07/08 siguen pendientes de servicios comunes, decisiones o pruebas. No borrar duplicados ni modificar OpenAPI sin sincronización acordada. Sin cambios a main, fork o central.


## Candidato T24 v0.7 — homologación Juan — 07/12/2026

Base de revisión: b0ad8b0f93d3ebefbc56080001b1ad19b4086066.
- e18afef: usa evidencias_respuestas.ok y usuario.ip normalizada; elimina guardia Header redundante, conserva comprobación de rol humano y servicio ausente. Seguridad común autentica antes de restringir rutas delegadas. AT24-01 parcialmente atendido; identidad vigente/revocación y delegación sin key siguen pendientes institucionales.
- 6729d72: fixture especializado entorno_pg_t24 sobre infraestructura de motor_postgres, crea BD aleatoria por escenario, aplica migraciones del compose y confirma semilla; sesiones independientes, lock_timeout 5s, statement_timeout 15s, limpieza finally. No usa savepoints compartidos para ocho casos concurrentes. Requiere servidor desechable con permisos CREATE/DROP DATABASE y acceso a postgres; no ejecutar en servidor grupal/productivo. Depende de helpers privados _migraciones_en_orden y _sembrar del conftest de Juan (coordinar estabilidad). Prueba parametrizada adicional sin JWT con API Key vacía o ficticia espera 401. 28 funciones/36 casos backend previstos, sin ejecución. Siete comprobaciones geométricas anteriores sin cambios.
- J03: FOR SHARE de Juan compatible en revisión estática con orden de locks T24. J06: incompatibilidad de conexión compartida abordada en fixture T24; pendiente ejecución. J07: alta explícita en fixture especializado, fixture ordinario sigue a cargo de Juan.
- Pendientes: servicios prefijados de Arturo y sus firmas, custodia SQLite/PG, serialización antes del commit (AT24-05), política global de etiquetas, sincronizar OpenAPI H24-05 y prueba de contrato oficial, build y aceptación. Los resultados publicados por Juan corresponden a su rama local 4f21c8c sobre central ae02a5b, no a este candidato.
No se modificaron archivos de compañeros, main, central, SQL ni OpenAPI. No se ejecutó pytest, PostgreSQL ni build.


## T24 v0.8 — 07/12/2026

Corte previo de0fbc9: Juan publicó bd_concurrencia, timeouts y referencia local por defecto; Arturo publicó modelos, esquemas y routers (pendiente auditoría). 115e5a5 sustituye el cuerpo de entorno_pg_t24 por adaptador HTTP sobre bd_concurrencia; conserva ocho variantes concurrentes y 28 funciones/36 casos previstos. Ya no depende de helpers privados de Juan ni crea otra BD por su cuenta. Nombres PID/hash y DROP previo del fixture común requieren servidor desechable. No se ejecutó suite. 4b8f0a2 sincroniza descripción H24-05 en OpenAPI v1.3.1, sin cambios de rutas/esquemas/seguridad/SQL; db793cd agrega cuatro funciones complementarias de contrato en backend/tests/capturista, lectura directa de docs oficial, montaje único y baja histórica. AT24-07 atendido documentalmente, AT24-08 parcial hasta ejecución. No se eliminaron copias antiguas ni se modificaron archivos de compañeros.


## T24 v0.9 — infraestructura y regresión contractual (07/12/2026)

Corte inicial 03794db861a42fc22a540d04449afeb86fee79de. J15: Juan publicó raiz_repo()/ruta_repo() en evidencias_catalogo.py (blob deb8cf189929891e1aae1438a0d505d65a64fb48). Busca UDINT_RAIZ_REPO, raíz host y /repo, exige migración en raíz (central); exclusivo conserva database/migrations, no es autónomo. Héctor confirmó envío de solicitud a E1 para UDINT_RAIZ_REPO=/repo y montaje de solo lectura; pendiente aprobación. Juan reporta 101 pruebas en su entorno Docker, no acreditan rama actual.

bdec9dc: test_contrato_openapi.py utiliza ruta_repo y contrato único, selecciona método HTTP, verifica descarga real y hash del contenido, detecta operaciones adicionales bajo prefijo E4 y añade prueba de exposición CORS en /health. Cinco funciones contractuales previstas, 36 casos T24 sin cambio. No se ejecutaron pytest, Docker ni validación formal OpenAPI. Se mantiene bloqueo de Arturo A13–A20 detectado en décima auditoría (51ac93d); Héctor confirmó envío del mensaje de recuperación de base 7f88eb9. No adaptar SQL/T24 a modelos incompatibles. No modificar archivos de compañeros ni central.


## T24 v0.10 — atomicidad de respuestas (07/12/2026)

Corte inicial dccaa6d: Arturo recuperó modelos, esquemas y servicios. Las firmas registrar_movimiento, registrar_bitacora y relacion_a_dict son compatibles estáticamente; archivos_evidencia.py sigue incompatible (A21), no se cambia código ajeno. a07f750: las altas de relación y etiqueta preparan ok() (incluye jsonable_encoder) dentro de _mutacion tras flush, antes de commit; se elimina refresh posterior de relación y acceso ORM posterior de etiqueta. fullmatch para nombre de etiqueta. AT24-05 atendido para construcción de respuesta, no garantiza entrega HTTP ni elimina fallos posteriores de transporte. 9d42df0: regresión parametrizada de fallo de serialización/ok, verifica snapshot de relaciones, asignaciones, catálogo, custodia y bitácora sin cambios, y reintento 201. 29 funciones/38 casos backend previstos, cinco funciones contractuales y siete comprobaciones geométricas previas; sin nueva ejecución. AT24-04 política de etiqueta global pendiente de acuerdo, AT24-01 identidad institucional pendiente, AT24-02/03/06/08 requieren ejecución integrada, AT24-07 descripción contractual sincronizada; validación formal OpenAPI pendiente. No se modificó SQL, contrato, central ni archivos de compañeros.


## T24 v0.11 — cierre documental individual (08/12/2026)

**Responsable:** Héctor Josué Gómez Salazar, Analista y Diseñador. **Corte revisado:** `83a6be112b480d695d78ffc0c561abe4e264aa57`. Propuesta de cierre para revisión conjunta, no aprobación docente ni cierre funcional integral. El código E4 no se incorporará al central por cierre de recepción de código comunicado por el equipo; permanece en la rama exclusiva. Se recomienda conservar la implementación para demostración y no modificar unilateralmente políticas pendientes. Este apartado no altera los antecedentes anteriores; sus estados históricos deben leerse con su fecha.

### Inventario y trazabilidad

| Componente | Blob al corte | Aportación |
| --- | --- | --- |
| [relaciones.py](../../backend/app/routers/relaciones.py) | 4e396801014ba87ffbb9c9387f38d689df91927f | Seis operaciones, autorización, bloqueo, transacciones, relaciones, etiquetas y grafo. |
| [GrafoRelaciones.jsx](../../frontend/src/modules/capturista/components/GrafoRelaciones.jsx) | 8b27fa014bf2fedac5295e3722d4ddb10cfac73f | SVG, navegación por nodos, teclado y estado vacío. |
| [geometriaGrafo.mjs](../../frontend/src/modules/capturista/lib/geometriaGrafo.mjs) | a5bb458f95f0f89ef22018a2ad35ed6604de71a8 | Normalización, recorrido en anchura, distribución elíptica adaptativa y carriles de curvas. |
| [test_relaciones.py](../../backend/tests/capturista/test_relaciones.py) | db789d8a9fe4efdf222a521c26fb26ae77f5663d | 29 funciones, 38 casos previstos con parametrizaciones; ocho variantes requieren PG. |
| [geometriaGrafo.test.mjs](../../frontend/tests/geometriaGrafo.test.mjs) | 94e83b14105ebb95c2e6344065d0172fe9d35dab | Siete comprobaciones geométricas, no aceptación UI. |
| [test_contrato_openapi.py](../../backend/tests/capturista/test_contrato_openapi.py) | f6a41ff98afe099344c37aa5cd559e5a9201cf1f | Cinco funciones contractuales; adaptación posterior de montaje coordinada con Juan. |
| [casos_asignados.py](../../backend/app/routers/casos_asignados.py) | b427110fe33952d2482c865fd8c64b73a29100bb | GET /etiquetas, aportación Juan H24-06.2; no atribuirla exclusivamente a Héctor. |

Trazabilidad: RF-04.06, RNF-04.01/03/07, MD-03/04, PU-24/25/26/32/40/48/65, PI-08/10/22/23 y PA-15/23. Consultar [requerimientos v0.5](../02_requerimientos/06_Requerimientos_e_Historias_de_Usuario.md), [modelo v0.5](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia_v0.5.md), [plan v0.5](../05_pruebas/plan_de_pruebas_v0.5.md) y [OpenAPI objetivo v1.4.0](openapi_eq04_v1.4.0.json). No equiparar IDs de plan y ejecuciones pytest.

### Diseño defendible

- Autorización humana compartida y rechazo delegado. Caso/asignación se comprueban antes de bloquear evidencias ordenadas por ID; se revalidan estado y permisos. La fila de relación se bloquea al darla de baja. La protección depende de la misma sesión/transacción y servicios compartidos, no de un mutex de Python.
- El índice SQL parcial uk_rel_activa usa LEAST/GREATEST y tipo_relacion: conserva dirección original, impide duplicado activo inverso del mismo tipo, permite tipos distintos y realta tras baja. Autorrelación y pertenencia a otro caso son rechazadas. No sustituye autorización ni estado.
- _mutacion confirma o revierte relación/etiqueta, custodia y bitácora. Solo conflictos conocidos de unicidad se traducen a 409. Las altas preparan la respuesta antes del commit; no garantiza entrega HTTP ni reversión tras commit. Las bajas de relación registran ambos extremos; las etiquetas solo la evidencia asociada. No incrementan version de evidencia por sí mismas.
- H24-05: baja histórica de arista activa con extremos del mismo caso, incluso inactivos, bajo autorización y motivo; creación exige ambos activos. Grafo excluye aristas históricas y conserva nodos activos aislados. Una sentencia SQL para nodos/aristas comparte snapshot, no garantiza snapshot de autorización previa.
- Grafo React normaliza IDs y etiquetas, descarta duplicados/huérfanas, ordena por grado y recorrido en anchura, distribuye nodos y separa carriles por par no dirigido con flechas dirigidas; expande viewBox. No garantiza ausencia de cruces/solapamientos ni legibilidad de grafos densos. El click y Enter/Espacio invocan onAbrir; falta acreditar integración visual.
- H24-06.2: catálogo admin global; demás usuarios compatibles con asignaciones activas ven etiquetas de evidencias activas de casos autorizados; respuesta solo ID/nombre/color. No garantiza ausencia de inferencia por colisión global.

### Autoauditoría final

| ID | Estado al corte |
| --- | --- |
| AT24-01 | Seguridad compartida y rechazo delegado presentes; pruebas de aislamiento reportadas, autenticación institucional real no acreditada en esta revisión. |
| AT24-02 | Bloqueos de autorización/evidencias implementados; ocho variantes PG de concurrencia reportadas satisfactorias para T24. No generalizar a otros routers. |
| AT24-03 | Consulta única del grafo presente; no certifica consistencia de autorización concurrente. |
| AT24-04 | Pendiente H24-06 integral: carrera SELECT/INSERT de etiqueta global nueva entre evidencias distintas. |
| AT24-05 | Respuesta de altas construida dentro de _mutacion; regresión de construcción de respuesta presente; no garantizar transporte ni otras operaciones. |
| AT24-06 | Geometría y siete pruebas presentes; aceptación navegador y legibilidad densa pendientes. |
| AT24-07 | H24-05 sincronizado con v1.3.1 y conservado en objetivo v1.4.0; detalle histórico humano depende de otros componentes. |
| AT24-08 | Fixtures compartidos y suite PG reportada; SHA exacto del entorno probado pendiente. |

### H24-06 integral: propuesta no aprobada

El código actual consulta nombre normalizado y crea si falta. Dos transacciones sobre evidencias distintas pueden observar ausencia y competir por UNIQUE(nombre); una recibe 409 y revierte su asociación. No es corrupción de catálogo, pero puede impedir una asociación válida hasta reintento. Se propone INSERT ... ON CONFLICT (nombre) DO NOTHING y recuperar la fila en la misma transacción, sin sobrescribir color inicial; conservar PK compuesta y 409 para asociación duplicada. Probar dos evidencias distintas (ambas 201, un catálogo, dos asociaciones), misma evidencia (201/409), rollback y color divergente. Antes de implementar, resolver expresamente riesgo residual de inferencia entre casos por nombre conocido, ID o color. No se modifica la política ni se introducen pruebas positivas de un acuerdo no cerrado.

### Evidencia y demostración

Juan reportó para su copia integrada (central 0e37578 + ZIP E4 07/12 23:09 y ajustes, SHA E4 exacto no acreditado): T24 PG 38/38; SQLite 30 aprobadas y ocho omitidas; geometría Node 7/7. Suite E4 PG 162 aprobadas/1 fallida; SQLite 150/1/12 omitidas; backend completo 207/1/24 omitidas. Suites superpuestas. Contrato probado v1.3.1: ausencia de referencia_plantilla en GET /tipos-entidad; las comprobaciones posteriores de esa función no se ejecutan. No atribuir a v1.4.0 ni al HEAD actual. Esbuild reportado, no prueba Vite/Playwright.

Demostración propuesta, no ejecutada: caso ficticio abierto con usuario autorizado; crear PERSONA, CORREO y DOMINIO y un nodo aislado; vincular dos pares, verificar rechazo inverso duplicado, asignar y retirar etiqueta, abrir nodo del grafo, consultar custodia de ambos extremos, dar de baja relación con motivo y comprobar grafo activo. Mostrar lectura INVESTIGADOR contextual sin escritura si ambiente permite. Usar datos ficticios, BD/almacén desechables y JWT institucional si disponible; no habilitar delegación. Comandos previstos desde backend: `pytest tests/capturista/test_relaciones.py -v` con configuración PG aislada según fixture; desde frontend: `node --test tests/geometriaGrafo.test.mjs`. Confirmar variables, dependencias y baseline antes de ejecutar; no borrar volúmenes compartidos.

**Límite:** revisión estática de router, grafo, pruebas y catálogo de etiquetas; resultados históricos de Juan no reproducidos ni ZIP reabierto en esta revisión. No se modificó código, SQL, pruebas, OpenAPI, main ni central. No se ejecutó pytest, Node, PostgreSQL o navegador. La propuesta de dejar H24-06 como trabajo futuro requiere revisión conjunta; no implica renuncia al RF-04.06.
