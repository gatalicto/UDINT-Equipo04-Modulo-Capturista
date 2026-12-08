# Plan de Pruebas y Diseño de Casos de Prueba

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar    
**Actividad del cronograma:** Tarea 18  
**Versión:** 0.4 — 7 de diciembre de 2026  
**Estado:** tercera actualización documental; diseño alineado con catálogo/requerimientos/modelo v0.4, contrato objetivo v1.3.0 y auditoría Arturo–Moisés 4e61b4a. No ejecutado contra el candidato consolidado. Acuerdos funcionales, criterios internos y propuestas pendientes se distinguen de resultados. E10 permanece condicionado y no habilitado.

---

## 1. Objetivo y alcance

El presente plan establece la estrategia, el ambiente, los criterios de calidad y el catálogo completo de casos de prueba para verificar y validar el **Módulo Capturista: casos asignados y evidencia** (implementación independiente como referencia histórica; objetivo: backend y frontend integrados de UDINT).

### 1.1 Elementos bajo prueba
- **Backend (Python + FastAPI + SQLAlchemy):** Endpoints bajo `/api/v1/capturista/...`, validación de los 12 tipos de entidad OSINT, seguridad JWT/RBAC, carga y verificación de archivos con hash SHA-256, cadena de custodia inmutable, relaciones entre entidades, etiquetas, búsqueda paginada y resumen E3, consulta directa de tablas E8, consultas delegadas E9 y resumen condicionado E10; adaptación de plantillas E5, trazabilidad de definición efectiva y control de lecturas sensibles de INVESTIGADOR y denegación directa de CONSULTOR.
- **Base de datos (PostgreSQL 16):** Migración `V202611250401__eq04_capturista_evidencias.sql` a ejecutar sobre las migraciones centrales vigentes y sus dependencias, incluyendo tablas `cap_*`, restricciones `CHECK`, llaves foráneas `ON DELETE RESTRICT` y triggers de inmutabilidad.
- **Frontend (React + Vite + Tailwind CSS):** Pantallas *Casos asignados* y *Detalle de caso*, formularios dinámicos, panel de evidencia, verificación visual de SHA-256, cadena de custodia, grafo de relaciones y responsividad móvil.

### 1.2 Dependencias y exclusiones de esta iteración
- E1: autenticación provisional disponible para pruebas controladas; no equivale a autenticación definitiva de E2.
- E2: emisión, revocación, rol vigente y credenciales definitivas pendientes de integración. No acreditar seguridad final con simulaciones.
- E3: lectura sensible de custodia, verificación SHA-256 y descarga aprobada para CAPTURISTA con asignación activa INVESTIGADOR; sin escritura por ese rol contextual. Probar también casos de solo lectura, revocación y auditoría.
- E5: ALIAS con/sin plataforma, siete proyecciones a nueve claves E4, 44 campos locales en 12 tipos, equivalencias, múltiples, listado/detalle vigente/histórico con JWT y referencia efectiva. Probar fixtures de las siete plantillas y respuestas declaradas; integración real condicionada a YAML/API. Contrato interno v1.3.0: dos orígenes de alta, SIN_REFERENCIA solo consulta (conformidad de Arturo y Moi), referencia dañada con edición bloqueada, errores estructurados, protección de contexto y atributos históricos. Persistencia candidata en evidencias.atributos._plantilla, sin cambiar SQL; representación null para corrupción, legado y proyección restante por homologar.
- E7: denegación directa de CONSULTOR por acuerdo mutuo, incluso con asignación INVESTIGADOR; su consulta se realiza mediante vistas y API propias. La variante positiva de consumo directo E4 es NO APLICA por acuerdo; las negativas siguen siendo obligatorias. Compatibilidad de vistas con metadatos JSONB, si se aprueban, es una prueba técnica condicionada, no reapertura del alcance.
- E8: PR #22 revisado estáticamente (b9ebd471), con consumo directo de evidencias/tipos/adjuntos activos; pruebas de conteo en PostgreSQL pendientes.
- E9: doble credencial JWT + API Key evidencias:leer, solo lista/detalle; identificación inequívoca de delegación sin clave y política incluir_contenido pendientes. E10: resumen existente, JWT delegado + API Key exclusiva evidencias:resumen, condicionado a E1/E2/E10. Probar ahora que no se habilite el acceso delegado; pruebas positivas solo tras acuerdo y controles. E6/E11 sin integración directa acordada.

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
- **Escenario base unitario:** casos ficticios 0001/0002 asignados al capturista 2, 0003 asignado a otro, 0004 cerrado asignado al capturista 2; agregar 0005 EN PAUSA, 0006 con asignación INVESTIGADOR únicamente y 0007 con asignación inactiva. Crear usuarios válidos conforme a usuarios/roles de E2, incluido administrador sin asignación y CONSULTOR con y sin asignación contextual INVESTIGADOR; asignar 0005 al capturista 2 como CAPTURISTA, 0006 como INVESTIGADOR y 0007 como asignación revocada. Para pruebas sensibles incluir casos de solo lectura con asignación INVESTIGADOR activa, archivos íntegros/alterados/ausentes y casos de otro usuario. Directorio temporal aislado. Congelar reloj o controlar fechas para repetir pruebas. Fixtures E5 con versiones distintas, sin tokens reales; registrar la versión/hash de las definiciones usadas. Incluir siete JSON originales y sus proyecciones, definición vigente/inactiva, identidad equivocada, campos vacíos, histórica disponible/ausente/incompatible, respuestas 401/403/404/503 y timeout. Sembrar separadamente evidencias locales explícitas, E5, sin _plantilla y con _plantilla corrupta; conservar copia del JSONB original. Añadir autor original distinto de editor autorizado, folio de caso real ficticio y credenciales delegadas simuladas de alcances distintos. Los dobles no certifican E2/E5/E9/E10 reales.

---

## 4. Criterios de entrada, salida y suspensión

- **Criterios de entrada:** Migración `V202611250401` lista, contrato objetivo `openapi_eq04.json` v1.3.0 actualizado, código formateado con `black`/`ruff` sin errores de sintaxis y ambiente local configurado con `.env`.
- **Criterios de salida:** aprobar todos los casos aplicables PU-01 a PU-66, PI-01 a PI-23 y PA-01 a PA-23; cobertura de sentencias >=80 % como meta original, cero defectos críticos o de seguridad abiertos. No contar casos bloqueados como aprobados ni reducir el denominador sin justificación. La liberación final exige pruebas de autenticación real, contrato y entorno integrado; las variantes fuera de alcance solo se excluyen con acuerdo documentado (E7 consumo directo positivo NO APLICA; E10 positivo condicionado, no excluido definitivamente). Las variantes C pendientes no se cuentan como aprobadas. La liberación de funciones habilitadas exige resolver sus dependencias, implementar y probar. E10 no habilitado puede quedar bloqueado en su variante positiva si el equipo autoriza expresamente la entrega sin esa integración y se comprueba su aislamiento; no declarar E10 aprobado ni omitir la condición del alcance. No liberar con defectos críticos, fuga de datos, custodia inconsistente o dos implementaciones activas de E4.
- **Criterios de suspensión:** Fallo en migraciones compartidas, pérdida de trazabilidad, exposición de datos, autenticación insegura o vulneración de integridad; suspender escenarios afectados, registrar defecto y retomar tras corrección.

---

## 5. Diseño de Casos de Prueba Unitarias/API (`PU-01` a `PU-66`)

La suite histórica independiente se organizaba dentro de `modulo_4/modulo_capturista/tests/` (`test_seguridad.py`, `test_casos_asignados.py`, `test_evidencias.py`, `test_validacion.py`, `test_archivos.py`, `test_relaciones.py`, `test_plantillas.py` y `test_integracion.py`), con 30 escenarios originales. La cifra histórica de 75 ejecuciones parametrizadas no constituye resultado de v0.2 ni v0.3. Los nuevos casos se incorporarán a las suites integradas; se distingue escenario de ejecución parametrizada.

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
| **PU-04** | RF-04.01 | Aislamiento de casos asignados | GET /casos-asignados como capturista 2 con el escenario base de 3.2: 0001/0002/0004/0005 CAPTURISTA activos, 0006 INVESTIGADOR activo, 0003 de otro usuario, 0007 revocado. | Devuelve únicamente 0001, 0002, 0004, 0005 y 0006; no expone 0003 ni 0007. Comprobar roles contextuales y estatus. |
| **PU-05** | RF-04.01 | Conteo de evidencias y última actualización | Captura de una nueva evidencia seguida de `GET /casos-asignados`. | Incrementa `total_evidencias` y actualiza `ultima_actualizacion` con la marca temporal más reciente. |
| **PU-06** | RF-04.01 | Filtrado por estatus y búsqueda de texto | Parámetros `estatus` y `q` (folio o título) en `GET /casos-asignados`. | Devuelve únicamente los casos asignados que coinciden con ambos filtros. |

