# Plan de Pruebas y Diseño de Casos de Prueba

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar    
**Actividad del cronograma:** Tarea 18  
**Versión:** 0.2 — 6 de diciembre de 2026  
**Estado:** diseño actualizado, no ejecutado contra la integración central.

---

## 1. Objetivo y alcance

El presente plan establece la estrategia, el ambiente, los criterios de calidad y el catálogo completo de casos de prueba para verificar y validar el **Módulo Capturista: casos asignados y evidencia** (implementación independiente como referencia histórica; objetivo: backend y frontend integrados de UDINT).

### 1.1 Elementos bajo prueba
- **Backend (Python + FastAPI + SQLAlchemy):** Endpoints bajo `/api/v1/capturista/...`, validación de los 12 tipos de entidad OSINT, seguridad JWT/RBAC, carga y verificación de archivos con hash SHA-256, cadena de custodia inmutable, relaciones entre entidades, etiquetas, búsqueda paginada y resumen E3, consulta directa de tablas E8 y consultas delegadas E9.
- **Base de datos (PostgreSQL 16):** Migración `V202611250401__eq04_capturista_evidencias.sql` ejecutada sobre las 5 migraciones comunes del repositorio, incluyendo tablas `cap_*`, restricciones `CHECK`, llaves foráneas `ON DELETE RESTRICT` y triggers de inmutabilidad.
- **Frontend (React + Vite + Tailwind CSS):** Pantallas *Casos asignados* y *Detalle de caso*, formularios dinámicos, panel de evidencia, verificación visual de SHA-256, cadena de custodia, grafo de relaciones y responsividad móvil.

### 1.2 Dependencias y exclusiones de esta iteración
- E1: autenticación provisional disponible para pruebas controladas; no equivale a autenticación definitiva de E2.
- E2: emisión, revocación, rol vigente y credenciales definitivas pendientes de integración. No acreditar seguridad final con simulaciones.
- E5: probar transformación y fallback mediante fixtures de las siete plantillas; consumo real, campos extendidos y ALIAS sin plataforma pendientes de cierre.
- E7: probar denegación directa por defecto; escenarios de acceso positivo condicionados al acuerdo de permisos y máscaras.
- E9: probar doble credencial y autorización del usuario; identificación inequívoca de llamadas delegadas en rutas compartidas pendiente. E10 pospuesto; E6/E11 sin integración directa acordada.

---

## 2. Estrategia y niveles de prueba

| Nivel | Herramientas | Objetivo principal | Meta de aprobación |
| :--- | :--- | :--- | :--- |
| **Pruebas Unitarias (`PU`)** | `pytest`, `TestClient` (FastAPI), SQLite en memoria cuando sea compatible, `coverage.py` | Verificar lógica de negocio, validaciones Pydantic, seguridad RBAC, SHA-256, custodia, relaciones, etiquetas, búsqueda y adaptadores de forma aislada y rápida. | 100 % de casos aprobados; cobertura de sentencias $\ge 80\%$. |
| **Pruebas de Integración BD (`PI`)** | PostgreSQL 16, `psql`, migraciones oficiales | Validar la compatibilidad con el esquema central, idempotencia de migraciones, triggers de no borrado físico y solo inserción, y consultas agregadas reales. | 100 % de verificaciones según resultado esperado, incluidas excepciones SQL deliberadas. |
| **Pruebas de Aceptación UI (`PA`)** | Playwright sobre React + FastAPI + PostgreSQL | Validar los flujos completos desde la perspectiva del Capturista, Administrador e Investigador contextual, mensajes de error en formularios, verificación visual y diseño responsivo. | 100 % de escenarios aprobados sin errores inesperados en consola. |

---

## 3. Ambiente y protección de datos de prueba

### 3.1 Entorno de ejecución
- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2, `pytest`, `pytest-cov`, `httpx`.
- **Base de datos:** SQLite en memoria (para pruebas unitarias aisladas) y PostgreSQL 16 en una BD desechable de pruebas, separada de la compartida real, para integración y aceptación. Usar EVIDENCIAS_DIR temporal y credenciales ficticias. Aplicar migraciones centrales vigentes en orden de dependencias; no borrar volúmenes compartidos.
- **Frontend:** Node.js + Vite (`http://localhost:5173`) apuntando al backend (`http://localhost:8000`).

