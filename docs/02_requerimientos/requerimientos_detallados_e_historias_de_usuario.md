# Requerimientos Detallados e Historias de Usuario

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar   
**Actividad del cronograma:** Tarea 8  
**Versión:** 0.2 — 6 de diciembre de 2026  
**Estado:** especificación actualizada; implementación y pruebas pendientes.

---

## 1. Alcance y roles del módulo

El Módulo Capturista es la fuente estructurada y trazable de evidencia OSINT de la plataforma UDINT.

| Rol | Permisos en el módulo |
| :--- | :--- |
| **ADMINISTRADOR (general)** | Acceso global, sin asignación; escritura únicamente en casos ABIERTO o EN INVESTIGACION. Identidad real registrada en custodia y auditoría. |
| **CAPTURISTA (general)** | Lectura de casos con asignación activa; escritura solo con asignación activa como CAPTURISTA y estatus de escritura. |
| **INVESTIGADOR (contextual)** | Consulta y análisis de casos asignados; no otorga escritura ni sustituye el rol general. |
| **CONSULTOR (general)** | Acceso limitado a permisos vigentes por caso, campos visibles y enmascaramiento. La consulta directa por API E4 queda pendiente de delimitar; denegar mientras no se garantice dicha política, incluso con asignación INVESTIGADOR. |
| **Servicio (identidad técnica, no rol)** | API Key con alcance específico. E9 consulta exclusivamente en nombre de usuario mediante API Key + JWT; la clave nunca amplía los permisos de ese usuario. |

EN PAUSA y CERRADO son de solo lectura para todos, incluidos administradores. Se prohíbe el borrado físico de evidencias. Los permisos específicos de descarga y custodia del INVESTIGADOR se mantienen pendientes de delimitación; aplicar denegación por defecto hasta confirmarlos.

---

## 2. Requerimientos Funcionales (`RF-04.01` a `RF-04.08`)

- **RF-04.01 — Listado de casos asignados:** El sistema debe mostrar al CAPTURISTA únicamente los casos en los que cuenta con una asignación activa (`asignaciones_caso`); ADMINISTRADOR tiene alcance global (sin exigir asignación), incluyendo folio, título, categoría, prioridad, estatus, `roles_en_caso`, `fecha_asignacion`, `total_evidencias` y `ultima_actualizacion`, con filtros por estatus y texto (`q`). Para administradores sin asignación, los campos de asignación deberán representar ausencia sin inventar fechas ni roles; concretar su esquema en OpenAPI.
- **RF-04.02 — Alta estructurada de 12 tipos de entidad OSINT:** El capturista autorizado o administrador debe poder registrar evidencias tipificadas según el catálogo `cap_tipos_entidad` (`PERSONA`, `ALIAS`, `CORREO`, `TELEFONO`, `DOMINIO`, `IP`, `PERFIL_RED_SOCIAL`, `UBICACION`, `ORGANIZACION`, `VEHICULO`, `IMAGEN`, `DOCUMENTO`), con validación de formato por tipo de campo y extracción automática de `valor_principal`.
- **RF-04.03 — Metadatos obligatorios de procedencia:** Todo registro de evidencia debe exigir `fuente`, `herramienta` y `fecha_obtencion` (no futura). El campo `id_capturista` se asigna exclusivamente desde la identidad autenticada, incluso cuando el alta la realiza un administrador.
- **RF-04.04 — Carga segura de archivos e integridad SHA-256:** El sistema debe permitir adjuntar archivos (PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX, XLSX; máx. 20 MB por defecto, configurable), validar extensión y firma binaria (MIME real), almacenarlos fuera de rutas públicas (`EVIDENCIAS_DIR`, directorio compartido `/data/evidencias`), calcular su hash `SHA-256`, ofrecer verificación de integridad (`GET /archivos/{id}/verificacion`) y comprobar el hash antes de cada descarga (`GET /archivos/{id}/descarga`).
- **RF-04.05 — Cadena de custodia inmutable y sin borrado físico:** Toda alta, modificación (con `motivo` obligatorio y versionamiento incremental), baja lógica (`PATCH /evidencias/{id}/baja`), carga/descarga/verificación de archivo, relación o etiqueta debe registrarse en `cap_cadena_custodia` (solo inserción). El borrado físico está prohibido tanto en la API (HTTP `405`) como por trigger en PostgreSQL.
- **RF-04.06 — Relaciones entre entidades y etiquetas:** El capturista debe poder crear y dar de baja lógica relaciones entre dos evidencias distintas y activas del mismo caso, con origen y destino registrados y unicidad activa por par no ordenado y tipo, visualizar el grafo de nodos y aristas (`GET /casos/{id}/grafo`), así como asignar y retirar etiquetas (`cap_etiquetas`) registrando el movimiento en custodia.
- **RF-04.07 — Búsqueda y filtrado avanzado con paginación:** El sistema debe permitir buscar evidencias dentro de un caso mediante texto libre `q` (buscando en `valor_principal`, `atributos`, `fuente`, `herramienta` y `notas`, escapando comodines `%`) y combinar filtros dedicados por `tipo`, `etiqueta` (filtro independiente del texto libre), `id_capturista`, rango de fechas (`desde`, `hasta`), `con_archivo`, `incluir_bajas` y paginación (`page`, `limit`).
- **RF-04.08 — Formularios dinámicos e integración con plantillas:** Los campos de cada tipo de entidad se cargan dinámicamente desde `GET /api/v1/capturista/tipos-entidad` (propiedad `campos`). Las siete plantillas de E5 se transforman a nueve claves compatibles conforme al catálogo v0.2, preservando campos principales y validando atributos múltiples por elemento. Los tres tipos sin equivalente y las plantillas ausentes o incompatibles usan el catálogo local. La interfaz de recuperación se homologará con el backend central; `PLANTILLAS_URL` es una referencia de la versión independiente, no una obligación definitiva.

