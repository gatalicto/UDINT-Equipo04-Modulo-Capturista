# Plan de Pruebas y Diseño de Casos de Prueba

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar    
**Actividad del cronograma:** Tarea 18  
**Versión:** 0.3 — 6 de diciembre de 2026  
**Estado:** diseño actualizado con acuerdos E3/E5/E7, revisión estática E8 y contrato objetivo v1.2.0; no ejecutado contra la integración central. Extensiones candidatas de plantillas y autenticación definitiva sujetas a homologación.

---

## 1. Objetivo y alcance

El presente plan establece la estrategia, el ambiente, los criterios de calidad y el catálogo completo de casos de prueba para verificar y validar el **Módulo Capturista: casos asignados y evidencia** (implementación independiente como referencia histórica; objetivo: backend y frontend integrados de UDINT).

### 1.1 Elementos bajo prueba
- **Backend (Python + FastAPI + SQLAlchemy):** Endpoints bajo `/api/v1/capturista/...`, validación de los 12 tipos de entidad OSINT, seguridad JWT/RBAC, carga y verificación de archivos con hash SHA-256, cadena de custodia inmutable, relaciones entre entidades, etiquetas, búsqueda paginada y resumen E3, consulta directa de tablas E8 y consultas delegadas E9; adaptación de plantillas E5, trazabilidad de definición efectiva y control de lecturas sensibles de INVESTIGADOR y denegación directa de CONSULTOR.
- **Base de datos (PostgreSQL 16):** Migración `V202611250401__eq04_capturista_evidencias.sql` a ejecutar sobre las migraciones centrales vigentes y sus dependencias, incluyendo tablas `cap_*`, restricciones `CHECK`, llaves foráneas `ON DELETE RESTRICT` y triggers de inmutabilidad.
- **Frontend (React + Vite + Tailwind CSS):** Pantallas *Casos asignados* y *Detalle de caso*, formularios dinámicos, panel de evidencia, verificación visual de SHA-256, cadena de custodia, grafo de relaciones y responsividad móvil.

### 1.2 Dependencias y exclusiones de esta iteración
- E1: autenticación provisional disponible para pruebas controladas; no equivale a autenticación definitiva de E2.
- E2: emisión, revocación, rol vigente y credenciales definitivas pendientes de integración. No acreditar seguridad final con simulaciones.
- E3: lectura sensible de custodia, verificación SHA-256 y descarga aprobada para CAPTURISTA con asignación activa INVESTIGADOR; sin escritura por ese rol contextual. Probar también casos de solo lectura, revocación y auditoría.
- E5: ALIAS con/sin plataforma, equivalencias, campos múltiples, listado/detalle con JWT y conservación de versión efectiva acordados. Probar con fixtures de las siete plantillas y respuestas declaradas; consumo real condicionado a implementación y revisión del YAML exacto. Almacenamiento, protocolo de referencia/cambio de versión y recuperación histórica pendientes.
- E7: denegación directa de CONSULTOR por acuerdo mutuo, incluso con asignación INVESTIGADOR; su consulta se realiza mediante vistas y API propias. La variante positiva de consumo directo E4 es NO APLICA por acuerdo; las negativas siguen siendo obligatorias. Compatibilidad de vistas con metadatos JSONB, si se aprueban, es una prueba técnica condicionada, no reapertura del alcance.
- E8: PR #22 revisado estáticamente (b9ebd471), con consumo directo de evidencias/tipos/adjuntos activos; pruebas de conteo en PostgreSQL pendientes.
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
- **Escenario base unitario:** casos ficticios 0001/0002 asignados al capturista 2, 0003 asignado a otro, 0004 cerrado asignado al capturista 2; agregar 0005 EN PAUSA, 0006 con asignación INVESTIGADOR únicamente y 0007 con asignación inactiva. Crear usuarios válidos conforme a usuarios/roles de E2, incluido administrador sin asignación y CONSULTOR con y sin asignación contextual INVESTIGADOR; asignar 0005 al capturista 2 como CAPTURISTA, 0006 como INVESTIGADOR y 0007 como asignación revocada. Para pruebas sensibles incluir casos de solo lectura con asignación INVESTIGADOR activa, archivos íntegros/alterados/ausentes y casos de otro usuario. Directorio temporal aislado. Congelar reloj o controlar fechas para repetir pruebas. Fixtures E5 con versiones distintas, sin tokens reales; registrar la versión/hash de las definiciones usadas.