### 5.3 Captura de los 12 tipos de entidad y metadatos (`RF-04.02`, `RF-04.03`)

| ID | Req. | Escenario de prueba | Datos / Condición de entrada | Resultado esperado |
| :--- | :--- | :--- | :--- | :--- |
| **PU-07** | RF-04.02 | Alta parametrizada de los 12 tipos de entidad | `POST /casos/{id}/evidencias` con referencia CATALOGO_LOCAL explícita y carga válida para cada una de las 12 claves (`PERSONA` a `DOCUMENTO`). | HTTP `201 Created` y extracción correcta de `valor_principal` en los 12 casos. |
| **PU-08** | RF-04.02 | Rechazo de 10 entradas inválidas | Correo mal formado, IP inválida, dominio inválido, teléfono inválido, URL `javascript:`, opción inexistente, campo obligatorio faltante, campo inventado, número y fecha mal formados. | HTTP `422 Unprocessable Entity` indicando el campo y el motivo específico. |
| **PU-09** | RF-04.03 | Registro obligatorio de procedencia | Alta con `fuente`, `herramienta` y `fecha_obtencion`. | Almacena metadatos y asigna id_capturista desde identidad autenticada; no acepta autoría arbitraria; los tres institucionales coincidentes se descartan conforme a PU-55. |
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
| **PU-28** | RF-04.08 | Adaptador de plantillas del Equipo 5 | Fixtures de listado/detalle/histórico declarados por E5, definición compatible/incompatible y caída/timeout; sin llamar servicio real. | Normaliza según catálogo v0.4; fallback local para usuario autorizado si falta, falla o es incompatible, sin encubrir 401/403, sustituir selección E5 ni invalidar registros previos. PU-50 comprueba interfaz y errores. |
| **PU-29** | Integración | Resumen E3 y estadísticas propias | `GET /casos/{id}/resumen` y `GET /estadisticas` con distintos roles. | Cumple estructura E3; estadísticas solo ADMINISTRADOR según criterio interno v0.4; actividad por registro/carga, zona horaria pendiente. E8 consulta SQL, no requiere este endpoint. |

### 5.7 Escenarios adicionales de la adecuación v0.2

| ID | Req. | Escenario | Datos / procedimiento | Resultado esperado | Clase |
| --- | --- | --- | --- | --- | --- |
| PU-31 | RF-04.01 / HU-07 | Administrador sin asignación | GET casos-asignados y alta/edición/baja en caso ABIERTO/EN INVESTIGACION | Acceso global; roles_en_caso=[], fecha_asignacion=null si no asignado; actor real en custodia. | D |
| PU-32 | RNF-04.01 | Matriz de escrituras por rol/estado | Parametrizar las 8 operaciones de escritura (alta, edición, baja, carga, relación, baja relación, asignar y retirar etiqueta), roles y cuatro estatus | 403 por falta de autorización; 409 para actor autorizado en EN PAUSA/CERRADO; éxito solo autorizado en estados de escritura; sin mutación en rechazo. | D |
| PU-33 | RF-04.01 | Asignación revocada | Desactivar asignación y consultar/editar con mismo usuario | No acceso al caso; 403 y sin fuga de datos. | D |
| PU-34 | RF-04.02 / HU-10 | Identificador de tipo | Omitir ambos selectores; enviar tipo inactivo o id y clave discordantes | 422; no crea evidencia. | D |
| PU-35 | RF-04.08 / CAT-02 | Mapeo de plantillas | Fixtures 7 plantillas; verificar 9 claves compatibles y 3 locales | Campos principales correctos; contexto y vínculos separados; no importar campos excluidos. | D |
| PU-36 | RF-04.08 / CAT-04 | Atributos múltiples y equivalencias | Arreglo válido, elemento inválido, escalar previo, lista/seleccion y booleano; Móvil/Fijo/VoIP y X (Twitter) | Validar elemento por elemento; preservar lectura de datos existentes; no serializar arreglos a texto. Equivalencias acordadas MOVIL/FIJO/VOIP y X. Transformaciones semánticas adicionales y esquema externo exacto se verifican cuando se homologuen. | D/C |
| PU-37 | RF-04.02 / CAT-03 / HU-02 CA-04 | ALIAS y perfil | Instagram con @usuario_demo, plataforma desconocida con mismo usuario, URL perfil y X (Twitter); campo local usuario y origen nombre_usuario | Instagram:@usuario_demo si conocida; @usuario_demo si desconocida, sin plataforma ficticia ni URL obligatoria por ser ALIAS. PERFIL_RED_SOCIAL conserva URL principal y equivalencia X. | D |
| PU-38 | RF-04.04 / CAT-07 | Adjunto obligatorio y archivo ausente | IMAGEN/DOCUMENTO sin archivo; subir válido; simular pérdida del binario | pendiente_archivo true antes de carga y false tras válida; ausencia produce 410 en verificación/descarga. | D |
| PU-39 | RF-04.05 / MD-04 | Versión al cargar archivo | Registrar alta, carga, modificación y baja; incluir etiqueta/relación entre cambios | ALTA 1, CARGA_ARCHIVO 1, MODIFICACION 2, operaciones auxiliares con versión vigente, BAJA_LOGICA 3. Sin incremento por adjunto, relación o etiqueta; comprobar custodia y estado persistido. | D |
| PU-40 | RF-04.06 | Baja relación y grafo activo | Dar de baja arista; desactivar un extremo; consultar grafo | No mostrar aristas inactivas ni extremos dados de baja; registrar custodia de ambos extremos en baja de relación. | D |
| PU-41 | RF-04.07 | Paginación y límites | page=0, limit=101, desde>hasta, filtros combinados e incluir_bajas | 422 límites/rango inválidos; 20 por defecto y máximo 100; exclusión de bajas por defecto. Zona horaria de límite diario por definir. | D |
| PU-42 | HU-09 / RNF-04.01 | Consulta E9 autorizada | JWT de usuario asignado + clave activa evidencias:leer; lista true/false y detalle | 200; true añade atributos y notas; false conserva resumen; no binarios ni clave_almacenamiento. | P |
| PU-43 | HU-09 / RNF-04.01 | Credenciales E9 inválidas | Clave sola, JWT inválido, clave inválida/expirada, alcance incorrecto, usuario sin caso | Denegar 401/403 según causa y dependencia; nunca fallback a JWT si clave presentada inválida; sin contenido. Falta de clave con true: rechazo propuesto, pendiente de confirmar. | P/C |
| PU-44 | HU-09 / RNF-04.01 | Delegación y autenticación definitiva | Repetir doble credencial con E2; llamada delegada sin clave identificada; revocación o cambio de rol | Denegar sesión revocada/inactiva, rol sin permiso o delegación identificada sin clave. No afirmar que JWT humano y delegado sean distinguibles sin mecanismo acordado. | C |
| PU-45 | RF-04.01 / RF-04.04 / RF-04.05 / RNF-04.01 / HU-03 CA-04 / HU-04 CA-04 | Lecturas sensibles INVESTIGADOR y denegación E7 | CAPTURISTA con asignación INVESTIGADOR activa consulta custodia/verificación/descarga de archivo íntegro del caso asignado, incluso EN PAUSA/CERRADO; repetir en otro caso, con asignación revocada y CONSULTOR incluso con asignación INVESTIGADOR | 200 para las tres lecturas autorizadas; 403 en variantes no autorizadas, sin contenido. Custodia consultada se audita; verificación/descarga registran movimientos existentes y auditoría con actor real. No cambia evidencia/version ni habilita escritura; repetir PU-32. | D |
| PU-46 | RNF-04.04 / RNF-04.07 | Esquema de respuesta | Validar éxito, errores 401/403/404/409/422/503, descarga binaria, JSON OpenAPI y /health central | Éxito envelope, error detail textual/arreglo y objeto de plantilla según v1.3.0, archivo binario con hash; validación formal OpenAPI 3.1 y comparación con FastAPI: 19 rutas y 21 operaciones de contrato, incluida /health central; sin duplicados; health central no duplicado. | D |
| PU-47 | RNF-04.01 / RNF-04.03 | No escribir con API Key | Intentar mutación con solo clave y con JWT+clave en contexto delegado | Denegar; no modificar datos ni registrar éxito; auditoría de rechazo según política. | P |
| PU-48 | RF-04.06 / RF-04.07 | Etiquetas y no inferencia | Consultar catálogo, filtros, grafos y totales de otro caso | Sin asociaciones, conteos ni datos ajenos; visibilidad del nombre de etiqueta global sujeta a decisión interna. | D/C |