### Requisitos derivados de integración inter-equipos
- **Integración con Equipo 3 (Administración de casos):** Exponer `GET /api/v1/capturista/casos/{id_caso}/resumen` con totales de evidencias activas, archivos, relaciones, capturistas, última captura y desglose por tipo de entidad.
- **Integración con Equipo 8 (Reportes):** proporcionar las tablas aprobadas `evidencias`, `cap_tipos_entidad` y `cap_archivos_evidencia` para consulta directa de registros activos; no se requieren vistas adicionales ni API Key de E4 para este acuerdo. Se conserva `/estadisticas` como interfaz propia prevista, con acceso administrativo y sin exponer datos de otros casos a usuarios no autorizados; su política final se detallará en OpenAPI.
- **Integración con Equipo 9 (RAG):** `GET /api/v1/capturista/casos/{id_caso}/evidencias?incluir_contenido=true` incorpora atributos y notas autorizados en cada página. Por defecto `false`; el detalle individual sigue disponible. Las consultas delegadas requieren JWT y X-API-Key con alcance `evidencias:leer`; no se contemplan procesos sin sesión, volcados masivos ni binarios. E9 es responsable del consumo e indexación autorizada; E4 de ofrecer la interfaz.
- **Integración con Equipo 7 (Consultor):** las vistas y permisos existentes permiten su consulta restringida; las adecuaciones específicas de API E4 quedan pendientes de acuerdo y no bloquean el desarrollo. No habilitar acceso global, ni inferencias mediante filtros, totales o grafos que revelen contenido restringido.
- **Integración con Equipo 10 (Chatbots):** consumo pospuesto por acuerdo; conservar el resumen requerido por E3, sin nuevas interfaces ni credenciales para E10 en esta fase.
- **Equipos 6 y 11:** sin integración directa acordada actualmente. No se ejecutan herramientas OSINT automáticamente.

---

## 3. Requerimientos No Funcionales (`RNF`)