### 3.2 Política de datos de prueba
Queda estrictamente prohibido utilizar datos personales reales. Todos los conjuntos de prueba emplean exclusivamente:
- **Personas y organizaciones ficticias** del caso común.
- **Dominios reservados** con terminación `.example` (RFC 2606).
- **Direcciones IP de documentación** (RFC 5737, p. ej. `192.0.2.0/24`, `198.51.100.0/24`).
- **Escenario base unitario:** casos ficticios 0001/0002 asignados al capturista 2, 0003 asignado a otro, 0004 cerrado asignado al capturista 2; agregar 0005 EN PAUSA, 0006 con asignación INVESTIGADOR únicamente y 0007 con asignación inactiva. Crear usuarios válidos conforme a usuarios/roles de E2, incluido administrador sin asignación y un directorio temporal aislado para archivos adjuntos.

---

## 4. Criterios de entrada, salida y suspensión

- **Criterios de entrada:** Migración `V202611250401` lista, contrato `openapi_eq04.json` actualizado, código formateado con `black`/`ruff` sin errores de sintaxis y ambiente local configurado con `.env`.
- **Criterios de salida:** aprobar todos los casos aplicables PU-01 a PU-48, PI-01 a PI-15 y PA-01 a PA-16; cobertura de sentencias >=80 % como meta original, cero defectos críticos o de seguridad abiertos. No contar casos bloqueados como aprobados ni reducir el denominador sin justificación. La liberación final exige pruebas de autenticación real, contrato y entorno integrado; las pruebas de integraciones pospuestas solo salen de alcance por acuerdo documentado.
- **Criterios de suspensión:** Fallo en migraciones compartidas, pérdida de trazabilidad, exposición de datos, autenticación insegura o vulneración de integridad; suspender escenarios afectados, registrar defecto y retomar tras corrección.

---

## 5. Diseño de Casos de Prueba Unitarias/API (`PU-01` a `PU-48`)

La suite histórica independiente se organizaba dentro de `modulo_4/modulo_capturista/tests/` (`test_seguridad.py`, `test_casos_asignados.py`, `test_evidencias.py`, `test_validacion.py`, `test_archivos.py`, `test_relaciones.py`, `test_plantillas.py` y `test_integracion.py`), con 30 escenarios originales. La cifra histórica de 75 ejecuciones parametrizadas no constituye resultado de v0.2. Los nuevos casos se incorporarán a las suites integradas; se distingue escenario de ejecución parametrizada.

### 5.1 Seguridad, autenticación y control de acceso (`RNF`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-01** | RNF | Petición sin sesión | Llamada sin Authorization con JWT_AUTH_ENABLED=true. | HTTP `401` con detail; sin identidad por defecto. |
| **PU-02** | RNF | Validación de JWT | Token JWT HS256 válido, token con firma alterada y token expirado (JWT_AUTH_ENABLED=true, emisor provisional de pruebas; repetir con E2). | Acepta el válido (`200`); rechaza los otros dos con HTTP `401`. |
| **PU-03** | RNF | Rol desconocido | Dependencia simulada con rol no reconocido; solo en modo dev controlado X-Dev-Rol. | HTTP `403 Forbidden`. |
| **PU-11** | RNF | Sanitización XSS en campos de texto | Entrada con etiquetas `<script>` e `<img onerror=...>` en atributos o notas. | Se almacena limpio sin etiquetas HTML ejecutables. |
| **PU-12** | RNF | Restricción de escritura por rol y asignación | Capturista no asignado al caso y CAPTURISTA con asignación contextual INVESTIGADOR únicamente intentan registrar evidencia. | HTTP `403 Forbidden` en ambos casos. |
| **PU-13** | RNF | Bloqueo de escritura en caso cerrado o en pausa | Capturista asignado y administrador intentan registrar o modificar evidencia en CERRADO y EN PAUSA. | HTTP `409 Conflict`. |
| **PU-19** | RNF | Prevención de *Path Traversal* en archivos | Carga de archivo con nombre malicioso `../../etc/notas.txt`. | Nombre sanitizado a `notas.txt` guardado bajo EVIDENCIAS_DIR temporal, sin escape de directorio. |
| **PU-30** | RNF | Auditoría y envoltorio estándar de API | Operaciones de alta y consulta de evidencia. | Inserta eventos de alta y consulta con acciones homologadas en `bitacora_auditoria` con `modulo = 'CAPTURISTA'`; éxitos siguen `{"ok", "data", "mensaje"}` y errores `detail`. |