### 5.8 Escenarios adicionales v0.3

| ID | Req. | Escenario | Datos / procedimiento | Resultado esperado | Clase |
| --- | --- | --- | --- | --- | --- |
| PU-49 | HU-01 CA-04 / RNF-04.01 / MD-06 | Denegación directa CONSULTOR | JWT CONSULTOR válido; con y sin asignación INVESTIGADOR activa. Parametrizar 20 operaciones E4, con recursos existentes y entradas válidas, incluido intento de lista/detalle con doble credencial E9. Excluir /health de E1. | 403 en todos los accesos directos con credenciales válidas y rol incompatible, sin datos, binarios, conteos ni mutaciones. No exigir acceso positivo directo; no alterar política propia de E7. | D |
| PU-50 | RF-04.08 / CAT-09 / HU-10 CA-06 | Adaptador de listado/detalle/histórico E5 | Mock de las tres rutas declaradas, filtros tipo_entidad/activa, total/data, JWT, respuesta 401/403/404, timeout y cuerpo incompatible en cada camino | JWT solo a E5 confiable; identidad explícita y versión positiva; histórico exacto; propagar 401/403 sin respaldo; fallback local solo antes de elegir externa y cuando admisible. Fixtures no acreditan API real/YAML. | D/C |
| PU-51 | RF-04.08 / CAT-10 / HU-10 CA-07 | Opciones y metadatos de formulario | Lista valor/etiqueta, multiple, opciones null, tipos/validación no compatibles, campos ocultos/solo lectura, vínculos y contexto | Valores canónicos/etiquetas y arreglos por elemento; no convertir tipos desconocidos a texto ni ejecutar validación arbitraria; no crear vínculos/archivos automáticamente. Proteger institucionales según PU-55/56. Representación externa exacta condicionada a YAML y homologación. | D/C |
| PU-52 | CAT-11/13/18 / HU-10 CA-08/10 / MD-10 | Referencia efectiva y metadatos | Alta E5 vigente y local explícita; referencias inventadas/incompatibles y _plantilla cliente | Servidor persiste referencia efectiva en evidencias.atributos, E5 id/version distintos de versión evidencia 1, local solo origen; rechaza manipulación _plantilla y entradas incompatibles; no alta ni custodia de éxito. Contrato objetivo, no afirmación del código. | D/C |
| PU-53 | CAT-11/12/17 / HU-10 CA-09/16 / MD-11 | Cambio de plantilla durante captura | Abrir con versión A; E5 devuelve B al guardar; probar ID cambiado y externa no recuperable | 409 detail.codigo PLANTILLA_VERSION_CONFLICTO y version_vigente cuando conocida; 503 PLANTILLA_NO_DISPONIBLE si externa seleccionada no recuperable/incompleta; no sustituir definición, no persistir ni registrar éxito. Homologar variantes con E5 real. | D/C |
| PU-54 | CAT-12/13/14/18 / HU-10 CA-11/12/13 / MD-11/12 | Lectura y edición histórica | Local explícita, anterior sin metadato, E5 antigua compatible/ausente/incompatible; PUT con y sin atributos | Detalle autorizado con referencia y definición aplicable, o edición false/definición null/mensaje. SIN_REFERENCIA solo ausencia real; sin reclasificación. PUT 409 PLANTILLA_HISTORICA_NO_DISPONIBLE si histórica insegura incluso notas; conservar valores y referencia si edición válida. Variantes externas reales condicionadas. | D/C |

### 5.9 Escenarios adicionales v0.4

IDs nuevos para regresiones específicas; complementan, no reemplazan PU-01–PU-54. D = definido, C = condicionado (ver sección 10).

| ID | Req. | Escenario | Datos / procedimiento | Resultado esperado | Clase |
| --- | --- | --- | --- | --- | --- |
| PU-55 | RF-04.02/03 / CAT-15/18 / MD-13 | Contexto institucional en alta y edición | Omitir, enviar coincidencia y enviar diferencia para id_caso, numero_caso e id_capturista; editor administrador distinto del autor; probar por HTTP y helpers | Omisión/coincidencia admitidas, no crear copia JSONB; alta usa ruta/caso/sesión, PUT autor original. Diferencia no histórica 422, sin cambio de versión/custodia de éxito. Actor real de edición en custodia. | D |
| PU-56 | CAT-10/15 / HU-10 CA-14 / MD-13 | Proyección de contexto restante | Siete plantillas con titulo_caso, categoria_delito, prioridad_caso, estatus_caso, fecha_captura, nivel_confianza, fuentes, herramientas_usadas, rfc y alias caso_id/folio_caso | No exigir campos administrados por sistema, duplicar contexto ni imponer analíticos E5; fecha_captura no es fecha_obtencion; rfc excluido. Clasificación, alias y snapshots solo según acuerdo; no inventar equivalencias. | D/C |
| PU-57 | CAT-02/03/04/10 / MD-09 | Principal semántico y proyecciones | Parametrizar siete JSON a nueve claves, cuenta y dominio_ip con subtipos; TELEFONO con operador marcado principal; nombre_usuario/direccion/valor/nombre_lugar; tipo sin equivalente | Principal por clave E4 (TELEFONO numero, ALIAS usuario/plataforma, perfil URL, IP/dominio separados); no primer obligatorio ni operador; rechazo o respaldo local explícito de definición incompatible antes de selección. Doce claves/44 campos base intactos. Conversiones no acordadas condicionadas. | D/C |
| PU-58 | CAT-09/16 / HU-10 CA-15 / MD-14 | Vigencia, identidad y completitud | Listado/detalle con activa=false, ID diferente al solicitado, tipo/proyección errónea, ID/version ausentes, 0/negativo/booleano, campos vacíos o principal inválido; histórica válida hoy inactiva | No ofrecer externa inválida para alta; no inferir datos. Histórica exacta válida no se rechaza solo por inactividad actual. Repetir alta y vía de compatibilidad; 422/409/503 según contrato y causa, sin persistir. | D |
| PU-59 | CAT-11/13/16 / HU-10 CA-10 / MD-10/14 | Validación de referencias de alta | EQUIPO_5 sin id/version, version no positiva o no entera, local con ID/version, SIN_REFERENCIA, referencia omitida, plantilla_id legado solo o discordante | 422 en referencias inválidas; local sin ID/version. Sin referencia solo compatibilidad local acreditable; legado no sustituye referencia ni elige E5 implícitamente. Política transitoria de legado por homologar. | D/C |
| PU-60 | CAT-12/13/16 / MD-14 | Distinguir ausencia de corrupción | Sembrar ausencia real, _plantilla null, escalar, objeto vacío, origen desconocido, E5 sin identidad/version, local con datos inválidos | Ausencia devuelve SIN_REFERENCIA y no crea marca; corrupción no se reclasifica, lectura autorizada permanece, edición false y PUT 409 histórica. Referencia null + mensaje es propuesta v1.3.0 pendiente de homologación exacta; no inventar cuarto origen. | D/C |
| PU-61 | CAT-14/18 / HU-10 CA-13 / MD-11/13 | Protección histórica y tipo JSON | PUT sin atributos, cambio de un editable, omisión de protegido, campo huérfano, oculto sin solo_lectura, cambio true por 1 y viceversa, institucional histórico intacto/contexto actual | Conservar JSONB íntegro si omitido; históricos intactos/huérfanos/protegidos permanecen; rechazar cambio protegido, nuevo desconocido y _plantilla. Comparación sensible al tipo; aceptar histórico institucional intacto sin crear nueva copia. Eliminación de opcional editable según contrato de formulario completo homologado. | D/C |
| PU-62 | CAT-17/18 / RNF-04.04 | Errores estructurados y conflictos de negocio | Validar cuerpo y código de POST 409 por versión, PUT 409 histórica, POST 503 externa, 409 caso cerrado/baja y 422 inválido | detail.codigo y mensaje de plantilla, version_vigente cuando conocida; conflictos ordinarios no reciben código de plantilla; ningún rechazo muta evidencia o genera éxito. Validar contra componentes v1.3.0. | D |
| PU-63 | HU-08 CA-03/04/05 / MD-15 | E10: aislamiento mientras no habilitado | Resumen ordinario con JWT humano autorizado y no autorizado; llamada identificada delegada E10/clave evidencias:resumen; clave sola y clave E9 | JWT humano mantiene resultado por permiso; E10 no se habilita por clave/token simulado. Denegar clave sola, delegación y alcance no permitido; no exponer otro contenido. Si no se distingue delegado sin clave, registrar dependencia de seguridad, no afirmar rechazo universal. | D/C |
| PU-64 | HU-08 CA-04/05 / HU-09 CA-05 / MD-15 | E10: seguridad definitiva condicionada | Tras acuerdo E1/E2/E10, probar JWT delegado + clave resumen válidos, omisión/revocación/expiración, vínculo y rol revocados, caso ajeno, alcance cruzado E9 y token en rutas no permitidas | 200 solo resumen autorizado; 401/403 según contrato institucional para rechazo; no otras rutas ni identidad arbitraria. E9 no usa clave resumen y E10 no usa clave leer. No ejecutar variante positiva como aceptación antes de habilitación acordada. | C |
| PU-65 | RF-04.05/06 / MD-04 | Orden y versión de custodia | Alta, modificación, carga/verificación/descarga, relaciones en ambos extremos, etiqueta y baja; igual fecha en dos movimientos | API orden id_movimiento ascendente, independientemente de empate temporal; cada acción registra actor/versión vigente; solo modificación y baja incrementan. Sin movimientos duplicados ni acción fuera del CHECK. | D |
| PU-66 | RF-04.07 / HU-09 / MD-12 | Separación de metadatos y búsqueda | Buscar por ID/version exclusivos de _plantilla, valores de negocio, etiqueta independiente y comodines; lista resumida/con contenido y detalle E9 | Sin coincidencia solo por técnico ni fuga _plantilla; contenido/paginación/filtros autorizados; definición de edición no entregada a delegado por defecto, referencia explícita solo autorizada. Política de doble credencial true e identificación delegada por homologar. | D/C |