- **RNF-04.01 — Autenticación y autorización:** las rutas protegidas reutilizan la autenticación central. E1 proporciona provisionalmente `obtener_usuario_actual`, `validar_jwt` y `requerir_api_key` en `app.auth_jwt`. El modo desarrollo y sus encabezados se limitan a pruebas controladas; en integración final se exige identidad válida y rol vigente consultado en BD por E2, sin confiar en roles declarados por el cliente ni asignar administrador por defecto. Para E9 se requieren ambas credenciales. Las operaciones de escritura no se autorizan mediante una API Key sola. Separar autenticación compartida de autorización de negocio.
- **RNF-04.02 — Seguridad de entradas y archivos:** Consultas parametrizadas con SQLAlchemy, sanitización contra XSS (eliminación de etiquetas HTML), prevención de *Path Traversal* y permisos `600` en archivos almacenados.
- **RNF-04.03 — Auditoría institucional:** Toda operación relevante inserta un evento en `bitacora_auditoria` con `modulo = 'CAPTURISTA'`.
- **RNF-04.04 — Formato estándar de respuestas:** Las respuestas JSON exitosas del módulo siguen el envoltorio `{"ok": bool, "data": ..., "mensaje": str}`. Los errores usan HTTPException y el formato estándar `detail` de FastAPI (incluida su validación 422); las descargas binarias no usan envoltorio JSON.
- **RNF-04.05 — Privacidad (LFPDPPP):** Uso estricto de datos ficticios, dominios `.example` e IPs RFC 5737.
- **RNF-04.06 — Usabilidad y responsividad:** Interfaz React + Tailwind CSS adaptable a pantallas móviles (390 px) con retroalimentación clara por campo.
- **RNF-04.07 — Contrato de API verificable:** Especificación prevista en **OpenAPI 3.1.0** (`docs/04_integracion/openapi_eq04.json` en este repositorio), contrastada con las rutas del backend central y validada mediante pruebas. FastAPI genera `/openapi.json` y `/docs`; la especificación estática no reemplaza la implementación vigente.

---

## 4. Historias de Usuario y Criterios de Aceptación

### HU-01: Consultar casos asignados (`RF-04.01`)
**Como** Capturista, **quiero** ver únicamente los casos que tengo asignados con su estatus y conteo de evidencias, **para** enfocarme en mis expedientes activos.
- **CA-01:** `GET /api/v1/capturista/casos-asignados` devuelve solo casos con asignación activa para el CAPTURISTA autenticado; el ADMINISTRADOR puede consultar todos sin asignación.
- **CA-02:** Si un CAPTURISTA sin asignación intenta consultar evidencias de un caso, el backend responde HTTP `403` con `detail` explicativo.
- **CA-03:** Permite filtrar por `estatus` y texto `q` (folio o título).

### HU-02: Capturar evidencia estructurada con procedencia (`RF-04.02`, `RF-04.03`, `RF-04.08`)
**Como** Capturista, **quiero** elegir uno de los 12 tipos de entidad y llenar su formulario dinámico junto con fuente, herramienta y fecha, **para** registrar hallazgos OSINT consistentes y trazables.
- **CA-01:** `POST /api/v1/capturista/casos/{id_caso}/evidencias` valida cada campo según su tipo (`correo`, `ip`, `dominio`, `telefono`, `url`, `fecha`, `numero`, `seleccion`) y responde `422` con `detail` ante datos inválidos o fechas futuras.
- **CA-02:** Asigna `id_capturista` automáticamente desde la sesión.
- **CA-03:** Si el caso está `EN PAUSA` o `CERRADO`, rechaza la escritura con HTTP `409`; también aplica a ADMINISTRADOR. Un CAPTURISTA con asignación INVESTIGADOR únicamente recibe `403` al intentar escribir.

### HU-03: Adjuntar, verificar y descargar archivos con SHA-256 (`RF-04.04`)
**Como** Capturista, **quiero** subir archivos de evidencia con cálculo automático de SHA-256 y verificar su integridad antes de descargarlos, **para** garantizar que no fueron alterados.
- **CA-01:** `POST /api/v1/capturista/evidencias/{id_evidencia}/archivos` calcula el `hash_sha256` en servidor y devuelve `201`.
- **CA-02:** Si el tipo de archivo o su firma binaria no está permitido (o si se sube un PDF a una entidad `IMAGEN`), responde HTTP **`415`**. Si excede `MAX_ARCHIVO_MB`, responde HTTP **`413`** sin dejar archivos parciales. Si está vacío, responde `422`.
- **CA-03:** `GET /api/v1/capturista/archivos/{id_archivo}/descarga` verifica el hash antes de entregar el archivo con header `X-Hash-SHA256`; si el archivo fue alterado bloquea la descarga con `409` y si ya no existe en disco responde `410`.

