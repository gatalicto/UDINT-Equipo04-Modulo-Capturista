# Requerimientos Detallados e Historias de Usuario

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 8  
**Versión:** 0.4 — 7 de diciembre de 2026  
**Estado:** borrador de la tercera actualización documental para revisión del equipo. Acuerdos funcionales actualizados; homologación, implementación y pruebas pendientes según cada dependencia.

---

## 1. Alcance y roles del módulo

El Módulo Capturista es la fuente estructurada y trazable de evidencia OSINT de la plataforma UDINT. Permite consultar casos autorizados, capturar y conservar evidencias, gestionar adjuntos, relaciones y etiquetas, y ofrecer información a los módulos consumidores dentro de los límites acordados. No administra usuarios, credenciales ni casos; no ejecuta herramientas OSINT automáticamente, genera reportes generales, opera el motor RAG ni implementa chatbots o interfaces de voz propias. Se preservan los ocho RF de la asignación: seis obligatorios (M) y dos deseables adoptados (S), sin eliminar ninguno.

| Rol o identidad | Permisos en el módulo |
| :--- | :--- |
| **ADMINISTRADOR (general)** | Acceso global, sin asignación; escritura solo en ABIERTO o EN INVESTIGACION. La identidad real queda registrada en custodia y auditoría. Estadísticas propias E4 de acceso administrativo. |
| **CAPTURISTA (general)** | Lectura de casos con asignación activa compatible; escritura únicamente con asignación activa CAPTURISTA y estatus habilitado. |
| **INVESTIGADOR (contextual)** | CAPTURISTA general con asignación INVESTIGADOR activa: lectura y análisis del caso, incluyendo custodia, verificación SHA-256 y descarga autorizada; sin escritura por ese rol contextual. Registrar operaciones sensibles. |
| **CONSULTOR (general)** | Sin acceso directo a endpoints E4 durante esta fase, incluso con asignación INVESTIGADOR o delegación. Consulta por vistas y API propias de E7, con sus permisos, máscaras y auditoría. |
| **Servicio E9 (identidad técnica, no rol)** | JWT del usuario y API Key `evidencias:leer`, solo listado y detalle autorizados; sin ampliación de permisos ni escritura. |
| **Servicio E10 (identidad técnica, condicionado)** | JWT delegado institucional y API Key `evidencias:resumen`, solo resumen de caso autorizado. Contrato funcional acordado; emisión, identificación y revocación delegadas pendientes de E1/E2/E10. No habilitar antes de resolver y verificar estos controles. |

**Reglas transversales:** ADMINISTRADOR, CAPTURISTA y CONSULTOR son los roles generales; INVESTIGADOR es contextual y SERVICIO no es un rol general. Una asignación contextual no eleva el rol general. Solo ABIERTO y EN INVESTIGACION admiten escrituras; EN PAUSA y CERRADO son de solo lectura incluso para administradores. Consultas sensibles autorizadas pueden generar auditoría o custodia sin mutar la evidencia. No hay borrado físico. Una API Key sola no identifica a un usuario ni habilita operaciones adicionales. El backend decide los permisos; ocultar botones en el frontend no sustituye esa validación.

**Criterio documental:** acordado = compromiso comunicado; candidato = implementación en revisión; verificado estáticamente no equivale a probado en ejecución; reportado = resultado informado por otro integrante; condicionado/propuesto = pendiente de confirmación o dependencia. Los siguientes requisitos son objetivos de aceptación, no una certificación del código actual.

---

## 2. Requerimientos Funcionales (`RF-04.01` a `RF-04.08`)