### 5.2 Casos asignados (`RF-04.01`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-04** | RF-04.01 | Aislamiento de casos asignados | `GET /casos-asignados` como capturista 2 (tiene 0001, 0002 y 0004; 0003 es de otro usuario). | Devuelve únicamente 0001, 0002 y 0004; nunca expone el caso 0003. |
| **PU-05** | RF-04.01 | Conteo de evidencias y última actualización | Captura de una nueva evidencia seguida de `GET /casos-asignados`. | Incrementa `total_evidencias` y actualiza `ultima_actualizacion` con la marca temporal más reciente. |
| **PU-06** | RF-04.01 | Filtrado por estatus y búsqueda de texto | Parámetros `estatus` y `q` (folio o título) en `GET /casos-asignados`. | Devuelve únicamente los casos asignados que coinciden con ambos filtros. |

### 5.3 Captura de los 12 tipos de entidad y metadatos (`RF-04.02`, `RF-04.03`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-07** | RF-04.02 | Alta parametrizada de los 12 tipos de entidad | `POST /casos/{id}/evidencias` con carga válida para cada una de las 12 claves (`PERSONA` a `DOCUMENTO`). | HTTP `201 Created` y extracción correcta de `valor_principal` en los 12 casos. |
| **PU-08** | RF-04.02 | Rechazo de 10 entradas inválidas | Correo mal formado, IP inválida, dominio inválido, teléfono inválido, URL `javascript:`, opción inexistente, campo obligatorio faltante, campo inventado, número y fecha mal formados. | HTTP `422 Unprocessable Entity` indicando el campo y el motivo específico. |
| **PU-09** | RF-04.03 | Registro obligatorio de procedencia | Alta con `fuente`, `herramienta` y `fecha_obtencion`. | Almacena metadatos y asigna id_capturista desde identidad autenticada; rechaza campos externos de autoría según contrato. |
| **PU-10** | RF-04.03 | Rechazo de fecha de obtención futura | `fecha_obtencion` posterior a la fecha actual del servidor. | HTTP `422 Unprocessable Entity`. |

### 5.4 Archivos adjuntos e integridad SHA-256 (`RF-04.04`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-14** | RF-04.04 | Carga válida de imagen PNG | `POST /evidencias/{id}/archivos` con PNG legítimo. | HTTP `201`; `hash_sha256` coincide exactamente con `hashlib.sha256`, tamaño y `tipo_mime` correctos. |
| **PU-15** | RF-04.04 | Control de acceso en descarga de archivos | `GET /archivos/{id}/descarga` sin sesión, como otro capturista y como capturista autorizado. | HTTP `401`, `403` y `200` respectivamente; el `200` entrega el binario íntegro con header `X-Hash-SHA256`. |
| **PU-16** | RF-04.04 | Detección de alteración de archivo en disco | Modificación directa de bytes del archivo en almacenamiento seguida de verificación y descarga. | `/verificacion` retorna `integro: false`; `/descarga` se bloquea con HTTP `409`; registra ambos eventos en `cap_cadena_custodia`. |
| **PU-17** | RF-04.04 | Rechazo de tipos MIME y firmas falsas | Carga de `.exe`, PDF con cabecera falsa y PDF enviado a una evidencia tipo `IMAGEN`. | HTTP `415 Unsupported Media Type` en los tres casos. |
| **PU-18** | RF-04.04 | Límites de tamaño de archivo | Archivo que supera el límite configurado y archivo de 0 bytes. | HTTP `413` (sin dejar archivos parciales en disco) y HTTP `422` para archivo vacío. |

### 5.5 Cadena de custodia sin borrado físico (`RF-04.05`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-20** | RF-04.05 | Generación automática de custodia al alta | Creación de una evidencia nueva y consulta a `GET /evidencias/{id}/custodia`. | Existe movimiento `ALTA` con `version = 1`, `datos_nuevos` completos e `id_usuario`. |
| **PU-21** | RF-04.05 | Modificación versionada con motivo | `PUT /evidencias/{id}` cambiando herramienta de `"Holehe"` a `"theHarvester"` con motivo válido. | Incrementa a `version = 2`; custodia guarda `datos_anteriores` y `datos_nuevos` exactos. |
| **PU-22** | RF-04.05 | Rechazo de modificación sin motivo o sin cambios | `PUT` omitiendo `motivo` y `PUT` enviando valores idénticos a los actuales. | HTTP `422` (sin motivo) y HTTP `400` (sin cambios). |
| **PU-23** | RF-04.05 | Baja lógica y prohibición de DELETE físico | `PATCH /evidencias/{id}/baja` con motivo; intento de `DELETE /evidencias/{id}` e intento de editar la evidencia dada de baja. | Baja conservada (visible con `incluir_bajas=true`); `DELETE` devuelve HTTP `405`; edición posterior rechazada. |