---

## 6. Diseño de Casos de Prueba de Integración con PostgreSQL (`PI-01` a `PI-23`)

Se ejecutan sobre una instancia limpia de **PostgreSQL 16** (BD de pruebas desechable) aplicando en orden las migraciones oficiales vigentes del commit central seleccionado, incluyendo las dependencias E1/E2/E3 y `V202611250401__eq04_capturista_evidencias.sql`. Registrar inventario exacto, orden, commit y hashes; no fijar un número antiguo de migraciones ni afirmar que ya se ejecutaron. Si se prueba la infraestructura Docker, usar volumen nuevo exclusivo de pruebas, no eliminar el volumen compartido.

| ID | Verificación de integración | Procedimiento | Criterio de aprobación |
| :--- | :--- | :--- | :--- |
| **PI-01** | Ejecución encadenada de migraciones | Aplicar desde cero las migraciones centrales vigentes en orden de dependencias, incluida V202611250401; documentar inventario y commit. | Creación completa de tablas, índices, FKs y triggers sin errores. |
| **PI-02** | Idempotencia de la migración Eq. 4 | Ejecutar `V202611250401` una segunda vez sobre la misma BD. | Finaliza sin errores ni duplicación de registros en `cap_tipos_entidad`. |
| **PI-03** | Semilla del catálogo OSINT | Consultar `SELECT COUNT(*) FROM cap_tipos_entidad WHERE activo`. | Retorna exactamente 12 tipos activos, 44 campos locales, principales y requisitos de archivo idénticos al SQL aprobado. |
| **PI-04** | Flujo transaccional vía API sobre PostgreSQL | Cargar 10 evidencias, 1 archivo, 7 relaciones, 4 etiquetas y 1 modificación usando la API real. | Persistencia correcta y generación sincronizada de registros en `cap_cadena_custodia` y `bitacora_auditoria`. |
| **PI-05** | Trigger de no borrado físico en `evidencias` | Ejecutar `DELETE FROM evidencias WHERE id_evidencia = 1;` directo en SQL. | PostgreSQL rechaza la operación con excepción *"La evidencia no se borra físicamente"*. |
| **PI-06** | Trigger de solo inserción en `cap_cadena_custodia` | Ejecutar `UPDATE cap_cadena_custodia SET motivo = 'alterado';` directo en SQL. | PostgreSQL rechaza la operación con excepción de tabla de solo inserción. |
| **PI-07** | Consultas agregadas de integración en PostgreSQL | Invocar resumen E3 y estadísticas administrativas contra PostgreSQL; comprobar consultas E8 de tablas activas sin vistas adicionales. | Conteos exactos, sin sobreconteo de archivos/relaciones; excluir evidencias y adjuntos inactivos; sin errores SQL. |

### 6.1 Escenarios adicionales

| ID | Verificación | Procedimiento | Criterio | Clase |
| --- | --- | --- | --- | --- |
| PI-08 | Unicidad SQL simétrica | Insertar A→B y B→A del mismo tipo; otro tipo; baja y nueva relación; dos transacciones concurrentes | Duplicado activo rechazado, otro tipo y realta tras baja permitidos. API traduce conflicto a 409. | D |
| PI-09 | Custodia y auditoría inmutables | Inspeccionar triggers efectivos de ambas tablas en migraciones centrales seleccionadas; UPDATE/DELETE de filas existentes con savepoints en BD aislada; revisar privilegio TRUNCATE del usuario de aplicación | Rechazo de cambios históricos y ausencia de privilegios destructivos de aplicación; si falta protección de auditoría central registrar defecto/dependencia E1, no asumir existencia de trigger ni corregirlo unilateralmente. No ejecutar sobre BD compartida. | D |
| PI-10 | Atomicidad de cambios y archivos | Inducir fallo de inserción de custodia o auditoría tras mutación y fallo de BD durante carga | Rollback de cambios; limpieza/compensación de binarios y temporales; sin éxito falso. | D |
| PI-11 | Homologación ORM y dependencias | Arrancar backend con siete modelos propios y tablas compartidas reales; comprobar FK, tipos, usuarios semilla válidos | Sin tablas duplicadas ni creación local de tablas ajenas; migración aprobada idéntica; integración con Base/get_db; verificar que el router montado sea el candidato consolidado, no paquete paralelo. | D |
| PI-12 | Resumen y reportes E3/E8 | Caso vacío y caso con varios archivos/relaciones, evidencias/adjuntos inactivos y dos usuarios (autor de evidencia distinto del usuario de carga); rangos de fechas y filtros. Ejecutar consultas reales del commit E8 integrado, tomando PR #22 b9ebd471 como revisión estática de referencia. | Resumen con ceros/null/arreglos vacíos; conteos distintos exactos, sin multiplicación por joins. E8 agrupa archivos según autor de evidencia en revisión citada; estadísticas propias E4 por usuario de carga, no equipararlos. archivos_sha256 cuenta registros con hash, no verifica bytes. Ejecución E8 real condicionada a disponibilidad de código integrado; fixtures SQL no equivalen a integración. | D/C |
| PI-13 | Autenticación y RAG E9 | API en entorno compartido de prueba con E1 provisional, luego E2; repetir PU-42 a PU-44/47 | Sin filtración entre casos, clave sola no autoriza, revocación/cambio rol en E2. Prueba final condicionada. | P/C |
| PI-14 | E5 y compatibilidad | Tras revisar YAML y API real, consumir listado/detalle vigente/histórico con JWT; probar filtros activa, 401/403/404/503, timeout, siete proyecciones/nueve claves, múltiples, principal, identidad y contexto | Resultados conforme CAT-01–18; referencia efectiva y lectura histórica sin pérdida. Mock/Prism separado de ejecución real. No afirmar disponibilidad de rutas antes de verificar. | C |
| PI-15 | Exclusión de consumo directo E7 (ID conservado) | Variante A: CONSULTOR con JWT vigente, con/sin asignación contextual, intenta API E4; repetir PU-49 sobre integración real y filtros/grafos/totales. Variante B histórica: acceso positivo directo con vigencia, campos y máscaras E7. | A: 403, sin fuga ni mutación; sigue aplicable. B: NO APLICA por acuerdo mutuo E7 del 6 de diciembre; no se exige acceso positivo E4. Consulta propia E7 no se sustituye ni se certifica en esta prueba; compatibilidad de vistas se cubre condicionalmente en PI-17. | D/N |
| PI-16 | Persistencia de referencia y custodia (MD-10/11) | PG desechable: altas E5/local, histórico sin referencia y corrupto, PUT ordinario, intento de manipular _plantilla, cambio de versión y fallo de auditoría/custodia | Referencia efectiva en evidencias.atributos; no backfill ni cambio implícito; versiones independientes; rechazos/rollback sin cambio ni éxito falso. Migración de definición NO habilitada por contrato actual; requiere nuevo acuerdo, no se prueba como función aceptada. | D/C |
| PI-17 | Metadatos reservados y consumidores (MD-12) | Sembrar atributos y _plantilla; ejecutar búsqueda q, lista/detalle humano/delegado E9, vistas/máscaras E7 con permisos ficticios; comparar JSONB antes/después y conteos | Sin coincidencias técnicas, fugas ni pérdida; E7 respeta máscaras sin abrir API E4. Revisión de vistas con responsables, no cambios unilaterales. E7/E9 reales condicionados a integración y permisos. | D/C |
| PI-18 | Lecturas sensibles E3 sobre PostgreSQL (MD-06) | Ejecutar PU-45 con actor/roles/asignaciones reales, archivo íntegro/alterado/ausente, caso EN PAUSA/CERRADO y revocación. Comprobar estado antes/después y bitácora/custodia. | Lecturas autorizadas 200 (verificación alterada 200 integro=false, descarga alterada 409, ausente 410); denegaciones 403 sin entrega. Actor real y eventos correspondientes, sin mutar datos ni versión de evidencia. Repetir con autenticación definitiva E2 antes de liberar. | D/P |