- **RF-04.01 — Listado de casos asignados (M):** mostrar al CAPTURISTA solo casos con asignación activa compatible (`asignaciones_caso`); ADMINISTRADOR tiene acceso global sin exigir asignación. Incluir folio, título, categoría, prioridad, estatus, `roles_en_caso`, `fecha_asignacion`, `total_evidencias` y `ultima_actualizacion`, con filtros por estatus y texto (`q`). Para administradores sin asignación, representar su ausencia sin inventar roles o fechas; esquema exacto por homologar en OpenAPI. E3 conserva la administración de casos, asignaciones y sus estados.
- **RF-04.02 — Alta estructurada de 12 tipos de entidad OSINT (M):** el capturista autorizado o administrador registra evidencias según `cap_tipos_entidad`: `PERSONA`, `ALIAS`, `CORREO`, `TELEFONO`, `DOMINIO`, `IP`, `PERFIL_RED_SOCIAL`, `UBICACION`, `ORGANIZACION`, `VEHICULO`, `IMAGEN`, `DOCUMENTO`. Conservar los 44 campos locales aprobados, validar tipo activo, formato y campos aplicables; derivar `valor_principal` en servidor según el catálogo v0.4, máximo 500 caracteres sin truncamiento silencioso. ALIAS utiliza `plataforma:usuario` si la plataforma se conoce y solo `usuario` si se desconoce; PERFIL_RED_SOCIAL conserva `url_perfil`. No cambiar el tipo de una evidencia al editarla. Incluye consulta, modificación autorizada y baja lógica conforme a RF-04.05. No añadir tipos o modificar la semilla SQL por adecuaciones de plantillas.
- **RF-04.03 — Metadatos obligatorios de procedencia (M):** exigir `fuente` (máx. 300), `herramienta` (máx. 150) y `fecha_obtencion` (ISO 8601, no futura); `notas` opcional (máx. 5000). Asignar `id_capturista` desde la identidad autenticada, incluido ADMINISTRADOR al registrar. Los campos de contexto institucional de E5 no sustituyen metadatos propios ni habilitan suplantación. `fecha_obtencion` se distingue de fecha de registro/captura del sistema.
- **RF-04.04 — Carga segura de archivos e integridad SHA-256 (M):** admitir adjuntos PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX, XLSX, sujetos a compatibilidad de tipo de entidad, extensión, firma binaria y MIME real; máximo de referencia 20 MB configurable (`MAX_ARCHIVO_MB`). Almacenar fuera de rutas públicas (`EVIDENCIAS_DIR`, `/data/evidencias`), calcular `hash_sha256` en servidor y verificar antes de cada descarga; ofrecer `GET /archivos/{id_archivo}/verificacion` y `GET /archivos/{id_archivo}/descarga`. IMAGEN requiere archivo de imagen y DOCUMENTO un archivo permitido compatible; distinguir evidencia pendiente de archivo de evidencia completa. INVESTIGADOR autorizado puede verificar y descargar sin permiso de carga. Archivo alterado no se descarga; archivo ausente devuelve 410 sin contenido. Registrar operaciones de integridad y descarga, conservar la privacidad de ruta interna y exponer `X-Hash-SHA256` a clientes autorizados. E1 publicó el ajuste CORS, pendiente de verificación integrada E4.
- **RF-04.05 — Cadena de custodia inmutable y sin borrado físico (M):** registrar alta, modificación con `motivo` obligatorio y datos anteriores/nuevos, baja lógica, carga/descarga/verificación, relaciones y etiquetas en `cap_cadena_custodia` según la operación. Solo inserción; prohibir borrado físico de evidencia en API (405) y por restricciones/triggers de PostgreSQL aprobados. INVESTIGADOR autorizado consulta custodia sin modificarla; auditar esa lectura en bitácora común. Criterio interno v0.4: incrementar `evidencias.version` por modificación de datos o baja; archivos, relaciones y etiquetas registran custodia con versión vigente, sin incrementar por sí solos. API de custodia ascendente por `id_movimiento`; la UI puede invertir para presentación. Homologar servicio único de custodia/bitácora, transacciones y compensación de archivos ante errores; probar que un rechazo no deja una modificación o registro de éxito inconsistente. Versión de evidencia y versión de plantilla E5 son independientes.
- **RF-04.06 — Relaciones entre entidades y etiquetas (S, adoptado):** permitir a actores con escritura crear relaciones entre evidencias distintas, activas y del mismo caso, conservando origen y destino y unicidad activa por par no ordenado y tipo; permitir baja lógica de relaciones con motivo. Grafo `GET /casos/{id_caso}/grafo` presenta nodos y aristas activas autorizadas. Asignar y quitar etiquetas mediante las operaciones previstas, con registro de custodia; no borrar evidencias. Conservar trazabilidad en ambos extremos de relaciones según homologación de custodia. Visibilidad global de etiquetas, colisiones de nombres y baja de una relación existente con un extremo inactivo permanecen por acordar: no ampliar acceso ni inventar una política definitiva.
- **RF-04.07 — Búsqueda y filtrado avanzado con paginación (M):** búsqueda dentro del caso por `q` sobre `valor_principal`, atributos de negocio, `fuente`, `herramienta` y `notas` (escapar comodines `%`; homologar búsqueda JSONB sin exponer metadatos reservados). Combinar filtros `tipo`, `etiqueta` independiente de `q`, `id_capturista`, `desde`, `hasta` (fecha de obtención), `con_archivo`, `incluir_bajas` y `page`, `limit` (20 por defecto, máximo 100). Excluir bajas por defecto; `incluir_contenido=true` agrega atributos/notas autorizados al listado paginado, sin binarios; `false` u omisión conserva el resumen. Ningún filtro, total, grafo o parámetro permite consultar casos ajenos o información no autorizada. Zona horaria, límites temporales y política exacta de doble credencial para `incluir_contenido` pendientes de homologación.
- **RF-04.08 — Formularios dinámicos e integración con plantillas (S, adoptado):** `GET /api/v1/capturista/tipos-entidad` ofrece campos dinámicos según la definición aplicable y su procedencia. Las siete plantillas E5 se proyectan sobre nueve claves E4 conforme al catálogo v0.4; VEHICULO, IMAGEN y DOCUMENTO conservan formulario local. E5 confirmó listado, detalle vigente e histórico mediante JWT, historial inmutable y versión entera positiva. Normalizar y validar proyecciones, formatos, cardinalidad, opciones, campo principal y metadatos; preservar procedencia y atributos históricos. Permitir respaldo local explícito en ausencia/incompatibilidad/indisponibilidad admisible, nunca para ocultar 401/403 o sustituir una definición externa ya elegida. Contrato interno, casos límite y criterios de aceptación se especifican en 2.1 y HU-10. La API/YAML definitivos de E5 y la homologación de candidatos siguen pendientes; no se certifica integración real.

### 2.1 Reglas derivadas de RF-04.08: definición, referencia y preservación

Se conserva el catálogo local y el esquema SQL aprobados. Los puntos siguientes precisan RF-04.08 y RF-04.02/03/05; no crean requisitos oficiales adicionales.

| Tema | Criterio de diseño / estado |
| --- | --- |
| Interfaz E5 declarada | `GET /api/v1/plantillas` con filtros opcionales `tipo_entidad`, `activa` y respuesta `{total,data}`; `GET /api/v1/plantillas/{id}`; `GET /api/v1/plantillas/{id}/versiones/{version}`. JWT dirigido solo al servicio confiable configurado. API definitiva y YAML exacto aún por revisar; no añadir estas rutas externas a paths E4. |
| Proyección | `cuenta` se desdobla a ALIAS/PERFIL_RED_SOCIAL y `dominio_ip` a DOMINIO/IP; validar tipo explícito, subtipo y campo principal por clave, no por ID de plantilla ni primer obligatorio. Usar correspondencias y equivalencias acordadas del catálogo v0.4 (p. ej. X (Twitter)/X, Móvil/MOVIL). Variantes sin equivalente requieren homologación, sin conversiones inventadas. |
| Campos | `tipo_dato` a `tipo`, `obligatorio` a `requerido`, `lista` a `seleccion`; `multiple=true` exige arreglo validado por elemento. Conservar valores canónicos y pares valor/etiqueta (`opciones_detalle`), `solo_lectura`, `oculto`, `fuente`, `plantilla_destino`, `validacion`, `ayuda`, `seccion`, `orden` según catálogo. No convertir tipos desconocidos automáticamente a texto ni ejecutar validaciones externas arbitrarias. |
| Contexto | Propuesta de proyección pendiente Arturo/Moisés: excluir o resolver datos institucionales desde ruta autorizada, E3 y JWT; no pedir al cliente `id_caso`, `numero_caso`, `id_capturista` ni imponer campos analíticos de E5 como obligatorios por defecto. No duplicar metadatos de E4. Vínculos y referencias no crean automáticamente relaciones ni adjuntos; E5 referencia `id_evidencia`. |
| Alta | Contrato interno en homologación: `referencia_plantilla` como `{origen: EQUIPO_5, id, version}` o `{origen: CATALOGO_LOCAL}`. ID real y versión entera positiva de E5; tipo exacto del ID sujeto al YAML. La referencia del catálogo y alta debe coincidir con la definición, tipo/proyección y vigencia comprobados. Local sin ID/version remotos; compatibilidad antigua debe cumplir controles equivalentes o retirarse por acuerdo. |
| Procedencia | `_plantilla` administrada por backend dentro de `evidencias.atributos` (JSONB), sin cambio de esquema ni nueva migración; preservar origen, ID y versión efectivos. `SIN_REFERENCIA` es propuesta favorable de Arturo pendiente de confirmar con Moi: solo consulta de históricos sin metadatos, nunca alta ni reclasificación automática como local. Metadatos externos dañados no se degradan a históricos sin referencia. |
| Detalle / histórico | Contrato interno candidato: `referencia_plantilla`, `definicion_plantilla` como objeto `{origen,id,version,clave_tipo,campos}`, `edicion_habilitada`, `error_plantilla_historica` (texto o null). Exigir coincidencia explícita de ID, versión y proyección; no sustituir por la vigente/local. La inactividad actual no invalida por sí sola una versión histórica válida. Si no se recupera definición exacta, conservar lectura autorizada (salvo rechazo de autorización 401/403), bloquear edición de datos de esa evidencia; otras operaciones mantienen sus permisos y reglas. |
| PUT | `atributos` opcional: si no se modifica, conservar íntegramente. Al modificar, preservar datos históricos intactos, rechazar nuevos desconocidos y cambios en atributos de solo lectura o históricos no definidos. No reescribir referencia, truncar ni migrar valores silenciosamente; proteger `_plantilla` y validar estrictamente tipos JSON. No usar omisión de atributos para eludir bloqueo histórico. |
| Errores | Contrato interno en homologación para OpenAPI v1.3.0: `detail.codigo`, `detail.mensaje`, `detail.version_vigente` cuando corresponda. Referencia inválida/incompleta o tipo incompatible: 422. Versión vigente cambió: 409 `PLANTILLA_VERSION_CONFLICTO`; histórico no disponible: 409 `PLANTILLA_HISTORICA_NO_DISPONIBLE`; alta externa no disponible: 503 `PLANTILLA_NO_DISPONIBLE`. Propagar 401/403 de E5 en listado, detalle e histórico; no confundir estos errores con otros 409 de negocio. |