### 5.6 Relaciones, etiquetas, búsqueda, plantillas e integración (`RF-04.06` a `RF-04.08`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-24** | RF-04.06 | Creación de cadena de relaciones y grafo | Relaciones `Persona → Correo → Dominio` dentro del mismo caso y consulta a `GET /casos/{id}/grafo`. | Relaciones con dirección (`SALIENTE`/`ENTRANTE`); grafo retorna 3 nodos y 2 aristas. |
| **PU-25** | RF-04.06 | Reglas de integridad de relaciones | Relación duplicada, inversa duplicada, autorrelación, tipo inválido y destino de otro caso. | HTTP `409`, `409`, `422`, `422` y `422` respectivamente. |
| **PU-26** | RF-04.06 | Gestión completa de etiquetas | Asignar etiqueta, reasignar duplicada, filtrar por etiqueta y retirar etiqueta. | HTTP `201`, `409`, filtrado exacto y movimiento `QUITAR_ETIQUETA` en custodia (sin borrar evidencia). |
| **PU-27** | RF-04.07 | Búsqueda avanzada, comodines y paginación | Búsqueda por texto libre (incluyendo `JSONB`), tipo, fechas, comodín `%` literal y `page`/`limit`. | Resultados exactos; el carácter `%` se escapa y no devuelve toda la tabla. |
| **PU-28** | RF-04.08 | Adaptador de plantillas del Equipo 5 | Simulación de `PLANTILLAS_URL` respondiendo esquema personalizado y simulación de caída/timeout. | Normaliza solo campos compatibles conforme al catálogo v0.2; fallback local si falta, falla o es incompatible. |
| **PU-29** | Integración | Resumen E3 y estadísticas propias | `GET /casos/{id}/resumen` y `GET /estadisticas` con distintos roles. | Cumple estructura E3; estadísticas solo ADMINISTRADOR según propuesta conservadora (confirmación interna pendiente). E8 consulta SQL, no requiere este endpoint. |

### 5.7 Escenarios adicionales de la adecuación v0.2