### HU-04: Editar o dar de baja evidencia preservando cadena de custodia (`RF-04.05`)
**Como** Capturista, **quiero** modificar o desactivar una evidencia indicando el motivo, **para** corregir datos sin perder el historial forense.
- **CA-01:** `PUT /api/v1/capturista/evidencias/{id_evidencia}` exige `motivo` (mín. 5 caracteres), incrementa `version` y guarda `datos_anteriores` y `datos_nuevos` en `cap_cadena_custodia`. Sin cambios responde `400`; sin motivo responde `422`.
- **CA-02:** `PATCH /api/v1/capturista/evidencias/{id_evidencia}/baja` marca `activo = FALSE` con `motivo` obligatorio; `DELETE /evidencias/{id}` responde `405`.
- **CA-03:** `GET /api/v1/capturista/evidencias/{id_evidencia}/custodia` muestra todos los movimientos en orden cronológico descendente.

### HU-05: Relacionar entidades, etiquetar y visualizar grafo (`RF-04.06`)
**Como** Capturista, **quiero** vincular entidades del mismo caso, etiquetarlas y verlas en un grafo, **para** identificar patrones de la investigación.
- **CA-01:** `POST /api/v1/capturista/evidencias/{id_evidencia}/relaciones` impide autorrelaciones (`422`), vínculos entre casos distintos (`422`) y duplicados activos del mismo tipo en cualquier dirección (`409`).
- **CA-02:** `GET /api/v1/capturista/casos/{id_caso}/grafo` entrega `nodos` y `aristas` de evidencias y relaciones activas y autorizadas, listos para renderizado interactivo.
- **CA-03:** Asignar o quitar etiquetas (`POST`/`DELETE .../etiquetas`) registra los eventos `ETIQUETA` y `QUITAR_ETIQUETA` en custodia sin borrar la evidencia.

### HU-06: Buscar y filtrar evidencias del caso (`RF-04.07`)
**Como** Capturista o Investigador, **quiero** buscar evidencia por texto, tipo, etiqueta o fechas, **para** localizar datos clave rápidamente.
- **CA-01:** `GET /api/v1/capturista/casos/{id_caso}/evidencias` filtra por texto `q` (valor, atributos, fuente, herramienta y notas), `tipo`, `etiqueta` (filtro dedicado), `id_capturista`, `desde`, `hasta`, `con_archivo` e `incluir_bajas`, devolviendo resultados paginados (`total`, `page`, `limit`, `items`).

- **CA-02:** La paginación conserva total, página y límite (20 por defecto, máximo 100); se combinan los filtros y se excluyen bajas por defecto. Los filtros no amplían los permisos.
- **CA-03:** La recuperación de atributos y notas mediante `incluir_contenido=true` es optativa y se limita al contenido autorizado; el listado original conserva su estructura cuando el parámetro es falso.

### HU-07: Administrar evidencias con permisos globales (RF-04.01 a RF-04.07)
**Como** Administrador, **quiero** gestionar las evidencias de cualquier caso habilitado para escritura, **para** corregir o supervisar registros sin requerir una asignación individual.
- **CA-01:** ADMINISTRADOR puede registrar, modificar y dar de baja lógica en ABIERTO y EN INVESTIGACION sin asignación activa.
- **CA-02:** EN PAUSA y CERRADO impiden todas las escrituras de evidencia, archivos, relaciones y etiquetas; los registros permanecen consultables según permisos.
- **CA-03:** Las operaciones se atribuyen al identificador autenticado del administrador en custodia y auditoría; no se permite eliminación física.

### HU-08: Consultar el resumen del expediente (integración E3)
**Como** usuario autorizado del módulo de casos, **quiero** consultar el resumen de evidencias, **para** presentar el estado de captura del expediente.
- **CA-01:** GET /api/v1/capturista/casos/{id_caso}/resumen devuelve id_caso, total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad dentro de data.
- **CA-02:** Los totales corresponden a registros activos según el contrato, sin duplicar conteos; un caso sin evidencias devuelve totales cero, listas vacías y última captura nula.
- **CA-03:** No se requiere un endpoint adicional ni campos para E10 en la fase actual.