### 2.2 Requisitos derivados de integración inter-equipos

- **Equipo 1 (A01, arquitectura):** reutilizar PostgreSQL, `get_db`, modelos, bitácora y almacenamiento comunes. Mantener las siete tablas aprobadas de E4 (`cap_tipos_entidad`, `evidencias`, `cap_archivos_evidencia`, `cap_cadena_custodia`, `cap_relaciones_evidencia`, `cap_etiquetas`, `cap_evidencias_etiquetas`), sin duplicar ORM, routers ni migraciones. API E4 `/api/v1/capturista`; montaje frontend E4 `/evidencias/*` acordado y pendiente de consolidación; E5 conserva `/capturista` y su router `capturista.py`. Eliminar colisiones y conservar el OpenAPI central en `/docs` y `/openapi.json`.
- **Equipo 2 (A02, autenticación):** utilizar interfaz institucional `app.auth_jwt`, usuario/rol vigentes en BD, sesión y revocación. Diferenciar credenciales de identidad y alcance de servicio. Credencial inválida, expirada o revocada: 401; alcance/permiso insuficiente: 403, sujetos a homologación institucional. No compartir secreto JWT. Coordinar eventos de inicio/cierre/cambio de sesión, sin parche global de `Storage.prototype`.
- **Equipo 3 (A03, administración de casos):** `GET /api/v1/capturista/casos/{id_caso}/resumen` entrega `id_caso`, `total_evidencias`, `total_archivos`, `total_relaciones`, `ultima_captura`, `capturistas`, `por_tipo_entidad` dentro de `data`. Autorizar por expediente, contar activos sin multiplicar resultados y conservar lectura sensible del INVESTIGADOR autorizado. PR #25/#26 fusionados según la minuta; conexión efectiva del resumen y pruebas pendientes.
- **Equipo 5 (A05/A05.1/A05.2, plantillas):** consumir definiciones vigentes e históricas conforme a RF-04.08 y sección 2.1; E5 referencia `id_evidencia` sin duplicar originales ni custodia. Mantener lista/detalle/descarga autorizados, sin ampliar permisos por ser consumidor de otro módulo. Las tres rutas E5 acordadas no están acreditadas en el snapshot anterior; YAML y API real pendientes.
- **Equipo 7 (A07, Consultor):** E7 consulta evidencia por sus vistas y `/api/v1/consultor/*`; no requiere consumo directo de E4 en esta fase. Denegar CONSULTOR directo incluso contextual/delegado; no añadir rutas, vistas ni claves E4. E7 conserva permisos por caso, vigencia, campos visibles, máscaras y auditoría.
- **Equipo 8 (A08, Reportes):** consulta directa de `evidencias`, `cap_tipos_entidad`, `cap_archivos_evidencia` activos; sin nuevas vistas ni API Key E4. PR #22 revisado estáticamente: `COUNT(DISTINCT)` y fechas de registro/carga; archivos con hash registrado no equivalen a verificación física. Validar conteos con bajas, múltiples adjuntos y autor de evidencia distinto de cargador (PI-07/PI-12). Conservar `/estadisticas` como interfaz propia E4, solo ADMINISTRADOR; actividad por fecha de registro/carga y atribución de archivos por usuario de carga conforme al criterio propio, sin equipararla automáticamente con E8. Homologar zona horaria y filtros.
- **Equipo 9 (A09, agente IA/RAG):** `GET /api/v1/capturista/casos/{id_caso}/evidencias` y `GET /api/v1/capturista/evidencias/{id_evidencia}`; `incluir_contenido=true` incorpora atributos/notas autorizados. JWT + `X-API-Key` con `evidencias:leer`, sin procesos sin sesión, binarios, volcados masivos, resumen, grafo, custodia, catálogos ni escrituras. E9 controla su indexación y consumo autorizado; E4 su interfaz. Identificación de delegación y política de `incluir_contenido` pendientes. PR #19/#21 corresponden a SQL directo y frontend; no acreditan consumo de API E4.
- **Equipo 10 (A10, Chatbots; condicionado):** reutilizar resumen A03, sin ruta nueva, detalle, atributos, etiquetas ni binarios. E10 confirmó compatibilidad funcional de `/resumen` mediante simulación; E2 confirmó viabilidad de alcance exclusivo `evidencias:resumen` independiente de `evidencias:leer`. JWT delegado institucional + clave de E10 y permiso por caso obligatorios; no aceptar `id_usuario` arbitrario. E1/E2/E10 deben decidir emisión durante vinculación o intercambio institucional de corta duración. E4 propone intercambio bajo demanda, vínculo vigente, usuario activo, revocación y restricción al servicio/operación. No habilitar el flujo delegado hasta confirmar mecanismo y controles; resumen ordinario JWT permanece disponible según permisos. No bloquear necesariamente la entrega base E4 por esta integración condicionada.
- **Equipos 6 y 11:** sin interfaz directa acordada. E6 conserva catálogo de herramientas; E4 registra herramienta como dato sin FK o API adicional obligatoria. E11 no requiere API de voz propia E4.

---

## 3. Requerimientos No Funcionales (`RNF`)