---

## 4. Criterios de entrada, salida y suspensión

- **Criterios de entrada:** Migración `V202611250401` lista, contrato objetivo `openapi_eq04.json` v1.2.0 actualizado, código formateado con `black`/`ruff` sin errores de sintaxis y ambiente local configurado con `.env`.
- **Criterios de salida:** aprobar todos los casos aplicables PU-01 a PU-54, PI-01 a PI-18 y PA-01 a PA-18; cobertura de sentencias >=80 % como meta original, cero defectos críticos o de seguridad abiertos. No contar casos bloqueados como aprobados ni reducir el denominador sin justificación. La liberación final exige pruebas de autenticación real, contrato y entorno integrado; las variantes fuera de alcance solo se excluyen con acuerdo documentado (E7 consumo directo positivo y E10 consumo pospuesto). Las variantes C pendientes no se cuentan como aprobadas; los criterios necesarios para liberar el módulo requieren resolver su dependencia, implementar y probar.
- **Criterios de suspensión:** Fallo en migraciones compartidas, pérdida de trazabilidad, exposición de datos, autenticación insegura o vulneración de integridad; suspender escenarios afectados, registrar defecto y retomar tras corrección.

---

## 5. Diseño de Casos de Prueba Unitarias/API (`PU-01` a `PU-54`)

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
| **PU-28** | RF-04.08 | Adaptador de plantillas del Equipo 5 | Fixtures de listado/detalle declarados por E5, definición compatible/incompatible y caída/timeout; sin llamar servicio real. | Normaliza según catálogo v0.3; fallback local para usuario autorizado si falta, falla o es incompatible, sin invalidar registros previos ni conceder autorización. PU-50 comprueba interfaz y errores. |
| **PU-29** | Integración | Resumen E3 y estadísticas propias | `GET /casos/{id}/resumen` y `GET /estadisticas` con distintos roles. | Cumple estructura E3; estadísticas solo ADMINISTRADOR según propuesta conservadora (confirmación interna pendiente). E8 consulta SQL, no requiere este endpoint. |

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
| PU-39 | RF-04.05 | Versión al cargar archivo | Registrar alta, carga, modificación y baja | Siempre registrar CARGA_ARCHIVO; secuencia exacta de versión pendiente de decisión interna; edición y baja incrementan. | C |
| PU-40 | RF-04.06 | Baja relación y grafo activo | Dar de baja arista; desactivar un extremo; consultar grafo | No mostrar aristas inactivas ni extremos dados de baja; registrar custodia de ambos extremos en baja de relación. | D |
| PU-41 | RF-04.07 | Paginación y límites | page=0, limit=101, desde>hasta, filtros combinados e incluir_bajas | 422 límites/rango inválidos; 20 por defecto y máximo 100; exclusión de bajas por defecto. Zona horaria de límite diario por definir. | D |
| PU-42 | HU-09 / RNF-04.01 | Consulta E9 autorizada | JWT de usuario asignado + clave activa evidencias:leer; lista true/false y detalle | 200; true añade atributos y notas; false conserva resumen; no binarios ni clave_almacenamiento. | P |
| PU-43 | HU-09 / RNF-04.01 | Credenciales E9 inválidas | Clave sola, JWT inválido, clave inválida/expirada, alcance incorrecto, usuario sin caso | Denegar 401/403 según causa y dependencia; nunca fallback a JWT si clave presentada inválida; sin contenido. Falta de clave con true: rechazo propuesto, pendiente de confirmar. | P/C |
| PU-44 | HU-09 / RNF-04.01 | Delegación y autenticación definitiva | Repetir doble credencial con E2; llamada delegada sin clave identificada; revocación o cambio de rol | Denegar sesión revocada/inactiva, rol sin permiso o delegación identificada sin clave. No afirmar que JWT humano y delegado sean distinguibles sin mecanismo acordado. | C |
| PU-45 | RF-04.01 / RF-04.04 / RF-04.05 / RNF-04.01 / HU-03 CA-04 / HU-04 CA-04 | Lecturas sensibles INVESTIGADOR y denegación E7 | CAPTURISTA con asignación INVESTIGADOR activa consulta custodia/verificación/descarga de archivo íntegro del caso asignado, incluso EN PAUSA/CERRADO; repetir en otro caso, con asignación revocada y CONSULTOR incluso con asignación INVESTIGADOR | 200 para las tres lecturas autorizadas; 403 en variantes no autorizadas, sin contenido. Custodia consultada se audita; verificación/descarga registran movimientos existentes y auditoría con actor real. No cambia evidencia/version ni habilita escritura; repetir PU-32. | D |
| PU-46 | RNF-04.04 / RNF-04.07 | Esquema de respuesta | Validar éxito, errores 401/403/404/409/422, descarga binaria, JSON OpenAPI y /health central | Éxito envelope, error detail textual/arreglo, archivo binario con hash; rutas y esquemas coherentes; health central no duplicado. | D |
| PU-47 | RNF-04.01 / RNF-04.03 | No escribir con API Key | Intentar mutación con solo clave y con JWT+clave en contexto delegado | Denegar; no modificar datos ni registrar éxito; auditoría de rechazo según política. | P |
| PU-48 | RF-04.06 / RF-04.07 | Etiquetas y no inferencia | Consultar catálogo, filtros, grafos y totales de otro caso | Sin asociaciones, conteos ni datos ajenos; visibilidad del nombre de etiqueta global sujeta a decisión interna. | D/C |