### HU-09: Recuperar evidencias autorizadas para RAG (integración E9)
**Como** usuario autenticado del agente de IA, **quiero** recuperar los atributos y notas de las evidencias que puedo consultar, **para** obtener respuestas fundamentadas sin realizar una consulta individual por registro.
- **CA-01:** Las consultas delegadas presentan JWT válido y API Key activa con alcance evidencias:leer; si falta una credencial o es inválida, se deniega el acceso. No se admite una identidad indicada únicamente mediante id_usuario.
- **CA-02:** Una clave sin alcance suficiente no autoriza la consulta; tampoco una clave válida permite consultar un caso no autorizado para el usuario.
- **CA-03:** incluir_contenido=true devuelve atributos y notas autorizados en cada página, sin archivos binarios, y false conserva el listado resumido. Las bajas quedan excluidas por defecto.
- **CA-04:** El módulo E9 no reutiliza contenido indexado para usuarios no autorizados. Esta responsabilidad se verificará en pruebas intermodulares cuando E9 consuma efectivamente la API.

### HU-10: Capturar con plantillas compatibles (RF-04.08)
**Como** capturista autorizado, **quiero** disponer de formularios compatibles con las plantillas OSINT, **para** capturar datos consistentes sin depender de la disponibilidad permanente de E5.
- **CA-01:** Los 12 tipos de entidad permanecen disponibles; las siete plantillas se mapean a las nueve claves compatibles y los tres tipos restantes usan el catálogo local.
- **CA-02:** Los campos externos se normalizan según el catálogo v0.2; se separan datos de contexto, referencias y atributos. Los campos múltiples se validan por elemento.
- **CA-03:** Una plantilla ausente o incompatible no impide la captura local ni invalida registros existentes.
- **CA-04:** ALIAS con plataforma conocida genera el valor compuesto acordado; el caso de plataforma desconocida queda pendiente de definición. PERFIL_RED_SOCIAL conserva URL como valor principal.
- **CA-05:** IMAGEN y DOCUMENTO requieren un archivo válido para considerar completa la evidencia; se distingue el estado pendiente de archivo.

---

## 5. Trazabilidad y verificación

| Requisito | Historias | Verificación prevista |
| --- | --- | --- |
| RF-04.01 | HU-01, HU-07 | Asignaciones activas y acceso administrativo |
| RF-04.02 | HU-02, HU-07 | Doce tipos, formato y valor principal |
| RF-04.03 | HU-02, HU-07 | Procedencia e identidad autenticada |
| RF-04.04 | HU-03, HU-10 | Archivo permitido, hash, descarga íntegra |
| RF-04.05 | HU-04, HU-05, HU-07 | Custodia, versiones y baja lógica |
| RF-04.06 | HU-05 | Relaciones, etiquetas y grafo |
| RF-04.07 | HU-06, HU-09 | Filtros, paginación y autorización |
| RF-04.08 | HU-02, HU-10 | Transformación y respaldo local |
| Integración E3 | HU-08 | Resumen por expediente |
| Integración E8 | Prueba intermodular prevista | Conteos de tablas activas, sin vistas adicionales |
| Integración E9 | HU-09 | API Key + JWT, contenido autorizado |
| RNF-04.01 a RNF-04.07 | Transversal | Seguridad, auditoría, formato, privacidad, usabilidad y contrato |

## 6. Decisiones pendientes y control de versión

Los identificadores RF, RNF y HU originales se conservan; HU-07 a HU-10 son historias derivadas añadidas en v0.2. Los criterios son objetivos de aceptación, no resultados de pruebas. Las decisiones sobre alcance de lectura de INVESTIGADOR (archivos y custodia), acceso directo de CONSULTOR, plataforma desconocida de ALIAS, campos extendidos y autenticación definitiva E2 permanecen pendientes. Se aplicará denegación por defecto en permisos no acordados. Las pruebas con autenticación provisional no sustituyen las pruebas integradas finales.

Referencias:
- [Alcance v0.1](../01_alcance/Alcance_Modulo4_UDINT_v0.1.docx).
- [Catálogo v0.2](catalogo_de_tipos_de_entidades.md).
- [Minuta v0.2](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.2.docx).
- [Matriz v0.2](../07_gestion/Matriz_adecuaciones_Equipo4_v0.2.xlsx).
- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql).
- [Autenticación provisional E1](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py).

Esta revisión documental no modifica el SQL aprobado ni constituye evidencia de implementación.