- **RNF-04.01 — Autenticación y autorización:** reutilizar autenticación central `app.auth_jwt` (interfaz común `obtener_usuario_actual`, dependencia de roles y de API Key; nombres/firmas/retornos definitivos por homologar con E1/E2). Validar JWT, sesión, expiración, revocación, usuario activo y rol vigente consultado en BD; aplicar asignación activa, rol contextual y estatus en backend. No confiar en claims de rol sin corroboración, encabezados declarados ni administrador por defecto. Desarrollo solo en entorno controlado. Consultas ordinarias JWT; delegadas E9/E10 con JWT institucional y clave de alcance específico, sin fallback ante clave inválida y sin escritura delegada. La omisión de clave en una solicitud inequívocamente delegada debe rechazarse; identificación confiable en rutas compartidas y emisión/restricción de JWT E10 pendientes de E1/E2/E9/E10. No afirmar que OpenAPI solo resuelve esta distinción. No compartir secreto JWT; no reenviar credenciales a destinos arbitrarios.
- **RNF-04.02 — Seguridad de entradas y archivos:** consultas parametrizadas SQLAlchemy, sanitización contra XSS, prevención de Path Traversal, permisos restrictivos en almacenamiento (600 en archivos cuando aplique), validación extensión/MIME/contenido/tamaño y SHA-256. No exponer rutas internas ni URL pública. Rechazar entradas no autorizadas o excesivas sin truncar silenciosamente datos; homologar límites de textos dinámicos (v0.3 refería 500/5000; candidato no define nuevo límite aprobado). Proteger campos reservados, contexto institucional e identidad; validar reglas externas compatibles y tipos estrictos.
- **RNF-04.03 — Auditoría institucional:** registrar operaciones relevantes en `bitacora_auditoria`, `modulo = 'CAPTURISTA'`, actor autenticado y caso/entidad según proceda. Incluye lecturas sensibles INVESTIGADOR, verificación, descarga y consulta de custodia. Mantener cadena de custodia de solo inserción, servicio común homologado y consistencia transaccional/compensación; no modificar movimientos históricos ni atribuir a un actor ficticio. Registrar resultados según operación sin generar evidencia de éxito inexistente.
- **RNF-04.04 — Formato estándar de respuestas:** éxitos JSON `{ok, data, mensaje}`; errores `detail` de FastAPI, incluida validación 422. Descarga binaria sin envoltorio JSON. Errores estructurados de plantilla según contrato interno 2.1; el cliente diferencia `detail.codigo` de otros errores. Adaptador interpreta errores de E5 (`{error,codigo}` declarados 401/404; 403 se propaga si ocurre), sin alterar autorización ni inventar contrato externo; confirmar YAML. Códigos de credenciales definitivos según E2 (401/403); diferencias provisionales deben identificarse en pruebas.
- **RNF-04.05 — Privacidad (LFPDPPP):** utilizar estrictamente datos ficticios en pruebas, dominios `.example` e IP de documentación (RFC 5737 para IPv4). No incorporar CURP, RFC ni identificaciones oficiales al catálogo; no exponer secretos, datos ajenos ni rutas privadas. Es criterio de diseño, no certificación legal.
- **RNF-04.06 — Usabilidad y responsividad:** interfaz React + Vite + Tailwind CSS en español, adaptable a escritorio y móvil (referencia 390 px), con retroalimentación clara por campo, permisos de UI acordes al backend, controles de referencia completa, edición histórica y errores diferenciados. Montar E4 en `/evidencias/*` sin colisión con E5. Homologar eventos de sesión y concurrencia con E1/E2; no depender de un parche global del almacenamiento del navegador.
- **RNF-04.07 — Contrato de API verificable:** especificación OpenAPI 3.1.0; versión documental objetivo v1.3.0 en `docs/04_integracion/openapi_eq04.json` (v1.2.0 vigente). Conservar rutas y operaciones propias pactadas; no duplicar endpoints externos ni `/health` central. Validar referencias y esquemas y contrastar con `/openapi.json` de FastAPI una vez integrado. Pruebas unitarias, PostgreSQL/Docker, API, UI y regresión; cobertura objetivo ≥80% según plan/matriz, no porcentaje obtenido. Usar base desechable para pruebas que ejecuten DELETE o limpiezas; no borrar volúmenes ni datos compartidos. El contrato estático no sustituye la implementación.

---

## 4. Historias de Usuario y Criterios de Aceptación

Los IDs de HU y CA se conservan de v0.3. Los criterios nuevos se agregan al final de cada historia; los existentes afectados se actualizan sin reciclar sus identificadores. Las variantes condicionadas no son aprobación ni requisitos externos ya implementados.

### HU-01: Consultar casos asignados (`RF-04.01`)

**Como** Capturista, **quiero** ver únicamente los casos que tengo asignados con su estatus y conteo de evidencias, **para** enfocarme en mis expedientes activos.

- **CA-01:** `GET /api/v1/capturista/casos-asignados` devuelve solo casos con asignación activa compatible para CAPTURISTA; ADMINISTRADOR puede consultar todos sin asignación.
- **CA-02:** CAPTURISTA sin asignación activa que intenta consultar evidencias del caso recibe 403 con `detail` explicativo.
- **CA-03:** Permite filtrar por `estatus` y `q` (folio o título), sin ampliar permisos.
- **CA-04:** CONSULTOR recibe 403 en rutas protegidas E4 aun con asignación INVESTIGADOR o delegación; utiliza E7 para consultas autorizadas.
- **CA-05:** ADMINISTRADOR sin asignación no recibe roles/fechas ficticios; conservar los datos de caso acordados y representar ausencia conforme al esquema por homologar.

### HU-02: Capturar evidencia estructurada con procedencia (`RF-04.02`, `RF-04.03`, `RF-04.08`)

**Como** Capturista, **quiero** elegir uno de los 12 tipos y llenar el formulario dinámico con fuente, herramienta y fecha, **para** registrar hallazgos OSINT consistentes y trazables.

- **CA-01:** `POST /api/v1/capturista/casos/{id_caso}/evidencias` valida atributos por tipo, formato y campos requeridos, rechaza tipo inactivo, valores inválidos o fechas futuras con 422 y `detail`.
- **CA-02:** Asigna `id_capturista` desde sesión; no acepta suplantación del actor, incluso en alta administrativa.
- **CA-03:** EN PAUSA/CERRADO bloquean escritura con 409 para actor con permiso de escritura, incluido ADMINISTRADOR; INVESTIGADOR sin asignación CAPTURISTA no escribe (403).
- **CA-04:** ALIAS produce `plataforma:usuario` si conocida o solo `usuario` si desconocida; conserva campo canónico y no inventa plataforma.
- **CA-05:** Principal según clave E4, no por primer campo obligatorio ni campo institucional; valida longitud/formato sin truncamiento y conserva las doce claves/44 campos locales aprobados.
- **CA-06:** Metadatos comunes cumplen límites de RF-04.03 y `fecha_obtencion` no se sustituye por fecha de captura. Datos institucionales enviados por cliente no cambian identidad o contexto; proyección específica de E5 condicionada a acuerdo (CAT-15).