| ID | Req. | Escenario | Datos / procedimiento | Resultado esperado | Clase |
| --- | --- | --- | --- | --- | --- |
| PU-31 | RF-04.01 / HU-07 | Administrador sin asignación | GET casos-asignados y alta/edición/baja en caso ABIERTO/EN INVESTIGACION | Acceso global; roles_en_caso=[], fecha_asignacion=null si no asignado; actor real en custodia. | D |
| PU-32 | RNF-04.01 | Matriz de escrituras por rol/estado | Parametrizar las 8 operaciones de escritura (alta, edición, baja, carga, relación, baja relación, asignar y retirar etiqueta), roles y cuatro estatus | 403 por falta de autorización; 409 para actor autorizado en EN PAUSA/CERRADO; éxito solo autorizado en estados de escritura; sin mutación en rechazo. | D |
| PU-33 | RF-04.01 | Asignación revocada | Desactivar asignación y consultar/editar con mismo usuario | No acceso al caso; 403 y sin fuga de datos. | D |
| PU-34 | RF-04.02 / HU-10 | Identificador de tipo | Omitir ambos selectores; enviar tipo inactivo o id y clave discordantes | 422; no crea evidencia. | D |
| PU-35 | RF-04.08 / CAT-02 | Mapeo de plantillas | Fixtures 7 plantillas; verificar 9 claves compatibles y 3 locales | Campos principales correctos; contexto y vínculos separados; no importar campos excluidos. | D |
| PU-36 | RF-04.08 / CAT-04 | Atributos múltiples y equivalencias | Arreglo válido, elemento inválido, escalar previo, lista/seleccion y booleano | Validar elemento por elemento; preservar datos existentes; no serializar arreglos a texto. Equivalencias exactas pendientes de cierre E5. | C |
| PU-37 | RF-04.02 / CAT-03 | ALIAS y perfil | Plataforma conocida, desconocida, URL perfil y X (Twitter) | Compuesto plataforma:usuario cuando conocida, URL principal para perfil; resultado de plataforma desconocida/opciones sujeto a acuerdo. | C |
| PU-38 | RF-04.04 / CAT-07 | Adjunto obligatorio y archivo ausente | IMAGEN/DOCUMENTO sin archivo; subir válido; simular pérdida del binario | pendiente_archivo true antes de carga y false tras válida; ausencia produce 410 en verificación/descarga. | D |
| PU-39 | RF-04.05 | Versión al cargar archivo | Registrar alta, carga, modificación y baja | Siempre registrar CARGA_ARCHIVO; secuencia exacta de versión pendiente de decisión interna; edición y baja incrementan. | C |
| PU-40 | RF-04.06 | Baja relación y grafo activo | Dar de baja arista; desactivar un extremo; consultar grafo | No mostrar aristas inactivas ni extremos dados de baja; registrar custodia de ambos extremos en baja de relación. | D |
| PU-41 | RF-04.07 | Paginación y límites | page=0, limit=101, desde>hasta, filtros combinados e incluir_bajas | 422 límites/rango inválidos; 20 por defecto y máximo 100; exclusión de bajas por defecto. Zona horaria de límite diario por definir. | D |
| PU-42 | HU-09 / RNF-04.01 | Consulta E9 autorizada | JWT de usuario asignado + clave activa evidencias:leer; lista true/false y detalle | 200; true añade atributos y notas; false conserva resumen; no binarios ni clave_almacenamiento. | P |
| PU-43 | HU-09 / RNF-04.01 | Credenciales E9 inválidas | Clave sola, JWT inválido, clave inválida/expirada, alcance incorrecto, usuario sin caso | Denegar 401/403 según causa y dependencia; nunca fallback a JWT si clave presentada inválida; sin contenido. Falta de clave con true: rechazo propuesto, pendiente de confirmar. | P/C |
| PU-44 | HU-09 / RNF-04.01 | Delegación y autenticación definitiva | Repetir doble credencial con E2; llamada delegada sin clave identificada; revocación o cambio de rol | Denegar sesión revocada/inactiva, rol sin permiso o delegación identificada sin clave. No afirmar que JWT humano y delegado sean distinguibles sin mecanismo acordado. | C |
| PU-45 | RF-04.01 / RNF-04.01 | Lecturas pendientes de INVESTIGADOR y E7 | INVESTIGADOR intenta custodia/verificación/descarga; CONSULTOR consulta API directa | Denegación por defecto mientras no exista acuerdo; casos positivos y máscara condicionados a definición. | D/C |
| PU-46 | RNF-04.04 / RNF-04.07 | Esquema de respuesta | Validar éxito, errores 401/403/404/409/422, descarga binaria, JSON OpenAPI y /health central | Éxito envelope, error detail textual/arreglo, archivo binario con hash; rutas y esquemas coherentes; health central no duplicado. | D |
| PU-47 | RNF-04.01 / RNF-04.03 | No escribir con API Key | Intentar mutación con solo clave y con JWT+clave en contexto delegado | Denegar; no modificar datos ni registrar éxito; auditoría de rechazo según política. | P |
| PU-48 | RF-04.06 / RF-04.07 | Etiquetas y no inferencia | Consultar catálogo, filtros, grafos y totales de otro caso | Sin asociaciones, conteos ni datos ajenos; visibilidad del nombre de etiqueta global sujeta a decisión interna. | D/C |

---

## 6. Diseño de Casos de Prueba de Integración con PostgreSQL (`PI-01` a `PI-15`)

Se ejecutan sobre una instancia limpia de **PostgreSQL 16** (BD de pruebas desechable) aplicando en orden las migraciones comunes vigentes (`V202611160001` a `V202611160005`) y `V202611250401__eq04_capturista_evidencias.sql`.

| ID | Verificación de integración | Procedimiento | Criterio de aprobación |
| :--- | :--- | :--- | :--- |
| **PI-01** | Ejecución encadenada de migraciones | Aplicar las 5 migraciones comunes + `V202611250401` desde cero. | Creación completa de tablas, índices, FKs y triggers sin errores. |
| **PI-02** | Idempotencia de la migración Eq. 4 | Ejecutar `V202611250401` una segunda vez sobre la misma BD. | Finaliza sin errores ni duplicación de registros en `cap_tipos_entidad`. |
| **PI-03** | Semilla del catálogo OSINT | Consultar `SELECT COUNT(*) FROM cap_tipos_entidad WHERE activo`. | Retorna exactamente los 12 tipos de entidad con sus esquemas `JSONB`. |
| **PI-04** | Flujo transaccional vía API sobre PostgreSQL | Cargar 10 evidencias, 1 archivo, 7 relaciones, 4 etiquetas y 1 modificación usando la API real. | Persistencia correcta y generación sincronizada de registros en `cap_cadena_custodia` y `bitacora_auditoria`. |
| **PI-05** | Trigger de no borrado físico en `evidencias` | Ejecutar `DELETE FROM evidencias WHERE id_evidencia = 1;` directo en SQL. | PostgreSQL rechaza la operación con excepción *"La evidencia no se borra físicamente"*. |
| **PI-06** | Trigger de solo inserción en `cap_cadena_custodia` | Ejecutar `UPDATE cap_cadena_custodia SET motivo = 'alterado';` directo en SQL. | PostgreSQL rechaza la operación con excepción de tabla de solo inserción. |
| **PI-07** | Consultas agregadas de integración en PostgreSQL | Invocar resumen E3 y estadísticas administrativas contra PostgreSQL; comprobar consultas E8 de tablas activas sin vistas adicionales. | Conteos exactos, sin sobreconteo de archivos/relaciones; excluir evidencias y adjuntos inactivos; sin errores SQL. |