### 5.8 Escenarios adicionales v0.3

| ID | Req. | Escenario | Datos / procedimiento | Resultado esperado | Clase |
| --- | --- | --- | --- | --- | --- |
| PU-49 | HU-01 CA-04 / RNF-04.01 / MD-06 | Denegación directa CONSULTOR | JWT CONSULTOR válido; con y sin asignación INVESTIGADOR activa. Parametrizar 20 operaciones E4, con recursos existentes y entradas válidas, incluido intento de lista/detalle con doble credencial E9. Excluir /health de E1. | 403 en todos los accesos directos con credenciales válidas y rol incompatible, sin datos, binarios, conteos ni mutaciones. No exigir acceso positivo directo; no alterar política propia de E7. | D |
| PU-50 | RF-04.08 / CAT-09 / HU-10 CA-06 | Adaptador de listado/detalle E5 | Mock HTTP de GET /api/v1/plantillas con filtros opcionales tipo_entidad y activa, total/data con id,nombre,tipo_entidad,version,activa; GET /api/v1/plantillas/{id} con campos[]; JWT ficticio, 401/404 {error,codigo}, timeout y respuesta incompatible. | Usa JWT solo hacia servicio confiable configurado, obtiene id real, valida respuesta y transforma; traduce errores al contrato E4 cuando corresponda, no autoriza por fallback ni cambia evidencia histórica. Prueba con fixture, no acredita API real; detalles exactos del YAML quedan condicionados. | D/C |
| PU-51 | RF-04.08 / CAT-10 / HU-10 CA-07 | Opciones y metadatos de formulario | Lista con pares valor/etiqueta, opciones null en otros tipos; multiple=true, regex compatible, campos ocultos/solo lectura y contexto/identidad enviados por cliente. | Mantiene equivalencias y valores/etiquetas, valida arreglos, no ejecuta regex externa arbitraria ni permite sobrescribir campos de servidor; separa vínculos/evidencias. Variante de opciones_detalle y propiedades candidatas condicionada a homologación con Arturo/Moisés y YAML. | D/C |
| PU-52 | RF-04.08 / CAT-11 / HU-10 CA-08 / MD-10 | Referencia efectiva y protección de metadatos | Alta con definición E5 validada; alta local; referencia inventada o incompatible; intento de enviar _plantilla en atributos si se adopta JSONB. | Identidad y versión reales de definición persistidas por backend, distintas de version de evidencia=1; local sin versión E5. Rechaza manipulación y no guarda evidencia ni custodia de éxito si falla validación. Formato referencia_plantilla, tipos y persistencia condicionados. | C |
| PU-53 | CAT-11 / CAT-12 / HU-10 CA-09 / MD-11 | Cambio de plantilla durante captura | Formulario de versión A y respuesta E5 versión B antes de guardar; intentar referencia obsoleta/inventada. | No guardar silenciosamente con B ni registrar éxito. Si se adopta protocolo candidato, 409 y recarga; alternativa histórica requiere definición autorizada verificable. No forzar 409 como acuerdo cerrado. | C |
| PU-54 | CAT-12 / HU-10 CA-09 / MD-11 / MD-12 | Lectura y edición histórica | Evidencia anterior sin referencia, captura local y con versión E5 anterior; plantilla actual incompatible/ausente; edición ordinaria con atributos válidos. | Lectura conserva valores y no inventa origen/version; no eliminar atributos previos ni alterar referencia al editar. Si no es posible validar edición, no modificar. Variante de recuperación histórica, edición y exclusión de metadatos internos condicionada a diseño; lectura sin pérdida definida. | D/C |