### HU-03: Adjuntar, verificar y descargar archivos con SHA-256 (`RF-04.04`)

**Como** Capturista, **quiero** subir archivos con cálculo automático de SHA-256 y verificar su integridad antes de descargarlos, **para** garantizar que no fueron alterados.

- **CA-01:** `POST /api/v1/capturista/evidencias/{id_evidencia}/archivos` calcula `hash_sha256` en servidor y devuelve 201 para archivo válido y operación autorizada.
- **CA-02:** Tipo/firma no permitidos (p. ej. PDF para IMAGEN): 415; tamaño superior a límite configurable: 413 sin archivo parcial; archivo vacío: 422.
- **CA-03:** `GET /api/v1/capturista/archivos/{id_archivo}/descarga` verifica hash antes de entregar binario, incluye `X-Hash-SHA256`, bloquea alterado con 409 y responde 410 si no existe.
- **CA-04:** CAPTURISTA con asignación activa únicamente INVESTIGADOR puede verificar/descargar del caso autorizado incluso de solo lectura, registrando actor y operación; no adjunta ni modifica ni da de baja (403). Sin asignación activa o CONSULTOR directo se deniega acceso.
- **CA-05:** `GET /api/v1/capturista/archivos/{id_archivo}/verificacion` devuelve 200 con `integro=false` ante hash distinto y 410 si falta binario; no exponer ruta interna.
- **CA-06:** Carga, verificación y descarga generan trazabilidad según operación sin incrementar versión de evidencia por sí solas (criterio interno de v0.4, pendiente de homologación y pruebas). Verificar acceso al encabezado SHA-256 desde frontend autorizado y consistencia ante error de persistencia.

### HU-04: Editar o dar de baja evidencia preservando cadena de custodia (`RF-04.05`)

**Como** Capturista, **quiero** modificar o desactivar evidencia indicando motivo, **para** corregir datos sin perder el historial forense.

- **CA-01:** `PUT /api/v1/capturista/evidencias/{id_evidencia}` exige `motivo` (mín. 5 caracteres), incrementa `version` cuando cambia datos y guarda `datos_anteriores`/`datos_nuevos` en custodia. Sin cambios: 400; sin motivo: 422. Aplicar controles históricos HU-10.
- **CA-02:** `PATCH /api/v1/capturista/evidencias/{id_evidencia}/baja` marca `activo=FALSE`, exige motivo e incrementa versión; DELETE físico responde 405.
- **CA-03:** `GET /api/v1/capturista/evidencias/{id_evidencia}/custodia` entrega movimientos en orden ascendente por `id_movimiento` (criterio interno actualizado); la UI puede invertir. No se modifica el historial para ordenar la presentación.
- **CA-04:** INVESTIGADOR autorizado con rol general CAPTURISTA y asignación activa consulta custodia; registrar lectura en bitácora. Sin asignación activa o con CONSULTOR directo se deniega.
- **CA-05:** La modificación/baja y sus registros de custodia/auditoría son consistentes; una operación rechazada no incrementa versión ni registra modificación exitosa. Verificar inmutabilidad PostgreSQL y rollback en base desechable.
- **CA-06:** Versión de evidencia y versión de plantilla son independientes; adjuntos, relaciones y etiquetas registran la versión de evidencia vigente, sin cambiarla por sí solos. Homologar servicio único de custodia antes de cerrar pruebas.

### HU-05: Relacionar entidades, etiquetar y visualizar grafo (`RF-04.06`)

**Como** Capturista, **quiero** vincular entidades del mismo caso, etiquetarlas y verlas en un grafo, **para** identificar patrones de la investigación.

- **CA-01:** `POST /api/v1/capturista/evidencias/{id_evidencia}/relaciones` impide autorrelaciones (422), vínculos entre casos distintos (422) y duplicados activos del mismo tipo en cualquier dirección (409). Los extremos deben estar activos y pertenecer al mismo caso autorizado; comprobar unicidad ante concurrencia en PostgreSQL.
- **CA-02:** `GET /api/v1/capturista/casos/{id_caso}/grafo` entrega `nodos` y `aristas` activos y autorizados, aptos para renderizado, sin revelar casos ajenos o relaciones con extremos inactivos.
- **CA-03:** Asignar/retirar etiquetas (`POST .../etiquetas`, `DELETE .../etiquetas/{id_etiqueta}`) registra `ETIQUETA`/`QUITAR_ETIQUETA` sin borrar evidencia.
- **CA-04:** Baja lógica de relación mediante `PATCH /api/v1/capturista/relaciones/{id_relacion}/baja`, con motivo y trazabilidad; conservar origen/destino. Validar custodia de ambos extremos y versión vigente; política específica de baja con extremo inactivo pendiente (variante condicionada).
- **CA-05:** Escrituras de relaciones/etiquetas respetan asignación y estatus; lectura/grafo no conceden escritura. Propuesta de visibilidad de etiquetas: nombres asociados a casos autorizados sin revelar asociaciones ajenas; colisión global y alta de nuevas etiquetas por acordar. No marcar esta variante como validada antes de homologarla.
- **CA-06:** Ejecutar los escenarios propios de T24 con fixtures comunes y PostgreSQL desechable, incluyendo permisos, bajas, duplicados, concurrencia y rollback; actualmente los 20 casos previstos de 17 funciones no acreditan ejecución por falta del fixture común en la ubicación esperada.

### HU-06: Buscar y filtrar evidencias del caso (`RF-04.07`)

**Como** Capturista o Investigador, **quiero** buscar evidencia por texto, tipo, etiqueta o fechas, **para** localizar datos clave rápidamente.

- **CA-01:** `GET /api/v1/capturista/casos/{id_caso}/evidencias` filtra `q` (valor, atributos, fuente, herramienta y notas), `tipo`, `etiqueta` independiente, `id_capturista`, `desde`, `hasta`, `con_archivo` e `incluir_bajas`; devuelve `total`, `page`, `limit`, `items`.
- **CA-02:** Paginación 20 por defecto, máximo 100; filtros combinados, bajas excluidas por defecto, comodines escapados; sin ampliar permisos.
- **CA-03:** `incluir_contenido=true` añade atributos/notas autorizados y no binarios; `false`/omisión conserva resumen. Política final de doble credencial para este parámetro pendiente, sin eliminar unilateralmente acceso humano autorizado.
- **CA-04:** Rango de búsqueda usa `fecha_obtencion`, no fecha de registro/carga; comprobar extremos y zona horaria al homologar. Consultas JSONB no deben exponer ni inferir datos reservados `_plantilla` o de casos ajenos.

### HU-07: Administrar evidencias con permisos globales (RF-04.01 a RF-04.07)

**Como** Administrador, **quiero** gestionar evidencias de cualquier caso habilitado para escritura, **para** corregir o supervisar registros sin asignación individual.