### 6.2 Escenarios adicionales v0.4

| ID | Verificación | Procedimiento | Criterio | Clase |
| --- | --- | --- | --- | --- |
| PI-19 | Institucionales y preservación PostgreSQL (MD-13/14) | Ejecutar PU-55/60/61 vía router montado con Caso/Usuario/Asignacion reales de pruebas; autor distinto del editor; comparar JSONB, versión, custodia y bitácora antes/después | Coincidencias se descartan sin copias nuevas; históricos intactos; 422/409 no mutan; actor de edición real; corrupción bloqueada sin reclasificación. Forma null pendiente de homologación. | D/C |
| PI-20 | Consolidación y contrato real (MD-16) | Arrancar backend central aislado; inspeccionar /openapi.json, imports, rutas registradas, app.models/Base/get_db/auth/custodia, comparar con contrato v1.3.0; validar CORS preflight y exposición X-Hash-SHA256 desde UI autorizada | Una implementación E4 y 20 operaciones propias sin colisión con E5/health central; comparar métodos, esquemas, códigos, operationId documentados y registrar divergencias. CORS y descarga verificables; sin duplicar ORM/tablas. No acreditar por solo importar módulos. | D |
| PI-21 | E10 integración condicionada (MD-15) | Fase A: verificar resumen humano e aislamiento con E10 deshabilitado. Fase B: tras acuerdos y habilitación autorizada E1/E2/E10, ejecutar PU-64 con identidad/clave/vínculo/revocación reales de entorno de pruebas, repetir alcance cruzado E9 | A: resumen humano correcto sin acceso delegado; B: solo resumen autorizado con doble credencial, rechazo por omisión/alcance/rol/caso; sin rutas nuevas ni contenido adicional. Simulación no sustituye B. | D/C |
| PI-22 | Regresión T24 y fixtures compartidos | Coordinar con Juan conftest.py y fixtures cliente, crear, sesion_bd; ejecutar test_relaciones sobre implementación consolidada, aislamiento, duplicado concurrente, baja, actor/custodia ambos extremos, rollback y etiquetas | Los 20 casos previstos del candidato T24 se inventarían por nombre/variante, no se cuentan como 20 nuevos IDs aquí; resultados reproducibles y sin fixtures duplicados. Baja con extremo inactivo y colisión/visibilidad según acuerdo pendiente; mantener versión vigente. Probar PI-08/10 además. | D/C |
| PI-23 | Versionamiento y orden en transacción (MD-04/16) | Repetir PU-39/65 con PostgreSQL, dos movimientos de igual fecha y operaciones auxiliares; provocar fallo de custodia/auditoría, comprobar versión, fila y movimientos | Solo cambios/bajas incrementan, historial ascendente por id_movimiento, relación registra ambos extremos; rollback de fila/versión/custodia ante fallo, compensación de archivo cuando aplique. No reescribir eventos anteriores. | D |

---

## 7. Diseño de Casos de Prueba de Aceptación de Interfaz (`PA-01` a `PA-23`)

Automatización prevista con **Playwright** sobre el navegador contra el frontend React y el backend conectado a PostgreSQL.

| ID | Escenario de usuario | Pasos principales | Criterio de aceptación |
| :--- | :--- | :--- | :--- |
| **PA-01** | Ingreso como Capturista | Abrir vista principal del módulo con sesión de Capturista. | Muestra sus casos asignados con estatus, prioridad, conteo de evidencias y última actualización. |
| **PA-02** | Apertura de detalle de caso | Seleccionar un caso de la lista. | Despliega tabla de evidencia con tipo, fuente, herramienta, fecha, etiquetas e indicador de archivos. |
| **PA-03** | Consulta de detalle y navegación por relaciones | Abrir detalle de una entidad `PERSONA` con vínculos. | Muestra atributos, procedencia, etiquetas y relaciones navegables hacia las entidades destino. |
| **PA-04** | Verificación visual de integridad SHA-256 | Abrir archivo adjunto y pulsar botón de verificación. | Muestra hash SHA-256 completo en fuente monoespaciada (`font-mono`) y distintivo *"Íntegro"*. |
| **PA-05** | Revisión de cadena de custodia | Consultar pestaña de custodia de un teléfono modificado. | Lista la modificación con motivo, actor y antes/después; API ascendente por id_movimiento, UI puede invertir sin perder eventos. |
| **PA-06** | Alta interactiva de nueva evidencia | Pulsar *Nueva evidencia*, elegir `CORREO`, completar formulario dinámico y guardar. | Muestra notificación de éxito y la evidencia aparece inmediatamente en el listado. |
| **PA-07** | Búsqueda libre en el caso | Escribir `"boletos"` en la barra de búsqueda del caso. | Filtra evidencias coincidiendo por valor principal, fuente y atributos internos. |
| **PA-08** | Retroalimentación de validación en formulario | Intentar registrar una `IP` con valor `999.10.10.10`. | La interfaz muestra el error de campo a partir de detail y no persiste el registro. |
| **PA-09** | Vista de solo lectura para Investigador | Autenticar CAPTURISTA con asignación contextual INVESTIGADOR únicamente y abrir caso asignado. | Muestra aviso de solo lectura y oculta todos los controles de escritura; conserva controles de lectura sensible autorizados, incluidos custodia, verificación y descarga. |
| **PA-10** | Adaptabilidad móvil (390 px) | Redimensionar viewport a `390px` de ancho. | La lista de casos y paneles se adaptan sin desbordamiento horizontal. |

### 7.1 Escenarios adicionales