---

## 6. Diseño de Casos de Prueba de Integración con PostgreSQL (`PI-01` a `PI-18`)

Se ejecutan sobre una instancia limpia de **PostgreSQL 16** (BD de pruebas desechable) aplicando en orden las migraciones oficiales vigentes del commit central seleccionado, incluyendo las dependencias E1/E2/E3 y `V202611250401__eq04_capturista_evidencias.sql`. Registrar inventario exacto, orden, commit y hashes; no fijar un número antiguo de migraciones ni afirmar que ya se ejecutaron. Si se prueba la infraestructura Docker, usar volumen nuevo exclusivo de pruebas, no eliminar el volumen compartido.

| ID | Verificación de integración | Procedimiento | Criterio de aprobación |
| :--- | :--- | :--- | :--- |
| **PI-01** | Ejecución encadenada de migraciones | Aplicar desde cero las migraciones centrales vigentes en orden de dependencias, incluida V202611250401; documentar inventario y commit. | Creación completa de tablas, índices, FKs y triggers sin errores. |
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
| PI-09 | Custodia y auditoría inmutables | Inspeccionar triggers efectivos de ambas tablas en migraciones centrales seleccionadas; UPDATE/DELETE de filas existentes con savepoints en BD aislada; revisar privilegio TRUNCATE del usuario de aplicación | Rechazo de cambios históricos y ausencia de privilegios destructivos de aplicación; si falta protección de auditoría central registrar defecto/dependencia E1, no asumir existencia de trigger ni corregirlo unilateralmente. No ejecutar sobre BD compartida. | D |
| PI-10 | Atomicidad de cambios y archivos | Inducir fallo de inserción de custodia o auditoría tras mutación y fallo de BD durante carga | Rollback de cambios; limpieza/compensación de binarios y temporales; sin éxito falso. | D |
| PI-11 | Homologación ORM y dependencias | Arrancar backend con siete modelos propios y tablas compartidas reales; comprobar FK, tipos, usuarios semilla válidos | Sin tablas duplicadas ni creación local de tablas ajenas; migración aprobada idéntica; integración con Base/get_db. | D |
| PI-12 | Resumen y reportes E3/E8 | Caso vacío y caso con varios archivos/relaciones, evidencias/adjuntos inactivos y dos usuarios (autor de evidencia distinto del usuario de carga); rangos de fechas y filtros. Ejecutar consultas reales del commit E8 integrado, tomando PR #22 b9ebd471 como revisión estática de referencia. | Resumen con ceros/null/arreglos vacíos; conteos distintos exactos, sin multiplicación por joins. E8 agrupa archivos según autor de evidencia en revisión citada; estadísticas propias E4 por usuario de carga, no equipararlos. archivos_sha256 cuenta registros con hash, no verifica bytes. Ejecución E8 real condicionada a disponibilidad de código integrado; fixtures SQL no equivalen a integración. | D/C |
| PI-13 | Autenticación y RAG E9 | API en entorno compartido de prueba con E1 provisional, luego E2; repetir PU-42 a PU-44/47 | Sin filtración entre casos, clave sola no autoriza, revocación/cambio rol en E2. Prueba final condicionada. | P/C |
| PI-14 | E5 y compatibilidad | Tras recibir/revisar YAML exacto y disponer de servicio E5, consumir listado/detalle con JWT y filtros; probar caída, 401/404, equivalencias acordadas, múltiples, referencia efectiva y lectura anterior. Prism sin /api/v1 según E5 como prueba de contrato separada, no backend real. | Mapeo/fallback consistentes y sin pérdida de datos; guardar versión efectiva cuando se implemente. Prueba real condicionada a API/YAML y diseño de versionamiento; no afirmar que PR #14 anterior ya sirve las rutas nuevas. | C |
| PI-15 | Exclusión de consumo directo E7 (ID conservado) | Variante A: CONSULTOR con JWT vigente, con/sin asignación contextual, intenta API E4; repetir PU-49 sobre integración real y filtros/grafos/totales. Variante B histórica: acceso positivo directo con vigencia, campos y máscaras E7. | A: 403, sin fuga ni mutación; sigue aplicable. B: NO APLICA por acuerdo mutuo E7 del 6 de diciembre; no se exige acceso positivo E4. Consulta propia E7 no se sustituye ni se certifica en esta prueba; compatibilidad de vistas se cubre condicionalmente en PI-17. | D/N |
| PI-16 | Persistencia de referencia y custodia (MD-10/11) | En PostgreSQL desechable con persistencia acordada: alta E5/local, edición ordinaria, referencia manipulada/cambio de definición; si se autoriza migración de definición, ejecutar con motivo. Inducir fallo de auditoría/custodia y repetir. | Referencia efectiva conservada, version de evidencia independiente, custodia antes/después y actor real; edición inválida no altera datos; rollback íntegro ante fallo. No cambiar SQL aprobado salvo migración futura coordinada; diseño pendiente. | C |
| PI-17 | Metadatos reservados y consumidores (MD-12) | Si se adopta JSONB reservado, sembrar atributos de negocio y _plantilla; probar búsqueda q por valores técnicos, lista/detalle E4/E9, vistas y máscaras E7 en BD desechable con permisos ficticios; comparar registros anteriores y conteos. | No fugas ni coincidencias técnicas no deseadas, no pérdida de atributos, respetar permisos/máscaras; cambios requeridos en vistas ajenas se coordinan. Si se elige otra persistencia, ajustar variante al diseño y documentar la exclusión específica, no eliminar verificación de no fuga. | C |
| PI-18 | Lecturas sensibles E3 sobre PostgreSQL (MD-06) | Ejecutar PU-45 con actor/roles/asignaciones reales, archivo íntegro/alterado/ausente, caso EN PAUSA/CERRADO y revocación. Comprobar estado antes/después y bitácora/custodia. | Lecturas autorizadas 200 (verificación alterada 200 integro=false, descarga alterada 409, ausente 410); denegaciones 403 sin entrega. Actor real y eventos correspondientes, sin mutar datos ni versión de evidencia. Repetir con autenticación definitiva E2 antes de liberar. | D/P |