### 6.1 Escenarios adicionales

| ID | Verificación | Procedimiento | Criterio | Clase |
| --- | --- | --- | --- | --- |
| PI-08 | Unicidad SQL simétrica | Insertar A→B y B→A del mismo tipo; otro tipo; baja y nueva relación; dos transacciones concurrentes | Duplicado activo rechazado, otro tipo y realta tras baja permitidos. API traduce conflicto a 409. | D |
| PI-09 | Custodia y auditoría inmutables | UPDATE/DELETE de filas existentes de ambas tablas con savepoints en BD aislada; revisar privilegio TRUNCATE | Rechazo por triggers; usuario de aplicación no dispone de privilegios destructivos. No ejecutar sobre BD compartida. | D |
| PI-10 | Atomicidad de cambios y archivos | Inducir fallo de inserción de custodia o auditoría tras mutación y fallo de BD durante carga | Rollback de cambios; limpieza/compensación de binarios y temporales; sin éxito falso. | D |
| PI-11 | Homologación ORM y dependencias | Arrancar backend con siete modelos propios y tablas compartidas reales; comprobar FK, tipos, usuarios semilla válidos | Sin tablas duplicadas ni creación local de tablas ajenas; migración aprobada idéntica; integración con Base/get_db. | D |
| PI-12 | Resumen y reportes E3/E8 | Caso vacío y caso con varios archivos/relaciones, bajas y dos usuarios | Resumen con ceros/null/arreglos vacíos; conteos por tipo y usuario exactos; E8 consume tablas activas directamente. | D |
| PI-13 | Autenticación y RAG E9 | API en entorno compartido de prueba con E1 provisional, luego E2; repetir PU-42 a PU-44/47 | Sin filtración entre casos, clave sola no autoriza, revocación/cambio rol en E2. Prueba final condicionada. | P/C |
| PI-14 | E5 y compatibilidad | Consumir plantillas reales cuando disponibles; probar caída, campos múltiples y lectura de evidencia anterior | Mapeo y fallback consistentes; no pérdida de datos. Consumo real y equivalencias pendientes. | C |
| PI-15 | E7 permisos efectivos | Tras acuerdo, probar vigencia, campos visibles, máscara y acceso a caso ajeno mediante API; probar filtros y totales | Solo alcance permitido, sin fuga por grafo, detalle, archivo o agregados; si se excluye API, documentar acuerdo y probar denegación. | C |

---

## 7. Diseño de Casos de Prueba de Aceptación de Interfaz (`PA-01` a `PA-16`)

Automatización prevista con **Playwright** sobre el navegador contra el frontend React y el backend conectado a PostgreSQL.

| ID | Escenario de usuario | Pasos principales | Criterio de aceptación |
| :--- | :--- | :--- | :--- |
| **PA-01** | Ingreso como Capturista | Abrir vista principal del módulo con sesión de Capturista. | Muestra sus casos asignados con estatus, prioridad, conteo de evidencias y última actualización. |
| **PA-02** | Apertura de detalle de caso | Seleccionar un caso de la lista. | Despliega tabla de evidencia con tipo, fuente, herramienta, fecha, etiquetas e indicador de archivos. |
| **PA-03** | Consulta de detalle y navegación por relaciones | Abrir detalle de una entidad `PERSONA` con vínculos. | Muestra atributos, procedencia, etiquetas y relaciones navegables hacia las entidades destino. |
| **PA-04** | Verificación visual de integridad SHA-256 | Abrir archivo adjunto y pulsar botón de verificación. | Muestra hash SHA-256 completo en fuente monoespaciada (`font-mono`) y distintivo *"Íntegro"*. |
| **PA-05** | Revisión de cadena de custodia | Consultar pestaña de custodia de un teléfono modificado. | Lista la modificación con su motivo y el detalle del cambio (antes y después). |
| **PA-06** | Alta interactiva de nueva evidencia | Pulsar *Nueva evidencia*, elegir `CORREO`, completar formulario dinámico y guardar. | Muestra notificación de éxito y la evidencia aparece inmediatamente en el listado. |
| **PA-07** | Búsqueda libre en el caso | Escribir `"boletos"` en la barra de búsqueda del caso. | Filtra evidencias coincidiendo por valor principal, fuente y atributos internos. |
| **PA-08** | Retroalimentación de validación en formulario | Intentar registrar una `IP` con valor `999.10.10.10`. | La interfaz muestra el error de campo a partir de detail y no persiste el registro. |
| **PA-09** | Vista de solo lectura para Investigador | Autenticar CAPTURISTA con asignación contextual INVESTIGADOR únicamente y abrir caso asignado. | Muestra aviso de solo lectura y oculta botones de captura, edición y baja. |
| **PA-10** | Adaptabilidad móvil (390 px) | Redimensionar viewport a `390px` de ancho. | La lista de casos y paneles se adaptan sin desbordamiento horizontal. |