- **CA-01:** ADMINISTRADOR registra, modifica y da de baja lógica en ABIERTO y EN INVESTIGACION sin asignación activa.
- **CA-02:** EN PAUSA/CERRADO impiden escrituras de evidencia, archivos, relaciones y etiquetas; lectura se conserva según permisos, incluidas operaciones sensibles auditadas.
- **CA-03:** Atribuir operaciones al administrador autenticado en custodia/auditoría; no permitir eliminación física.
- **CA-04:** `GET /api/v1/capturista/estadisticas` de E4 solo para ADMINISTRADOR; validar registros activos, fechas de registro/carga, atribución de carga y conteos sin duplicación. Zona horaria/filtros por homologar; E8 no depende de esta ruta.

### HU-08: Consultar el resumen del expediente (integración E3; extensión condicionada E10)

**Como** usuario autorizado del módulo de casos, **quiero** consultar el resumen de evidencias, **para** presentar el estado de captura del expediente.

- **CA-01:** `GET /api/v1/capturista/casos/{id_caso}/resumen` retorna en `data` `id_caso`, `total_evidencias`, `total_archivos`, `total_relaciones`, `ultima_captura`, `capturistas`, `por_tipo_entidad`.
- **CA-02:** Conteos activos exactos sin duplicaciones; caso vacío devuelve ceros, listas vacías y `ultima_captura=null`. Verificar con varios adjuntos/relaciones y bajas (PI-07, PI-12); no confundir conteo de hash registrado con verificación física.
- **CA-03:** E10 reutiliza el mismo resumen, sin rutas nuevas ni detalle, atributos, etiquetas o binarios; consulta ordinaria JWT permanece autorizada por expediente. Compatibilidad funcional de E10 reportada mediante simulación, no consumo real.
- **CA-04 (condicionado):** llamada E10 identificada como delegada exige JWT institucional del usuario y API Key `evidencias:resumen`, ambas válidas, más permiso del usuario en el caso. Clave sola, identidad arbitraria, clave `evidencias:leer` de E9 o alcance incorrecto no autorizan. Credencial inválida/expirada/revocada: 401; permiso/alcance insuficiente: 403, según contrato institucional final.
- **CA-05 (condicionado):** validar emisión, vinculación vigente, revocación, restricción del token delegado al servicio/operación y rechazo de omisión de clave; no habilitar acceso delegado E10 hasta resolver E1/E2/E10 y verificar escenarios. Propuesta E4 de intercambio bajo demanda no constituye decisión definitiva de emisión.

### HU-09: Recuperar evidencias autorizadas para RAG (integración E9)

**Como** usuario autenticado del agente de IA, **quiero** recuperar atributos y notas de las evidencias que puedo consultar, **para** obtener respuestas fundamentadas sin consultar individualmente cada registro.

- **CA-01:** Consulta delegada exige JWT válido y API Key activa `evidencias:leer`; credencial ausente en solicitud identificada como delegada o inválida deniega; no fallback a JWT ante clave inválida ni aceptación de `id_usuario` arbitrario. Identificación inequívoca de delegación sin clave en rutas compartidas pendiente con E2/E9; prueba final condicionada.
- **CA-02:** Clave insuficiente no autoriza; clave válida no amplía acceso a expedientes, roles o datos.
- **CA-03:** `incluir_contenido=true` devuelve atributos/notas autorizados por página, sin binarios ni metadatos internos no autorizados; `false` conserva resumen. Bajas excluidas por defecto; política exacta de doble credencial para el parámetro por homologar.
- **CA-04:** E9 no reutiliza contenido indexado para usuarios no autorizados; comprobar intermodularmente cuando E9 consuma efectivamente la API. No confundir revisión SQL directa con integración API.
- **CA-05:** Delegación E9 limitada a listado y detalle: no resumen, estadísticas, grafo, custodia, archivos, catálogos ni escrituras. Clave `evidencias:resumen` E10 no autoriza operaciones E9.

### HU-10: Capturar con plantillas compatibles (`RF-04.08`)

**Como** capturista autorizado, **quiero** formularios compatibles con plantillas OSINT, **para** capturar datos consistentes sin depender permanentemente de E5 y conservar su procedencia histórica.