---

## 7. Diseño de Casos de Prueba de Aceptación de Interfaz (`PA-01` a `PA-18`)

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
| **PA-09** | Vista de solo lectura para Investigador | Autenticar CAPTURISTA con asignación contextual INVESTIGADOR únicamente y abrir caso asignado. | Muestra aviso de solo lectura y oculta todos los controles de escritura; conserva controles de lectura sensible autorizados, incluidos custodia, verificación y descarga. |
| **PA-10** | Adaptabilidad móvil (390 px) | Redimensionar viewport a `390px` de ancho. | La lista de casos y paneles se adaptan sin desbordamiento horizontal. |

### 7.1 Escenarios adicionales

| ID | Escenario | Pasos | Criterio de aceptación | Clase |
| --- | --- | --- | --- | --- |
| PA-11 | Administrador sin asignación | Abrir lista global y capturar en expediente abierto | Acceso permitido y autoría real; no mostrar asignaciones ficticias. | D |
| PA-12 | Expedientes de solo lectura | Abrir EN PAUSA/CERRADO como administrador y capturista | Ocultar/deshabilitar todos los controles de escritura; API también deniega aunque se fuerce petición. | D |
| PA-13 | Formularios E5 y fallback | Elegir tipo compatible y local; simular indisponibilidad; probar campos múltiples, pares valor/etiqueta y ALIAS sin plataforma | Formulario coherente, selección por valor y etiqueta visible, arreglos correctos y fallback autorizado; ALIAS sin plataforma no exige dato ficticio. Formato de extensiones candidatas y consumo real condicionados. | D/C |
| PA-14 | Errores de sesión y permisos | Expirar token, revocar asignación y provocar 422 | Mensajes comprensibles desde detail; no mostrar datos ajenos ni confirmar cambios fallidos. | P/C |
| PA-15 | Grafo y etiquetas tras bajas | Crear relación, etiquetar, retirar, dar de baja arista y actualizar | Vista refleja estado activo; conserva historial; sin nodos/aristas inactivos. | D |
| PA-16 | Lecturas sensibles por rol | Ingresar como CAPTURISTA con asignación INVESTIGADOR activa, abrir custodia/verificar/descargar archivo autorizado (también caso de solo lectura); luego revocar asignación y probar CONSULTOR directo incluso con asignación contextual. | Controles de lectura funcionan, escritura oculta/deshabilitada y API la deniega; errores claros ante hash alterado/ausencia. CONSULTOR no recibe datos ni acceso directo al módulo; consulta propia E7 fuera de este flujo. | D |
| PA-17 | Referencia y cambio de definición | Abrir formulario E5 versión A; guardar con A vigente y repetir con B publicada antes de guardar; elegir captura local. | Alta válida conserva referencia efectiva, cambio detectado sin alta falsa; protocolo candidato 409/recarga y presentación del mensaje pendientes de homologación; local no inventa versión E5. | C |
| PA-18 | Evidencias históricas y metadatos | Consultar evidencia previa y otra de plantilla antigua; intentar edición compatible y no compatible; inspeccionar formulario y respuesta. | Lectura sin pérdida ni metadatos internos como campos editables; si no se puede validar, no editar ni confirmar éxito. Edición/recuperación histórica y representación candidata condicionadas. | D/C |