| ID | Escenario | Pasos | Criterio de aceptación | Clase |
| --- | --- | --- | --- | --- |
| PA-11 | Administrador sin asignación | Abrir lista global y capturar en expediente abierto | Acceso permitido y autoría real; no mostrar asignaciones ficticias. | D |
| PA-12 | Expedientes de solo lectura | Abrir EN PAUSA/CERRADO como administrador y capturista | Ocultar/deshabilitar todos los controles de escritura; API también deniega aunque se fuerce petición. | D |
| PA-13 | Formularios E5 y fallback | Elegir tipo compatible y local; simular indisponibilidad; probar campos múltiples, pares valor/etiqueta y ALIAS sin plataforma | Formulario coherente, selección por valor y etiqueta visible, arreglos correctos y fallback autorizado; ALIAS sin plataforma no exige dato ficticio. Proyecciones y contrato v1.3.0; consumo real condicionado a E5. | D/C |
| PA-14 | Errores de sesión y permisos | Expirar token, revocar asignación y provocar 422 | Mensajes comprensibles desde detail; no mostrar datos ajenos ni confirmar cambios fallidos. | P/C |
| PA-15 | Grafo y etiquetas tras bajas | Crear relación, etiquetar, retirar, dar de baja arista y actualizar | Vista refleja estado activo; conserva historial; sin nodos/aristas inactivos. | D |
| PA-16 | Lecturas sensibles por rol | Ingresar como CAPTURISTA con asignación INVESTIGADOR activa, abrir custodia/verificar/descargar archivo autorizado (también caso de solo lectura); luego revocar asignación y probar CONSULTOR directo incluso con asignación contextual. | Controles de lectura funcionan, escritura oculta/deshabilitada y API la deniega; errores claros ante hash alterado/ausencia. CONSULTOR no recibe datos ni acceso directo al módulo; consulta propia E7 fuera de este flujo. | D |
| PA-17 | Referencia y cambio de definición | Abrir E5 versión A, guardar con A vigente y repetir si B publicada antes del guardado; probar selección local y E5 sin ID/version | Referencia efectiva conservada; 409 PLANTILLA_VERSION_CONFLICTO ofrece recarga explícita; incompleta bloquea envío; local sin ID/version. No alta falsa ni cambio silencioso. Backend real pendiente. | D/C |
| PA-18 | Evidencias históricas y metadatos | Consultar local, SIN_REFERENCIA, E5 histórica compatible/ausente y corrupta; editar notas y atributos; inspeccionar petición | Mostrar origen y estado de edición; definición local comprobable o histórica exacta; sin _plantilla como campo editable. Si incompatible o dañada, bloquear PUT incluso notas; lectura preservada. No sobrescribir históricos. | D/C |

### 7.2 Escenarios adicionales v0.4