- **CA-01:** Se mantienen doce tipos; siete plantillas E5 se proyectan sobre nueve claves compatibles y las restantes usan catálogo local; no se altera la semilla aprobada.
- **CA-02:** Normalizar campos según catálogo v0.4; separar contexto, atributos y referencias; validar arreglos por elemento, conservar opciones valor/etiqueta y equivalencias explícitas sin pérdida. No inventar equivalencias pendientes.
- **CA-03:** Ausencia, incompatibilidad o indisponibilidad admisible permite ofrecer captura local explícita a usuario autorizado antes de elegir la definición externa; nunca ocultar 401/403 ni cambiar silenciosamente la selección E5 durante guardado. Mantener registros existentes.
- **CA-04:** ALIAS con/sin plataforma conserva principal acordado; PERFIL_RED_SOCIAL usa URL. DOMINIO/IP valida subtipo y valor compatibles con proyección, no solo nombre de plantilla.
- **CA-05:** IMAGEN/DOCUMENTO requieren archivo permitido para considerar completa la evidencia; distinguir pendiente de archivo, no crear adjunto automáticamente por referencia E5.
- **CA-06:** Adaptador consulta listado, detalle e histórico vía JWT a servicio confiable: `GET /api/v1/plantillas` (filtros `tipo_entidad`, `activa`, respuesta `total/data` con id,nombre,tipo_entidad,version,activa); `GET /api/v1/plantillas/{id}` y `GET /api/v1/plantillas/{id}/versiones/{version}` con `campos[]`. Historial inmutable, versión entera positiva. Propagar 401/403 en los tres caminos. API real/YAML definitivos pendientes; simulaciones no acreditan consumo integrado (CAT-09).
- **CA-07:** Conservar valores canónicos y etiquetas, `multiple`, metadatos de visibilidad/solo lectura, ayuda, sección y orden; interpretar validación compatible y aplicar controles en backend. No confiar en cliente para identidad/contexto (CAT-04, CAT-10).
- **CA-08:** E5 conserva ID/versión efectivamente aplicados mediante referencia verificable, distinta de `evidencias.version`. Backend controla `_plantilla` en `evidencias.atributos` JSONB (criterio de persistencia sin cambio SQL, pendiente de homologación/pruebas); local sin ID/version externos (CAT-11).
- **CA-09:** Si definición cambia durante captura, detectar discrepancia y no guardar con otra definición. Contrato interno en homologación: 409 `PLANTILLA_VERSION_CONFLICTO` y recarga explícita, con `detail.version_vigente` cuando corresponda. Para detalle/edición histórica usar identidad exacta sin sustitución por vigente/local (CAT-11/CAT-12).
- **CA-10 (contrato interno en homologación):** catálogo y alta exponen/usan `referencia_plantilla` coherente. Referencia E5 exige origen, ID real y versión entera positiva; local solo origen. Referencia incompleta, incompatible o ID/version en local: 422. `SIN_REFERENCIA` nunca admisible en alta (CAT-11/CAT-13); compatibilidad antigua por validar.
- **CA-11 (contrato interno en homologación):** detalle expone `referencia_plantilla`, `definicion_plantilla` con identidad/proyección/campos exactos, `edicion_habilitada` y `error_plantilla_historica`. Si no se recupera definición exacta, conserva lectura autorizada, definición null, edición deshabilitada y mensaje; PUT responde 409 `PLANTILLA_HISTORICA_NO_DISPONIBLE`, sin bloquear otras operaciones autorizadas por ese solo motivo. 401/403 externos se propagan (CAT-12).
- **CA-12 (propuesta SIN_REFERENCIA):** históricos sin metadatos se distinguen de CATALOGO_LOCAL; no añadir marcas retroactivas ni reclasificar. Edición con definición local aplicable y preservación si es segura, de otro modo bloquear. Metadatos externos dañados no se degradan a SIN_REFERENCIA/local; aceptación del tercer origen pendiente de Moi y formalización (CAT-13).
- **CA-13:** PUT sin `atributos` conserva íntegramente el objeto; con cambios, mantener históricos intactos y rechazar nuevos desconocidos, cambios en no editables o metadatos `_plantilla`. No migrar ni normalizar innecesariamente históricos; booleano no equivale a número. Respetar eliminación explícita de opcionales editables según contrato homologado sin borrar protegidos/omitidos. No eludir bloqueo histórico omitiendo atributos (CAT-14/CAT-18).
- **CA-14 (proyección pendiente):** resolver/excluir campos institucionales desde ruta/E3/JWT, sin duplicar identidad, procedencia o contexto ni exigir ocultos administrados por servidor. Campo principal por tipo; referencias/vínculos no son adjuntos o relaciones automáticas. Verificar equivalencias pendientes sin alterar semilla (CAT-15).
- **CA-15:** Definición vigente inactiva, incompleta o tipo erróneo no se ofrece como externa válida; comprobar también camino de compatibilidad. Recuperación histórica válida no se rechaza solo por inactividad actual; exige ID, versión y proyección explícitos, sin inferirlos (CAT-16).
- **CA-16 (contrato interno en homologación):** alta externa seleccionada e indisponible/incompleta devuelve 503 `PLANTILLA_NO_DISPONIBLE`. Frontend distingue `detail.codigo` y muestra `detail.mensaje`, ofrece recarga solo para conflicto de versión, bloquea edición histórica cuando corresponde y alta externa con referencia incompleta. Otros 409 no activan recarga errónea; 401/403 no hacen fallback (CAT-17).
- **CA-17:** Altas/ediciones rechazadas no alteran evidencia, versión ni custodia de éxito; cambios válidos conservan referencia y trazabilidad. Probar en backend y UI con escenarios simulados y, cuando estén disponibles, definiciones reales E5; distinguir resultados reportados de ejecución propia (CAT-18).

---

## 5. Trazabilidad y verificación

### 5.1 Cobertura funcional e intermodular

| Requisito / acuerdo | Historias | Verificación prevista | Matriz v0.4 |
| --- | --- | --- | --- |
| RF-04.01 | HU-01, HU-07 | Asignación activa, administrador global, filtros y denegación CONSULTOR | M05, M07, M17 |
| RF-04.02 | HU-02, HU-07, HU-10 | Doce tipos, 44 campos locales, principal, formatos y proyección | M03, M08, M10–M13 |
| RF-04.03 | HU-02, HU-07, HU-10 | Procedencia, límites, actor real, protección de contexto | M03, M04, M11, M12 |
| RF-04.04 | HU-03, HU-10 | Archivos, hash, límites, lectura sensible, privacidad, integridad | M01, M03, M04, M07, M14 |
| RF-04.05 | HU-04, HU-05, HU-07, HU-10 | Inmutabilidad, versión vigente, cambios/bajas, orden y preservación | M04, M09, M20, M28 |
| RF-04.06 | HU-05 | Relaciones, unicidad, etiquetas, grafo, permisos, fixtures T24 | M20, M28 |
| RF-04.07 | HU-06, HU-09 | Filtros, fechas, JSONB, paginación y alcance | M03, M16, M17, M18 |
| RF-04.08 | HU-02, HU-10 | CAT-01 a CAT-18, adaptación, históricos, errores y UI | M08–M14 |
| A01 / A02 E1/E2 | Transversal | Montaje, auth común, estado/rol vigente, auditoría, infraestructura | M01–M06, M24, M29 |
| A03 E3 | HU-01, HU-03, HU-04, HU-08 | Resumen y lectura sensible INVESTIGADOR | M07, M14, M15 |
| A05 E5 | HU-02, HU-10 | JWT, proyección, referencia, vigencia/histórico, respaldo permitido | M08–M14 |
| A07 E7 | HU-01, HU-03, HU-04, HU-05, HU-09 | Denegación directa, sin consumo positivo E4 exigido | M17 |
| A08 E8 | HU-07, HU-08; prueba intermodular | SQL activo, conteos, fechas y atribución (PI-07/PI-12) | M15, M16 |
| A09 E9 | HU-06, HU-09 | Doble credencial, alcance, contenido autorizado | M05, M06, M18 |
| A10 E10 | HU-08 CA-03 a CA-05 | Resumen reutilizado; pruebas delegadas condicionadas | M05, M19 |
| RNF-04.01 a RNF-04.07 | Transversal | Seguridad, auditoría, formato, privacidad, UI, contrato y pruebas | M01–M07, M13, M21–M24, M29 |

### 5.2 Criterios nuevos y enlace al plan de pruebas

El plan vigente v0.3 tiene 90 escenarios diseñados, no ejecutados en aquella revisión. Los identificadores siguientes ya existen allí; se conservan como referencias de partida para ampliar variantes en el plan v0.4. No se asignan aquí nuevos IDs de pruebas ni se modifica el plan vigente.