---

## 8. Matriz de Trazabilidad (Requisitos → Pruebas)

| Requisito | Pruebas Unitarias | Pruebas de Integración | Pruebas de Aceptación |
| :--- | :--- | :--- | :--- |
| **RF-04.01** (Casos asignados) | PU-04, PU-05, PU-06, PU-31, PU-33, PU-45, PU-49 | PI-01, PI-11, PI-15, PI-18 | PA-01, PA-10, PA-11, PA-16 |
| **RF-04.02** (12 tipos de entidad) | PU-07, PU-08, PU-34, PU-37 | PI-03, PI-04, PI-14 | PA-02, PA-06, PA-08, PA-13 |
| **RF-04.03** (Metadatos trazabilidad) | PU-09, PU-10, PU-31 | PI-04 | PA-02, PA-03 |
| **RF-04.04** (Archivos y SHA-256) | PU-14, PU-15, PU-16, PU-17, PU-18, PU-38, PU-39, PU-45 | PI-04, PI-10, PI-18 | PA-04, PA-16 |
| **RF-04.05** (Cadena de custodia) | PU-20, PU-21, PU-22, PU-23, PU-39, PU-45, PU-52, PU-54 | PI-04, PI-05, PI-06, PI-09, PI-10, PI-16, PI-18 | PA-05, PA-16, PA-18 |
| **RF-04.06** (Relaciones y etiquetas) | PU-24, PU-25, PU-26, PU-40, PU-48 | PI-04, PI-08 | PA-03, PA-15 |
| **RF-04.07** (Búsqueda y filtros) | PU-27, PU-41, PU-48 | PI-04, PI-17 | PA-07 |
| **RF-04.08** (Formularios dinámicos) | PU-28, PU-35, PU-36, PU-37, PU-50, PU-51, PU-52, PU-53, PU-54 | PI-03, PI-14, PI-16, PI-17 | PA-06, PA-13, PA-17, PA-18 |
| **RNF-04.01** (Autenticación/autorización) | PU-01, PU-02, PU-03, PU-12, PU-13, PU-15, PU-31, PU-32, PU-33, PU-42, PU-43, PU-44, PU-45, PU-47, PU-49 | PI-11, PI-13, PI-15, PI-18 | PA-09, PA-11, PA-12, PA-14, PA-16 |
| **RNF-04.02** (Entradas y archivos seguros) | PU-08, PU-11, PU-14, PU-16, PU-17, PU-18, PU-19, PU-27, PU-51 | PI-10 | PA-08 |
| **RNF-04.03** (Auditoría) | PU-20, PU-21, PU-30, PU-45, PU-47, PU-52 | PI-04, PI-09, PI-10, PI-16, PI-18 | PA-05, PA-16 |
| **RNF-04.04** (Respuestas) | PU-30, PU-46, PU-50 | PI-13, PI-14 | PA-08, PA-14, PA-17 |
| **RNF-04.05** (Privacidad/datos ficticios) | PU-33, PU-42, PU-43, PU-48, PU-49 | PI-13, PI-15, PI-17 | PA-14, PA-16 |
| **RNF-04.06** (Usabilidad) | — | — | PA-01 a PA-18 (según variante) |
| **RNF-04.07** (Contrato verificable) | PU-46, PU-50, PU-51, PU-52 | PI-11, PI-13, PI-14 | PA-14, PA-17 |
| **Integración E3 / HU-08** | PU-29, PU-45 | PI-07, PI-12, PI-18 | PA-16 |
| **Integración E8** | PU-29 | PI-07, PI-12 | — |
| **Integración E5 / HU-10** | PU-28, PU-35, PU-36, PU-37, PU-50 a PU-54 | PI-14, PI-16, PI-17 | PA-13, PA-17, PA-18 |
| **Integración E9 / HU-09** | PU-42, PU-43, PU-44, PU-47 | PI-13, PI-17 | PA-14 |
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