### 7.1 Escenarios adicionales

| ID | Escenario | Pasos | Criterio de aceptación | Clase |
| --- | --- | --- | --- | --- |
| PA-11 | Administrador sin asignación | Abrir lista global y capturar en expediente abierto | Acceso permitido y autoría real; no mostrar asignaciones ficticias. | D |
| PA-12 | Expedientes de solo lectura | Abrir EN PAUSA/CERRADO como administrador y capturista | Ocultar/deshabilitar todos los controles de escritura; API también deniega aunque se fuerce petición. | D |
| PA-13 | Formularios E5 y fallback | Elegir tipo compatible y local; simular indisponibilidad; probar campos múltiples | Formulario coherente y fallback; múltiples y equivalencias finales sujetos a cierre E5. | D/C |
| PA-14 | Errores de sesión y permisos | Expirar token, revocar asignación y provocar 422 | Mensajes comprensibles desde detail; no mostrar datos ajenos ni confirmar cambios fallidos. | P/C |
| PA-15 | Grafo y etiquetas tras bajas | Crear relación, etiquetar, retirar, dar de baja arista y actualizar | Vista refleja estado activo; conserva historial; sin nodos/aristas inactivos. | D |
| PA-16 | Lecturas sensibles por rol | Ver detalle y controles de archivos/custodia con INVESTIGADOR/CONSULTOR | Denegación por defecto en operaciones no acordadas; aceptación positiva solo tras definición. | D/C |

---

## 8. Matriz de Trazabilidad (Requisitos → Pruebas)

| Requisito | Pruebas Unitarias | Pruebas de Integración | Pruebas de Aceptación |
| :--- | :--- | :--- | :--- |
| **RF-04.01** (Casos asignados) | PU-04, PU-05, PU-06, PU-31, PU-33 | PI-01, PI-11 | PA-01, PA-10, PA-11 |
| **RF-04.02** (12 tipos de entidad) | PU-07, PU-08, PU-34, PU-37 | PI-03, PI-04, PI-14 | PA-02, PA-06, PA-08 |
| **RF-04.03** (Metadatos trazabilidad) | PU-09, PU-10, PU-31 | PI-04 | PA-02, PA-03 |
| **RF-04.04** (Archivos y SHA-256) | PU-14, PU-15, PU-16, PU-17, PU-18, PU-38, PU-39, PU-45 | PI-04, PI-10 | PA-04, PA-16 |
| **RF-04.05** (Cadena de custodia) | PU-20, PU-21, PU-22, PU-23, PU-39 | PI-04, PI-05, PI-06, PI-09, PI-10 | PA-05 |
| **RF-04.06** (Relaciones y etiquetas) | PU-24, PU-25, PU-26, PU-40, PU-48 | PI-04, PI-08 | PA-03, PA-15 |
| **RF-04.07** (Búsqueda y filtros) | PU-27, PU-41, PU-48 | PI-04 | PA-07 |
| **RF-04.08** (Formularios dinámicos) | PU-28, PU-35, PU-36, PU-37 | PI-03, PI-14 | PA-06, PA-13 |
| **Integración Eq. 3 / Eq. 8** | PU-29 | PI-07, PI-12 | — |
| **RNF Seguridad / Auditoría / UI** | PU-01, PU-02, PU-03, PU-11, PU-12, PU-13, PU-19, PU-30, PU-32, PU-44, PU-46, PU-47 | PI-01, PI-02, PI-04, PI-09, PI-10, PI-11 | PA-08, PA-09, PA-10, PA-12, PA-14 |