| Área | Criterios de esta versión | Referencia existente / trabajo pendiente |
| --- | --- | --- |
| Listado, detalle e histórico E5; vigencia y proyección | HU-10 CA-06, CA-14, CA-15; CAT-09, CAT-15, CAT-16 | PU-28, PU-50, PI-14: ampliar históricos, 401/403, campos institucionales y compatibilidad. |
| Campos, principal y preservación | HU-02 CA-05/06; HU-10 CA-07/13/14; CAT-10, CAT-14/15/18 | PU-35, PU-36, PU-51, PA-13: ampliar equivalencias, protección y valores históricos. |
| Referencia y conflicto de alta | HU-10 CA-08/09/10/16; CAT-11, CAT-13, CAT-17 | PU-52, PU-53, PI-16, PA-17: actualizar protocolo de 409/503/422, referencias locales/externas. |
| Edición histórica / SIN_REFERENCIA | HU-10 CA-11/12/13/17; CAT-12–CAT-14, CAT-18 | PU-54, PI-16, PA-17/18: ampliar identidad histórica, bloqueo, preservación; variante SIN_REFERENCIA condicionada. |
| Custodia, adjuntos y relaciones | HU-03 CA-06, HU-04 CA-03/05/06, HU-05 CA-04/05/06 | Revisar escenarios de RF-04.04/05/06; homologar orden/versiones, fixtures T24, concurrencia y rollback. |
| Resumen y estadísticas | HU-07 CA-04, HU-08 CA-01/02 | PI-07/PI-12: conteos, bajas, atribución y fechas. |
| Delegación E9/E10 y roles vigentes | HU-09 CA-01/05, HU-08 CA-03/04/05; RNF-04.01 | Ampliar seguridad E9 y añadir variantes E10 condicionadas en plan v0.4; no habilitar E10 antes de acuerdos institucionales. |

## 6. Decisiones pendientes y control de versión

### 6.1 Estado de decisiones

| Tema | Estado al corte documental y condición de cierre |
| --- | --- |
| Autenticación E1/E2 y montaje E4 | Acuerdo de alcance; firma/retorno de dependencias, sesiones, revocación, rol vigente, eventos frontend y códigos efectivos por homologar. Parches E1 publicados, montaje y prueba E4 pendientes. |
| E9 y E10 | E9 alcance lista/detalle acordado; identificación de origen delegado sin clave y `incluir_contenido` por cerrar. E10 compatibilidad funcional y viabilidad de alcance exclusivo confirmadas, emisión/validación delegadas pendientes. No aprobar acceso delegado por simulación. |
| Interfaz E5 | Tres rutas e historial inmutable acordados; YAML definitivo no revisado y API real no acreditada. Confirmar ID, esquemas y errores exactos, proyecciones y disponibilidad. |
| Arturo–Moisés | Contrato interno de referencia/definición, errores estructurados, preservación, equivalencias, vigencia y proyección institucional en homologación; SIN_REFERENCIA es propuesta pendiente de confirmación de Moi. |
| Evidencia, custodia y adjuntos | Criterios internos de incremento de versión por cambio/baja y orden ascendente por ID definidos; homologar servicio y transacciones, límite configurable y ejecución PostgreSQL/API/UI. |
| Relaciones/etiquetas | Confirmar visibilidad de nombres, colisión global, baja con extremo inactivo y custodia de ambos extremos; fixtures T24 comunes pendientes. |
| Fechas y estadísticas | ADMINISTRADOR, búsqueda por obtención y actividad por registro/carga como criterios internos; homologar zona horaria, límites, filtros y conteos con responsables. |
| Pruebas y consolidación | E1 reportó 38 pruebas aprobadas en su parche; Arturo reportó 14 previas en PG16 desechable/E5 simulado, sin resultado nuevo acreditado de los 21 casos previstos; Moi sin build integrado acreditado al corte; T24 20 casos previstos con fixture pendiente. No son resultados de ejecución de esta revisión. Repetir y registrar evidencia por commit/entorno; preservar volúmenes y SQL aprobado. |

### 6.2 Registro de cambios

- **v0.1:** requerimientos iniciales.
- **v0.2:** adecuación general y HU-07 a HU-10.
- **v0.3 (06/12/2026):** acuerdos E3/E5/E7, ALIAS, lectura sensible, revisión estática E8, trazabilidad y criterios adicionales.
- **v0.4 (07/12/2026):** conserva ocho RF, siete RNF y diez HU, con sus CA previos actualizados cuando corresponde. Incorpora acuerdos E1/E2/E10, criterios internos de versionamiento/custodia, contrato de plantillas y recuperación histórica, propuesta SIN_REFERENCIA, protección de atributos, alcance delegado y trazabilidad con M01–M29 y CAT-01–CAT-18. Se mantiene HU-08 como historia de resumen, extendida para E10 condicionado; no se añade noveno RF ni ruta de resumen adicional. Documento de requerimientos en revisión; OpenAPI v1.3.0, modelo de datos v0.4 y plan v0.4 pendientes de actualización independiente.

### 6.3 Referencias

- [Requerimientos v0.3, versión anterior](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/f0daa65ed0a130191aeba643e2537cdb416d0c9e/docs/02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md), blob leído `a649f0b86295a3ccb2ba3172b05093b676918f9d`.
- [Alcance v0.3](../01_alcance/Alcance_Modulo4_UDINT_v0.3.docx).
- [Minuta de acuerdos v0.4](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx), acuerdos A01/A02/A03/A05/A07/A08/A09/A10, criterios internos 6.2.
- [Matriz de adecuaciones v0.4](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx), M01–M29 y hoja de decisiones técnicas.
- [Catálogo v0.4](catalogo_de_tipos_de_entidades.md), blob leído `e4ce8f90e674eca3b23ad9ffd6058d04c9ade336`, secciones 4–6.
- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql), blob de referencia `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [OpenAPI vigente v1.2.0](../04_integracion/openapi_eq04.json), [notas de contrato](../04_integracion/NOTAS_CONTRATO_EQ04.md) y [plan vigente v0.3](../05_pruebas/plan_de_pruebas.md). Las versiones objetivo no están publicadas por este borrador.
- [Central UDINT, corte b9e0dc7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9); PR [#22 E8](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/22), [#25 E3](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/25), [#26 E3](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/26) según minuta/matriz; estado de integración no certificado en esta revisión.
- [Plantillas E5 (siete JSON, corte anterior)](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json). YAML definitivo pendiente.
- [Candidato Arturo](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/67e46b0fccb359d754d77ee86f07ce58aac9247e), [candidato Moisés](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/3426d026f51d5022ee999192809750bca81ed4e6), candidato Juan `495d234`, T24 `1525469`/`467e0c6`: referencias de las inspecciones registradas en minuta y catálogo, no nuevas auditorías de ejecución.

**Nota de consistencia documental:** M09 de la matriz v0.4 menciona `cap_tipos_entidad.atributos` en la columna de componente. La minuta, alcance y catálogo v0.4 ubican `_plantilla` en `evidencias.atributos` (JSONB); se adopta esta última ubicación para los requerimientos y se deja pendiente corregir la referencia de M09 al actualizar la matriz. No se modifica la matriz publicada ni la migración.

Esta actualización documental no modifica el SQL aprobado, el código, las ramas ni los demás entregables. Los acuerdos y propuestas se expresan como requisitos y criterios por verificar, no como resultados de implementación o pruebas.