| ID | Escenario | Pasos | Criterio de aceptación | Clase |
| --- | --- | --- | --- | --- |
| PA-19 | Errores de plantilla diferenciados (MO01) | Simular y luego reproducir API 409 versión, 409 histórica, 503 externa, 409 caso cerrado/baja y 422; revisar cliente.js y FormularioEvidencia | Solo conflicto de versión ofrece recargar; mostrar detail.mensaje y versión vigente si existe; histórica bloquea edición; 503 informa indisponibilidad; otros 409 sin recarga; ningún éxito falso. | D |
| PA-20 | Referencia explícita y coincidencia exacta (MO02/MO03) | Catálogo con E5 sin id/version, histórica sin id, tipo incorrecto, versión discordante o campos vacíos, edicion_habilitada=false | Bloquear alta/edición sin inventar ID/version ni aceptar campos vacíos; validar origen, identidad, versión positiva, tipo/proyección y permiso de edición. No petición de mutación insegura. | D |
| PA-21 | Definición local segura y preservación (MO04) | CATALOGO_LOCAL/SIN_REFERENCIA con tipoVigente E5, definición local explícita presente/ausente/incompatible; editar un campo y notas | Usar solo local comprobable; si falta o incompatible, bloquear; no fallback E5. Preservar históricos fuera de definición y omitir atributos en PUT solo notas; mantener referencia. | D |
| PA-22 | Ocultos, solo lectura y contexto (MO05) | Alta con campos institucionales omitidos, coincidencias/diferencias, preset contradictorio y alias; inspeccionar payload y respuesta backend | No exigir institucionales ocultos, no editar solo lectura; preferir omisión de administrados, contexto confiable sobre preset, valores coincidentes aceptados sin persistir, diferencia 422. Clasificación/alias pendientes; no inventar reglas. | D/C |
| PA-23 | Flujo integrado y regresión de sesión/archivos | Build frontend del mismo corte que backend consolidado; probar montaje /evidencias/* sin colisión E5, sesión expirada/revocada, 390 px, alta local/E5 simulada, edición histórica, adjunto con header hash, grafo y custodia | Sin ruta duplicada ni error inesperado de consola; permisos y eventos de sesión correctos, respuestas coherentes, CORS/hash visible, versión/orden conservados. Repetir E2/E5 reales al disponer; registrar build y resultado por variante. | D/P/C |

---

## 8. Matriz de Trazabilidad (Requisitos → Pruebas)

| Requisito | Pruebas Unitarias | Pruebas de Integración | Pruebas de Aceptación |
| :--- | :--- | :--- | :--- |
| **RF-04.01** (Casos asignados) |PU-04, PU-05, PU-06, PU-31, PU-33, PU-45, PU-49, PU-63 |PI-01, PI-11, PI-15, PI-18, PI-20 |PA-01, PA-10, PA-11, PA-16, PA-23 |
| **RF-04.02** (12 tipos de entidad) |PU-07, PU-08, PU-34, PU-37, PU-55–PU-61 |PI-03, PI-04, PI-14, PI-19 |PA-02, PA-06, PA-08, PA-13, PA-20–PA-22 |
| **RF-04.03** (Metadatos trazabilidad) |PU-09, PU-10, PU-31, PU-55, PU-56 |PI-04, PI-19 |PA-02, PA-03, PA-22 |
| **RF-04.04** (Archivos y SHA-256) |PU-14, PU-15, PU-16, PU-17, PU-18, PU-38, PU-39, PU-45, PU-65 |PI-04, PI-10, PI-18, PI-20, PI-23 |PA-04, PA-16, PA-23 |
| **RF-04.05** (Cadena de custodia) |PU-20, PU-21, PU-22, PU-23, PU-39, PU-45, PU-52, PU-54, PU-55, PU-60–PU-62, PU-65 |PI-04, PI-05, PI-06, PI-09, PI-10, PI-16, PI-18, PI-19, PI-23 |PA-05, PA-16, PA-18, PA-19, PA-21, PA-23 |
| **RF-04.06** (Relaciones y etiquetas) |PU-24, PU-25, PU-26, PU-40, PU-48, PU-65 |PI-04, PI-08, PI-22, PI-23 |PA-03, PA-15, PA-23 |
| **RF-04.07** (Búsqueda y filtros) |PU-27, PU-41, PU-48, PU-66 |PI-04, PI-17, PI-19 |PA-07, PA-21 |
| **RF-04.08** (Formularios dinámicos) |PU-28, PU-35, PU-36, PU-37, PU-50, PU-51, PU-52, PU-53, PU-54, PU-55–PU-62, PU-66 |PI-03, PI-14, PI-16, PI-17, PI-19, PI-20 |PA-06, PA-13, PA-17, PA-18, PA-19–PA-23 |
| **RNF-04.01** (Autenticación/autorización) |PU-01, PU-02, PU-03, PU-12, PU-13, PU-15, PU-31, PU-32, PU-33, PU-42, PU-43, PU-44, PU-45, PU-47, PU-49, PU-55, PU-63, PU-64, PU-66 |PI-11, PI-13, PI-15, PI-18, PI-19–PI-21 |PA-09, PA-11, PA-12, PA-14, PA-16, PA-23 |
| **RNF-04.02** (Entradas y archivos seguros) |PU-08, PU-11, PU-14, PU-16, PU-17, PU-18, PU-19, PU-27, PU-51, PU-55–PU-61 |PI-10, PI-19 |PA-08, PA-20–PA-22 |
| **RNF-04.03** (Auditoría) |PU-20, PU-21, PU-30, PU-45, PU-47, PU-52, PU-55, PU-61, PU-65 |PI-04, PI-09, PI-10, PI-16, PI-18, PI-19, PI-22, PI-23 |PA-05, PA-16, PA-23 |
| **RNF-04.04** (Respuestas) |PU-30, PU-46, PU-50, PU-62 |PI-13, PI-14, PI-20 |PA-08, PA-14, PA-17, PA-19 |
| **RNF-04.05** (Privacidad/datos ficticios) |PU-33, PU-42, PU-43, PU-48, PU-49, PU-55, PU-60, PU-63, PU-64, PU-66 |PI-13, PI-15, PI-17, PI-19, PI-21 |PA-14, PA-16, PA-21, PA-22 |
| **RNF-04.06** (Usabilidad) | — | — | PA-01 a PA-23 (según variante) |
| **RNF-04.07** (Contrato verificable) |PU-46, PU-50, PU-51, PU-52, PU-58–PU-62 |PI-11, PI-13, PI-14, PI-20 |PA-14, PA-17, PA-19–PA-23 |
| **Integración E3 / HU-08** | PU-29, PU-45 | PI-07, PI-12, PI-18 | PA-16 |
| **Integración E8** | PU-29 | PI-07, PI-12 | — |
| **Integración E5 / HU-10** | PU-28, PU-35, PU-36, PU-37, PU-50 a PU-54 | PI-14, PI-16, PI-17 | PA-13, PA-17, PA-18 |
| **Integración E9 / HU-09** | PU-42, PU-43, PU-44, PU-47 | PI-13, PI-17 | PA-14 |
| **Integración E10 / HU-08** | PU-63, PU-64 | PI-21 (A definida; B condicionada) | — |
| **Integración E7** | PU-45, PU-48, PU-49 | PI-15 (A aplicable; B NO APLICA), PI-17 (condicionada) | PA-16 |

### 8.1 Trazabilidad de criterios añadidos en la ronda v0.3

Los CA se identifican junto con su historia HU porque su numeración es local a cada historia. Las correspondencias son diseño de verificación, no pruebas realizadas.

| Criterio de aceptación | Casos previstos |
| --- | --- |
| HU-01/CA-04 | PU-45, PU-49, PI-15 A, PA-16 |
| HU-02/CA-04; CAT-03 | PU-37, PA-13 |
| HU-03/CA-04; MD-06 | PU-32, PU-45, PU-49, PI-18, PA-09, PA-16 |
| HU-03/CA-05 | PU-15, PU-16, PU-38, PI-18, PA-04, PA-16 |
| HU-04/CA-04 | PU-30, PU-45, PI-18, PA-16 |
| HU-10/CA-06; CAT-09 | PU-28, PU-50, PI-14 |
| HU-10/CA-07; CAT-04, CAT-10 | PU-35, PU-36, PU-51, PI-14, PA-13 |
| HU-10/CA-08; CAT-11; MD-10 | PU-52, PI-16, PA-17 |
| HU-10/CA-09; CAT-12; MD-11 | PU-53, PU-54, PI-16, PA-17, PA-18 |
| MD-12 | PU-54, PI-17, PA-18 |

La política de datos ficticios RNF-04.05 aplica a todas las pruebas, no es una certificación legal. La validación formal OpenAPI y la prueba del contrato generado son pasos de PU-46; las verificaciones estáticas ya realizadas sobre el JSON no equivalen a su aprobación.

### 8.2 Trazabilidad v0.4: criterios y auditoría

Se complementa la matriz anterior sin renumerar historias, criterios CAT/MD ni acuerdos M01–M29. Los identificadores A01–A07 y MO01–MO05 siguientes son hallazgos de la auditoría local 4e61b4a, no los acuerdos Axx de la minuta. La confirmación posterior de SIN_REFERENCIA por ambos compañeros se registra como conformidad funcional; no como implementación cerrada.

| Criterios de aceptación | Pruebas previstas | Adecuaciones |
| --- | --- | --- |
| CAT-01/02/03; HU-10 CA-01/04; MD-01/09 | PU-07/35/37/57, PI-03/14, PA-13 | M08, M10, M12 |
| CAT-04/10/15; HU-10 CA-02/07/14; MD-09/13 | PU-36/51/55/56/57/61, PI-14/19, PA-13/22 | M10–M13 |
| CAT-05/09/16; HU-10 CA-03/06/15; MD-14 | PU-28/50/53/58/59, PI-14, PA-13/17/20 | M09–M13 |
| CAT-06/07; HU-10 CA-05; MD-05/06 | PU-08/32/38/45/49, PI-10/18, PA-08/12/16 | M03, M07, M14, M17 |
| CAT-08; HU-09 CA-01–05; MD-08/12 | PU-42–44/47/63/64/66, PI-13/17/21, PA-14 | M05/06/18/19 |
| CAT-11/13; HU-10 CA-08/09/10/12; MD-10/14 | PU-52/53/59/60, PI-16/19, PA-17/18/20/21 | M09/10/13 |
| CAT-12/14/18; HU-10 CA-11/13/17; MD-11/12/14 | PU-54/60/61/62/66, PI-10/16/17/19, PA-18/21 | M09/11/13/18 |
| CAT-17; HU-10 CA-16; MD-16 | PU-46/53/59/62, PI-20, PA-17/19/20/23 | M13/21–24/29 |
| HU-08 CA-01/02; MD-07 | PU-29, PI-07/12 | M15/16 |
| HU-08 CA-03/04/05; MD-15 | PU-63/64, PI-21 | M05/19 |
| HU-04, HU-05; MD-02/03/04/16 | PU-20–26/39/40/65, PI-05/06/08–10/20/22/23, PA-05/15/23 | M04/20/24/28 |

| Hallazgo | Regresión mínima prevista | Condición de cierre |
| --- | --- | --- |
| A01 institucionales restantes | PU-55/56, PI-19, PA-22 | Clasificación y valores confiables homologados |
| A02 equivalencias/validación | PU-36/51/57, PI-14, PA-13 | Definiciones compatibles, sin texto por defecto |
| A03 principal semántico | PU-37/57/58, PI-14 | Principal correcto en cada clave |
| A04 proyecciones 7→9 | PU-35/57, PI-14 | Proyecciones y nombres verificados |
| A05 completitud/vigencia/legado | PU-50/53/58/59, PI-14/16 | Identidad, activa y versión validadas |
| A06 corrupción/identidad local | PU-54/60, PI-16/19, PA-18/21 | No confundir corrupción/ausencia; local sin IDs ficticios |
| A07 protección histórica | PU-52/55/61, PI-19, PA-21 | Comparación estricta, ocultos y metadatos protegidos |
| MO01 errores | PU-62, PA-19 | detail.codigo conservado y UI diferenciada |
| MO02 alta incompleta | PU-59, PA-20 | No enviar referencia inferida |
| MO03 identidad histórica | PU-54/58/60, PA-20 | Coincidencia estricta y bloqueo |
| MO04 fallback local | PU-54/60, PA-21 | No usar E5 para histórico local |
| MO05 contexto/presets | PU-55/56, PA-22 | Contexto prevalece; sin duplicación |
| H01/H02 T24 y pytest | PI-19/22/23 | Fixtures con Juan y ejecución PG aislada |
| E01–E03 consolidación/YAML/QA | PI-14/20/21, PA-23 | Router único y evidencia por mismo corte |

---

## 9. Gestión de defectos

Todo defecto detectado durante la ejecución de pruebas se documenta en el **Reporte de Pruebas** (`Reporte_Pruebas_Equipo4`) con un identificador secuencial (`DEF-XX`), descripción del fallo, causa raíz, corrección aplicada y verificación de regresión mediante la re-ejecución completa de `pytest` y Playwright.


## 10. Clasificación de ejecución y control de resultados

D = requisito definido, ejecutable cuando esté implementado y exista ambiente; P = infraestructura provisional E1, repetir con E2; C = condicionada a decisión o integración pendiente; N = variante NO APLICA por acuerdo. Son clases de diseño, no resultados. Las combinaciones separan variantes/fases: ejecutar las disponibles, registrar dependencia bloqueada sin aprobarla. PI-15 B sigue NO APLICA (consumo E7 directo positivo); PI-21 B y PU-64 son condicionadas, no NO APLICA. La fase de aislamiento E10 es aplicable desde ahora. La ausencia de API E5 no impide mocks y pruebas locales. Los casos sin columna Clase corresponden a D salvo dependencia expresa; autenticación provisional debe repetirse con E2.

| Nivel | Originales v0.1 | Añadidos v0.2 | Añadidos v0.3 | Añadidos v0.4 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| PU (unitarias/API) | 30 | 18 | 6 | 12 | 66 |
| PI (integración) | 7 | 8 | 3 | 5 | 23 |
| PA (aceptación UI) | 10 | 6 | 2 | 5 | 23 |
| Total | 47 | 32 | 11 | 22 | 112 |

Los 112 identificadores representan escenarios de diseño, no funciones pytest ni cantidad de ejecuciones parametrizadas. Se conservan los 90 IDs previos y se agregan 22. Estado inicial de los escenarios aplicables para el corte integrado objetivo: NO EJECUTADO; PI-15 variante B NO APLICA por acuerdo, otras dependencias C se registrarán BLOQUEADO cuando corresponda. No contabilizar no aplicables/bloqueados como aprobados. Las fases de un caso mixto se registran por separado; no declarar aprobado todo el ID si falta una variante aplicable. No modificar evidencia histórica para simular aprobación.

### 10.1 Orden de ejecución y prioridades

1. Aislar ambiente, confirmar commit central y E4, inventario/hash SQL, montar solo candidato consolidado (PI-01/02/03/11/20), verificar triggers y privilegios (PI-05/06/09). No usar BD ni volumen compartido; SQLite no acredita JSONB/INET/triggers/índices PostgreSQL.
2. Validar formalmente OpenAPI 3.1.0 con herramienta compatible; resolver refs y contrastar /openapi.json generado (PU-46/PI-20). El contrato publicado v1.3.0 conserva 19 rutas/21 operaciones incluida /health; JSON y 154 referencias comprobados estáticamente en cdeace9, sin validación formal acreditada. Registrar divergencias, no reemplazar contrato por generado incompleto.
3. Autenticación, permisos y aislamiento (PU-01/02/12/13/31–33/42–45/47/49/63, PI-13/15 A/18/21 A); repetir con E2 definitiva. E9 alcance lista/detalle, política incluir_contenido y delegado sin clave pendientes. E10 positivo condicionado a acuerdo e identificación/revocación, sin habilitar por simulación.
4. Alta/edición/bajas, custodia y archivos: probar versiones/orden, rechazo/rollback/compensación (PU-39/55/60–62/65, PI-04/10/16/19/23). Continuar con T24 (PI-08/22) y conteos/filtros E3/E8 (PI-07/12).
5. Ejecutar E5 simulado y local (PU-28/35–37/50–62/66), siete proyecciones, históricos, contexto, errores; repetir con YAML/API real (PI-14). Revisar separación E7/E9 (PI-17) coordinando responsables. 
6. UI/build/Playwright del mismo corte, PA-01–PA-23, en particular PA-19–23 y lectura sensible. Registrar consola y pruebas de integración, repetir regresión tras correcciones.

No habilitar E10 ni abrir PR definitivo por auditoría estática. Faltan YAML/API E5, clasificación de institucionales, equivalencias, representación de referencia dañada/legado, etiquetas/fechas/zona horaria, servicio común de custodia, autenticación y consolidación. Los criterios de versión/orden, los tres institucionales y SIN_REFERENCIA cuentan con acuerdos funcionales/internos posteriores; no reabrirlos como si fueran pendientes de decisión, sí de implementación/prueba. La cobertura >=80% es meta original, no porcentaje obtenido.

### 10.2 Inventario de evidencia histórica (no resultados de v0.4)

| Fuente / corte | Resultado o inventario | Alcance y limitación |
| --- | --- | --- |
| Juan, evidencia publicada 79de2da sobre central cad15b9 | 100 passed Capturista SQLite; 136 passed/12 skipped/10 warnings suite; 38/38 comprobaciones PostgreSQL 16.15 | Registros históricos, no reproducidos en esta revisión ni del corte integrado actual. |
| E1, parche de pruebas ranking E6/E8 | 38 pruebas aprobadas reportadas por E1 | No confundir incidencia ajena ni resultado de infraestructura con QA E4. |
| Arturo, corte anterior | 14 passed reportados en PostgreSQL 16 desechable y E5 simulado | No acreditan candidato reciente. |
| Arturo, 4e61b4a | 6 funciones evidencias + 23 funciones plantillas, dos parametrizaciones binarias: 31 casos previstos por conteo estático | Afirma que anteriores pasan; falta salida pytest del mismo commit/entorno. |
| Moi, 9ef0cf3/4d46f14/5567ca2 | Revisión estática favorable con observaciones MO01–MO05 | Sin build/Playwright integrado acreditado en este corte. |
| Héctor, T24 | 20 casos previstos, fixtures comunes pendientes | Coordinar con Juan; no son 20 IDs nuevos del plan. |
| OpenAPI v1.3.0, cdeace9 | Parseo JSON, conservación 19 rutas/21 operaciones y 154 refs locales comprobados | Falta validador formal y comparación runtime. |

### 10.3 Registro de ejecución y responsables

Para cada caso y variante: ID, versión de plan/contrato, fecha/zona horaria, responsable, commit E4/central/E5 si aplica, ambiente y versiones, migraciones/hash, comando, fixtures y datos ficticios, precondición, resultado esperado/obtenido, estado (APROBADO, FALLIDO, BLOQUEADO, NO APLICA por acuerdo, NO EJECUTADO), evidencia sanitizada y defecto/dependencia asociado. Si se ejecuta una prueba de rechazo, comparar estado/versión/custodia antes/después y ausencia de éxito falso. No registrar JWT, claves reales ni datos personales.

| Área | Coordinación prevista (no reasignación unilateral) |
| --- | --- |
| Backend plantillas/evidencia | Arturo, con Moi para contrato y pruebas de contexto |
| Frontend, cliente y Playwright | Moi, con Arturo para errores y flujos |
| Entorno central, auth y fixtures | Juan, con E1/E2 y Héctor |
| T24, trazabilidad, plan y coordinación QA | Héctor, con Juan para conftest.py y equipo para consolidación |
| Pruebas E3/E5/E7/E8/E9/E10 | Responsables de módulos correspondientes y E4; E10 positivo condicionado |

Plantilla de registro (ejemplo de campos, no resultado): ID/variante | fecha | responsable | commit | entorno/contrato | comando/fixture | esperado | obtenido | estado | evidencia | DEF/dependencia. Registrar también cantidades recogidas por pytest (collected, passed, failed, skipped, warnings), cobertura de sentencias y suite UI por separado; no mezclar con 112 IDs. Reportar porcentaje solo con denominador explícito de variantes aplicables planificadas/ejecutadas y bloqueadas visibles; no excluir pendientes para inflar aprobación.

## 11. Referencias y control de versión

- [Contrato OpenAPI v1.3.0](../04_integracion/openapi_eq04.json) y [notas](../04_integracion/NOTAS_CONTRATO_EQ04.md).
- [Requerimientos e historias v0.4](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md), [catálogo v0.4](../02_requerimientos/catalogo_de_tipos_de_entidades.md), [modelo de datos v0.4](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md).
- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql).
- [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.3.docx), [minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx) y [matriz de adecuaciones](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx).
- [PR #22 E8](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/22), revisión estática b9ebd471; no prueba integrada.
- [PR #14 E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/14), revisión bd6778e anterior a las nuevas rutas declaradas; YAML exacto pendiente.
- [OpenAPI E7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/main/docs/eq07_openapi_consultor.yaml), interfaz propia, sin consumo directo E4 por acuerdo.
- v0.1: 47 escenarios. v0.2: conserva identificadores originales, amplía a 79 escenarios, incorpora seguridad e integración y separa pruebas condicionadas. v0.3: conserva 79 IDs y añade 11 (90 total); incorpora acuerdos E3/E5/E7, revisión E8, trazabilidad de criterios nuevos, corrección de inventario de migraciones y variante PI-15 B NO APLICA. No se modificaron código ni migraciones ni se ejecutaron pruebas.

- v0.4 (07/12/2026): conserva los 90 IDs, actualiza criterios previos y añade 12 PU, 5 PI y 5 PA (112 total); cubre contrato v1.3.0, confirmación funcional SIN_REFERENCIA, contexto, históricos, errores, proyecciones, E10 condicionado, versión/orden y consolidación/T24. La numeración nueva es una decisión documental para separar regresiones; no amplía requisitos ni habilita funciones pendientes.
- [Plan v0.3 anterior, blob ad3e83d](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/9a4b11754142ac874e1dc592ff7d9fad7606f161/docs/05_pruebas/plan_de_pruebas.md).
- [OpenAPI v1.3.0, cdeace9](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/cdeace92537d78938049ed34f43a89bf5b5e8099/docs/04_integracion/openapi_eq04.json), [notas 9a4b117](../04_integracion/NOTAS_CONTRATO_EQ04.md), [notas T24](../04_integracion/NOTAS_TAREA24_RF0406.md).
- [Modelo v0.4 publicado en corte 455bc16](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md), secciones 3.6 y 8; [candidato Arturo–Moi 4e61b4a](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e).
- [Evidencia histórica Juan](../../evidencias_pruebas/COMANDOS_Y_ENTORNO.md), [incidencia E6/E8](../../evidencias_pruebas/Incidencia_test_ranking_herramientas_E6.md). No nuevas ejecuciones.

Nota de consistencia: M09 de matriz v0.4 apunta por error a cap_tipos_entidad.atributos; ubicación lógica prevista es evidencias.atributos._plantilla. Mantener SQL aprobado (blob 318cf28a80048df378b0e9ff5fb8cb77e1634403). No se altera matriz, código, migraciones, repositorio central ni evidencia histórica en esta actualización.