| **Integración E9 / HU-09** | PU-42, PU-43, PU-44, PU-47 | PI-13 | PA-14 |
| **Integración E7 / lectura sensible** | PU-45, PU-48 | PI-15 | PA-16 |

---

## 9. Gestión de defectos

Todo defecto detectado durante la ejecución de pruebas se documenta en el **Reporte de Pruebas** (`Reporte_Pruebas_Equipo4`) con un identificador secuencial (`DEF-XX`), descripción del fallo, causa raíz, corrección aplicada y verificación de regresión mediante la re-ejecución completa de `pytest` y Playwright.


## 10. Clasificación de ejecución y control de resultados

D = requisito definido, ejecutable cuando esté implementado y exista ambiente; P = prueba con infraestructura provisional E1, repetir con E2; C = condicionada a decisión o integración pendiente. Las combinaciones D/C y P/C separan variantes: ejecutar la parte definida y registrar la variante pendiente como bloqueada, no como aprobada. Casos históricos PU-01/02/03/15/30 deben adaptarse a autenticación compartida; PU-28 depende de fixtures y PU-29 contiene una propuesta de permisos de estadísticas. PI-04 y PA requieren backend integrado. No hay evidencia de ejecución nueva en esta revisión.

| Nivel | Originales | Nuevos | Total |
| --- | ---: | ---: | ---: |
| PU (unitarias/API) | 30 | 18 | 48 |
| PI (integración) | 7 | 8 | 15 |
| PA (aceptación UI) | 10 | 6 | 16 |
| Total | 47 | 32 | 79 |

Los 79 identificadores representan escenarios de diseño, no cantidad de tests pytest ni ejecuciones parametrizadas. Estado inicial de los 79: NO EJECUTADO en esta versión. Para cada ejecución registrar ID, variante, fecha, responsable, commit, ambiente y versión de contrato, entradas ficticias, resultado esperado/obtenido, estado (APROBADO, FALLIDO, BLOQUEADO, NO APLICA por acuerdo, NO EJECUTADO), evidencia y defecto asociado. No modificar resultados históricos para simular aprobación.

### 10.1 Validación del contrato y prioridades

- Antes de ejecutar pruebas de API: validar formalmente OpenAPI 3.1.0, resolver referencias, comparar métodos/rutas y esquemas del OpenAPI generado por FastAPI con el contrato v1.1.0. Registrar divergencias; no reemplazar el contrato por un generado incompleto.
- Primero: migraciones y seguridad (PI-01, PI-03, PI-05/06, PI-08/09/11, PU-01/02/12/13/31/32/33); después flujos de evidencia, archivos y custodia; luego relaciones, filtros, resumen, plantillas y UI. Repetir pruebas de seguridad con E2 antes de liberación.
- Las pruebas de PostgreSQL deben correr en instancia desechable con transacciones aisladas y datos ficticios. SQLite no acredita triggers, JSONB, INET ni índices PostgreSQL. Pruebas de archivo usan directorio temporal y verifican limpieza.
- En pruebas E9, comprobar tanto autorización del usuario como alcance de servicio; para incluir_contenido=true la exigencia de doble credencial es propuesta pendiente de confirmación. Las llamadas delegadas sin clave indistinguibles de JWT humano no pueden declararse rechazadas hasta resolver el mecanismo. No realizar llamadas a proveedores de IA reales para estos casos.
- Mantener sin cerrar: ALIAS desconocido, equivalencias/campos múltiples E5, permisos E7 e INVESTIGADOR, versionamiento de archivos, estadísticas/fechas, catálogo de etiquetas e identidad delegada E2/E9. El plan se ajustará al cierre de acuerdos. E10 se mantiene fuera de consumo actual.

## 11. Referencias y control de versión

- [Contrato OpenAPI v1.1.0](../04_integracion/openapi_eq04.json) y [notas](../04_integracion/NOTAS_CONTRATO_EQ04.md).
- [Requerimientos e historias v0.2](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md), [catálogo v0.2](../02_requerimientos/catalogo_de_tipos_de_entidades.md), [modelo de datos v0.2](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md).
- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql).
- [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.1.docx), [minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.2.docx) y [matriz de adecuaciones](../07_gestion/Matriz_adecuaciones_Equipo4_v0.2.xlsx).
- v0.1: 47 escenarios. v0.2: conserva identificadores originales, amplía a 79 escenarios, incorpora seguridad e integración y separa pruebas condicionadas. No se modificaron código ni migraciones.