---

## 9. Gestión de defectos

Todo defecto detectado durante la ejecución de pruebas se documenta en el **Reporte de Pruebas** (`Reporte_Pruebas_Equipo4`) con un identificador secuencial (`DEF-XX`), descripción del fallo, causa raíz, corrección aplicada y verificación de regresión mediante la re-ejecución completa de `pytest` y Playwright.


## 10. Clasificación de ejecución y control de resultados

D = requisito definido, ejecutable cuando esté implementado y exista ambiente; P = prueba con infraestructura provisional E1, repetir con E2; C = condicionada a decisión o integración pendiente; N = variante NO APLICA por acuerdo documentado. Estas clases no son resultados. Combinaciones D/C, P/C y D/P separan variantes o fases: ejecutar la parte definida/disponible y registrar la variante pendiente como bloqueada cuando se intente planificar/ejecutar sin dependencia satisfecha, no como aprobada. D/N en PI-15 conserva la variante A aplicable y la B excluida; no marcar todo el ID como NO APLICA. Casos históricos PU-01/02/03/15/30 deben adaptarse a autenticación compartida; PU-28/50/51 dependen de fixtures y PU-29 contiene una propuesta de permisos de estadísticas. PU-52/53, PI-16/17 y PA-17 requieren diseño técnico acordado; PU-54/PA-18 separan lectura definida de edición condicionada. La dependencia histórica E5 no bloquea probar ALIAS, equivalencias confirmadas ni permisos E3/E7. PI-04 y PA requieren backend integrado. No hay evidencia de ejecución nueva en esta revisión.

| Nivel | Originales v0.1 | Añadidos v0.2 | Añadidos v0.3 | Total |
| --- | ---: | ---: | ---: | ---: |
| PU (unitarias/API) | 30 | 18 | 6 | 54 |
| PI (integración) | 7 | 8 | 3 | 18 |
| PA (aceptación UI) | 10 | 6 | 2 | 18 |
| Total | 47 | 32 | 11 | 90 |

Los 90 identificadores representan escenarios de diseño, no cantidad de tests pytest ni ejecuciones parametrizadas. Se conservan los 79 IDs de v0.2 y se añaden 11. Estado inicial de los 90 escenarios: NO EJECUTADO; PI-15 variante B se registra NO APLICA por acuerdo E7, sin contarla como escenario nuevo ni aprobado. Ningún caso aplicable se ha ejecutado en esta revisión. Los casos mixtos requieren resultados por variante; no calcular porcentaje final de aprobación por ID si faltan variantes aplicables. Para cada ejecución registrar ID, variante, fecha, responsable, commit, ambiente y versión de contrato, entradas ficticias, resultado esperado/obtenido, estado (APROBADO, FALLIDO, BLOQUEADO, NO APLICA por acuerdo, NO EJECUTADO), evidencia y defecto asociado. No modificar resultados históricos para simular aprobación.

### 10.1 Validación del contrato y prioridades

- Antes de ejecutar pruebas de API: validar formalmente OpenAPI 3.1.0, resolver referencias, comparar métodos/rutas y esquemas del OpenAPI generado por FastAPI con el contrato v1.2.0. Registrar divergencias; no reemplazar el contrato por un generado incompleto.
- Primero: migraciones y seguridad (PI-01, PI-03, PI-05/06, PI-08/09/11, PU-01/02/12/13/31/32/33/45/49, PI-15 A/18); después flujos de evidencia, archivos y custodia; luego relaciones, filtros, resumen, plantillas y UI. Repetir pruebas de seguridad con E2 antes de liberación.
- Las pruebas de PostgreSQL deben correr en instancia desechable con transacciones aisladas y datos ficticios. SQLite no acredita triggers, JSONB, INET ni índices PostgreSQL. Pruebas de archivo usan directorio temporal y verifican limpieza.
- En pruebas E9, comprobar tanto autorización del usuario como alcance de servicio; para incluir_contenido=true la exigencia de doble credencial es propuesta pendiente de confirmación. Las llamadas delegadas sin clave indistinguibles de JWT humano no pueden declararse rechazadas hasta resolver el mecanismo. No realizar llamadas a proveedores de IA reales para estos casos.
- Mantener pendientes técnicos: YAML exacto E5 y consumo real, persistencia de referencia de plantilla y recuperación histórica, opciones_detalle/referencia_plantilla y protocolo de conflicto (409 candidato), equivalencias semánticas extendidas, versionamiento de archivos, estadísticas/fechas/zona horaria, catálogo de etiquetas, servicio de custodia e identidad delegada E2/E9. ALIAS desconocido, equivalencias confirmadas y permisos INVESTIGADOR/E7 están acordados, pendientes de implementación y pruebas. No abrir nuevas rutas E4 para E5/E7. E10 fuera de consumo actual por acuerdo.

## 11. Referencias y control de versión

- [Contrato OpenAPI v1.2.0](../04_integracion/openapi_eq04.json) y [notas](../04_integracion/NOTAS_CONTRATO_EQ04.md).
- [Requerimientos e historias v0.3](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md), [catálogo v0.3](../02_requerimientos/catalogo_de_tipos_de_entidades.md), [modelo de datos v0.3](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md).
- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql).
- [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.2.docx), [minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.3.docx) y [matriz de adecuaciones](../07_gestion/Matriz_adecuaciones_Equipo4_v0.3.xlsx).
- [PR #22 E8](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/22), revisión estática b9ebd471; no prueba integrada.
- [PR #14 E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/14), revisión bd6778e anterior a las nuevas rutas declaradas; YAML exacto pendiente.
- [OpenAPI E7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/main/docs/eq07_openapi_consultor.yaml), interfaz propia, sin consumo directo E4 por acuerdo.
- v0.1: 47 escenarios. v0.2: conserva identificadores originales, amplía a 79 escenarios, incorpora seguridad e integración y separa pruebas condicionadas. v0.3: conserva 79 IDs y añade 11 (90 total); incorpora acuerdos E3/E5/E7, revisión E8, trazabilidad de criterios nuevos, corrección de inventario de migraciones y variante PI-15 B NO APLICA. No se modificaron código ni migraciones ni se ejecutaron pruebas.
