# Requerimientos Detallados e Historias de Usuario

> **Actualización de cierre — 8 de diciembre de 2026 (T08).** Se conservan los ocho RF, siete RNF y criterios de aceptación. Ocho RF con escenarios seleccionados comprobados. El listado actual devuelve resúmenes; incluir_contenido se mantiene únicamente como antecedente de trabajo futuro. A23 (excluir metadatos internos de búsqueda) pendiente. E5 versionado comprobado en demo, no homologación externa. Rama definitiva de entrega: `demo-equipo4`; código funcional `22aa690`; contrato final `1.5.0` (`dfb9ba1`). Véase [reporte final de pruebas](../05_pruebas/04_Reporte_de_Pruebas.md). Los cortes, propuestas, incidencias y resultados anteriores que se conservan en el cuerpo son antecedentes históricos o criterios de diseño; no describen por sí solos el estado actual ni acreditan aceptación exhaustiva.


**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 8  
**Versión:** 0.5 — 8 de diciembre de 2026
**Estado:** entrega final documental; requisitos de diseño y aceptación, no certificación de implementación ni de integración central.

---

## 1. Alcance y roles del módulo

El Módulo Capturista es la fuente estructurada y trazable de evidencia OSINT de la plataforma UDINT. Permite consultar casos autorizados, capturar y conservar evidencias, gestionar adjuntos, relaciones y etiquetas, y ofrecer información a los módulos consumidores dentro de los límites acordados. No administra usuarios, credenciales ni casos; no ejecuta herramientas OSINT automáticamente, genera reportes generales, opera el motor RAG ni implementa chatbots o interfaces de voz propias. Se preservan los ocho RF de la asignación: seis obligatorios (M) y dos deseables adoptados (S), sin eliminar ninguno.

| Rol o identidad | Permisos en el módulo |
| :--- | :--- |
| **ADMINISTRADOR (general)** | Acceso global, sin asignación; escritura solo en ABIERTO o EN INVESTIGACION. La identidad real queda registrada en custodia y auditoría. Estadísticas propias E4 de acceso administrativo. |
| **CAPTURISTA (general)** | Lectura de casos con asignación activa compatible; escritura únicamente con asignación activa CAPTURISTA y estatus habilitado. |
| **INVESTIGADOR (contextual)** | CAPTURISTA general con asignación INVESTIGADOR activa: lectura y análisis del caso, incluyendo custodia, verificación SHA-256 y descarga autorizada; sin escritura por ese rol contextual. Registrar operaciones sensibles. |
| **CONSULTOR (general)** | Sin acceso directo a endpoints E4 durante esta fase, incluso con asignación INVESTIGADOR o delegación. E7 queda fuera de la integración directa E4 y conserva la responsabilidad sobre sus propias vistas, API, permisos, máscaras y auditoría. |
| **Servicio E9 (identidad técnica, no rol)** | Acceso delegado por API fuera de la entrega. Con delegación deshabilitada no se acepta JWT delegado ni X-API-Key tras autenticar al usuario. El contrato previo se conserva como antecedente de trabajo futuro (HU-09). |
| **Servicio E10 (identidad técnica)** | Acceso delegado fuera de la entrega. Se conserva el resumen ordinario JWT para usuarios autorizados (E3). Los criterios positivos de delegación quedan como trabajo futuro (HU-08 CA-03–05). |

**Reglas transversales:** ADMINISTRADOR, CAPTURISTA y CONSULTOR son los roles generales; INVESTIGADOR es contextual y SERVICIO no es un rol general. Una asignación contextual no eleva el rol general. Solo ABIERTO y EN INVESTIGACION admiten escrituras; EN PAUSA y CERRADO son de solo lectura incluso para administradores. Consultas sensibles autorizadas pueden generar auditoría o custodia sin mutar la evidencia. No hay borrado físico. Una API Key sola no identifica a un usuario ni habilita operaciones adicionales. El backend decide los permisos; ocultar botones en el frontend no sustituye esa validación.

**Criterio documental:** acordado = compromiso comunicado; candidato = implementación en revisión; verificado estáticamente no equivale a probado en ejecución; reportado = resultado informado por otro integrante; condicionado/propuesto = pendiente de confirmación o dependencia. Los siguientes requisitos son objetivos de aceptación, no una certificación del código actual. La delimitación fue aprobada por los cuatro integrantes. Según la comunicación de Juanfra sobre E1, la entrega central se limita a documentación en `docs/Equipo04/`; el código candidato permanece en el [repositorio exclusivo E4](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/demo-equipo4). No se acredita una aprobación docente de reducción de requisitos ni una fusión del código E4 en main central. E3 y E5 se mantienen completos en alcance; E5 tiene implementación parcial. Los CA de delegación positiva se conservan como trabajo futuro, no como condiciones de entrega actual.

---

## 2. Requerimientos Funcionales (`RF-04.01` a `RF-04.08`)

- **RF-04.01 — Listado de casos asignados (M):** mostrar al CAPTURISTA solo casos con asignación activa compatible (`asignaciones_caso`); ADMINISTRADOR tiene acceso global sin exigir asignación. Incluir folio, título, categoría, prioridad, estatus, `roles_en_caso`, `fecha_asignacion`, `total_evidencias` y `ultima_actualizacion`, con filtros por estatus y texto (`q`). Para administradores sin asignación, representar su ausencia sin inventar roles o fechas; esquema exacto por homologar en OpenAPI. E3 conserva la administración de casos, asignaciones y sus estados.
- **RF-04.02 — Alta estructurada de 12 tipos de entidad OSINT (M):** el capturista autorizado o administrador registra evidencias según `cap_tipos_entidad`: `PERSONA`, `ALIAS`, `CORREO`, `TELEFONO`, `DOMINIO`, `IP`, `PERFIL_RED_SOCIAL`, `UBICACION`, `ORGANIZACION`, `VEHICULO`, `IMAGEN`, `DOCUMENTO`. Conservar los 44 campos locales aprobados, validar tipo activo, formato y campos aplicables; derivar `valor_principal` en servidor según el catálogo v0.4, máximo 500 caracteres sin truncamiento silencioso. ALIAS utiliza `plataforma:usuario` si la plataforma se conoce y solo `usuario` si se desconoce; PERFIL_RED_SOCIAL conserva `url_perfil`. No cambiar el tipo de una evidencia al editarla. Incluye consulta, modificación autorizada y baja lógica conforme a RF-04.05. No añadir tipos o modificar la semilla SQL por adecuaciones de plantillas.
- **RF-04.03 — Metadatos obligatorios de procedencia (M):** exigir `fuente` (máx. 300), `herramienta` (máx. 150) y `fecha_obtencion` (ISO 8601, no futura); `notas` opcional (máx. 5000). Asignar `id_capturista` desde la identidad autenticada, incluido ADMINISTRADOR al registrar. Los campos de contexto institucional de E5 no sustituyen metadatos propios ni habilitan suplantación. `fecha_obtencion` se distingue de fecha de registro/captura del sistema.
- **RF-04.04 — Carga segura de archivos e integridad SHA-256 (M):** admitir adjuntos PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX, XLSX, sujetos a compatibilidad de tipo de entidad, extensión, firma binaria y MIME real; máximo de referencia 20 MB configurable (`MAX_ARCHIVO_MB`). Almacenar fuera de rutas públicas (`EVIDENCIAS_DIR`, `/data/evidencias`), calcular `hash_sha256` en servidor y verificar antes de cada descarga; ofrecer `GET /archivos/{id_archivo}/verificacion` y `GET /archivos/{id_archivo}/descarga`. IMAGEN requiere archivo de imagen y DOCUMENTO un archivo permitido compatible; distinguir evidencia pendiente de archivo de evidencia completa. INVESTIGADOR autorizado puede verificar y descargar sin permiso de carga. Archivo alterado no se descarga; archivo ausente devuelve 410 sin contenido. Registrar operaciones de integridad y descarga, conservar la privacidad de ruta interna y exponer `X-Hash-SHA256` a clientes autorizados. E1 publicó el ajuste CORS, pendiente de verificación integrada E4.
- **RF-04.05 — Cadena de custodia inmutable y sin borrado físico (M):** registrar alta, modificación con `motivo` obligatorio y datos anteriores/nuevos, baja lógica, carga/descarga/verificación, relaciones y etiquetas en `cap_cadena_custodia` según la operación. Solo inserción; prohibir borrado físico de evidencia en API (405) y por restricciones/triggers de PostgreSQL aprobados. INVESTIGADOR autorizado consulta custodia sin modificarla; auditar esa lectura en bitácora común. Criterio interno v0.4: incrementar `evidencias.version` por modificación de datos o baja; archivos, relaciones y etiquetas registran custodia con versión vigente, sin incrementar por sí solos. API de custodia ascendente por `id_movimiento`; la UI puede invertir para presentación. Homologar servicio único de custodia/bitácora, transacciones y compensación de archivos ante errores; probar que un rechazo no deja una modificación o registro de éxito inconsistente. Versión de evidencia y versión de plantilla E5 son independientes.
- **RF-04.06 — Relaciones entre entidades y etiquetas (S, adoptado):** permitir a actores con escritura crear relaciones entre evidencias distintas, activas y del mismo caso, conservando origen y destino y unicidad activa por par no ordenado y tipo; permitir baja lógica de relaciones con motivo. Grafo `GET /casos/{id_caso}/grafo` presenta nodos y aristas activas autorizadas. Asignar y quitar etiquetas mediante las operaciones previstas, con registro de custodia; no borrar evidencias. Conservar trazabilidad en ambos extremos de relaciones según homologación de custodia. H24-05 permite retirar una relación activa con uno o ambos extremos inactivos, por actor humano con escritura en el mismo expediente editable, con custodia de ambos extremos. H24-06.2: visibilidad restringida publicada en 56cbad7; la política completa de reutilización concurrente, color global y riesgo residual de inferencia continúa pendiente de aprobación. No ampliar acceso.
- **RF-04.07 — Búsqueda y filtrado avanzado con paginación (M):** búsqueda dentro del caso por `q` sobre `valor_principal`, atributos de negocio, `fuente`, `herramienta` y `notas` (escapar comodines `%`; homologar búsqueda JSONB sin exponer metadatos reservados). Combinar filtros `tipo`, `etiqueta` independiente de `q`, `id_capturista`, `desde`, `hasta` (fecha de obtención), `con_archivo`, `incluir_bajas` y `page`, `limit` (20 por defecto, máximo 100). Excluir bajas por defecto; `incluir_contenido=true` agrega atributos/notas autorizados al listado paginado, sin binarios; `false` u omisión conserva el resumen. Ningún filtro, total, grafo o parámetro permite consultar casos ajenos o información no autorizada. Zona horaria y límites temporales por homologar. `incluir_contenido` se conserva como criterio contractual de consulta humana autorizada, sin acceso delegado; su implementación debe verificarse y no se acredita por esta revisión.
- **RF-04.08 — Formularios dinámicos e integración con plantillas (S, adoptado):** `GET /api/v1/capturista/tipos-entidad` ofrece campos dinámicos según la definición aplicable y su procedencia. Las siete plantillas E5 se proyectan sobre nueve claves E4 conforme al catálogo v0.4; VEHICULO, IMAGEN y DOCUMENTO conservan formulario local. E5 confirmó listado, detalle vigente e histórico mediante JWT, historial inmutable y versión entera positiva. Normalizar y validar proyecciones, formatos, cardinalidad, opciones, campo principal y metadatos; preservar procedencia y atributos históricos. Permitir respaldo local explícito en ausencia/incompatibilidad/indisponibilidad admisible, nunca para ocultar 401/403 o sustituir una definición externa ya elegida. Contrato interno, casos límite y criterios de aceptación se especifican en 2.1 y HU-10. La API/YAML definitivos de E5 y la homologación de candidatos siguen pendientes; no se certifica integración real.

### 2.1 Reglas derivadas de RF-04.08: definición, referencia y preservación

Se conserva el catálogo local y el esquema SQL aprobados. Los puntos siguientes precisan RF-04.08 y RF-04.02/03/05; no crean requisitos oficiales adicionales.

| Tema | Criterio de diseño / estado |
| --- | --- |
| Interfaz E5 declarada | `GET /api/v1/plantillas` con filtros opcionales `tipo_entidad`, `activa` y respuesta `{total,data}`; `GET /api/v1/plantillas/{id}`; `GET /api/v1/plantillas/{id}/versiones/{version}`. JWT dirigido solo al servicio confiable configurado. API definitiva y YAML exacto aún por revisar; no añadir estas rutas externas a paths E4. |
| Proyección | `cuenta` se desdobla a ALIAS/PERFIL_RED_SOCIAL y `dominio_ip` a DOMINIO/IP; validar tipo explícito, subtipo y campo principal por clave, no por ID de plantilla ni primer obligatorio. Usar correspondencias y equivalencias acordadas del catálogo v0.4 (p. ej. X (Twitter)/X, Móvil/MOVIL). Variantes sin equivalente requieren homologación, sin conversiones inventadas. |
| Campos | `tipo_dato` a `tipo`, `obligatorio` a `requerido`, `lista` a `seleccion`; `multiple=true` exige arreglo validado por elemento. Conservar valores canónicos y pares valor/etiqueta (`opciones_detalle`), `solo_lectura`, `oculto`, `fuente`, `plantilla_destino`, `validacion`, `ayuda`, `seccion`, `orden` según catálogo. No convertir tipos desconocidos automáticamente a texto ni ejecutar validaciones externas arbitrarias. |
| Contexto | Acuerdo funcional Arturo/Moisés: resolver `id_caso`, `numero_caso`, `id_capturista` desde ruta autorizada, E3 y JWT (autor original en PUT); omisión permitida; si llegan coincidentes se descartan, si difieren 422; conservar históricos intactos. Clasificación de otros campos institucionales/analíticos pendiente; no imponerlos como obligatorios por defecto. No duplicar metadatos de E4. Vínculos y referencias no crean automáticamente relaciones ni adjuntos; E5 referencia `id_evidencia`. |
| Alta | Contrato interno en homologación: `referencia_plantilla` como `{origen: EQUIPO_5, id, version}` o `{origen: CATALOGO_LOCAL}`. ID real y versión entera positiva de E5; tipo exacto del ID sujeto al YAML. La referencia del catálogo y alta debe coincidir con la definición, tipo/proyección y vigencia comprobados. Local sin ID/version remotos; compatibilidad antigua debe cumplir controles equivalentes o retirarse por acuerdo. |
| Procedencia | `_plantilla` administrada por backend dentro de `evidencias.atributos` (JSONB), sin cambio de esquema ni nueva migración; preservar origen, ID y versión efectivos. `SIN_REFERENCIA` es acuerdo funcional confirmado por Arturo y Moi: solo consulta de históricos sin metadatos, nunca alta ni reclasificación automática como local. Metadatos externos dañados no se degradan a históricos sin referencia. |
| Detalle / histórico | Contrato interno candidato: `referencia_plantilla`, `definicion_plantilla` como objeto `{origen,id,version,clave_tipo,campos}`, `edicion_habilitada`, `error_plantilla_historica` (texto o null). Exigir coincidencia explícita de ID, versión y proyección; no sustituir por la vigente/local. La inactividad actual no invalida por sí sola una versión histórica válida. Si no se recupera definición exacta, conservar lectura autorizada (salvo rechazo de autorización 401/403), bloquear edición de datos de esa evidencia; otras operaciones mantienen sus permisos y reglas. |
| PUT | `atributos` opcional: si no se modifica, conservar íntegramente. Al modificar, preservar datos históricos intactos, rechazar nuevos desconocidos y cambios en atributos de solo lectura o históricos no definidos. No reescribir referencia, truncar ni migrar valores silenciosamente; proteger `_plantilla` y validar estrictamente tipos JSON. No usar omisión de atributos para eludir bloqueo histórico. |
| Errores | Contrato interno en homologación para OpenAPI v1.3.1, base del objetivo v1.4.0: `detail.codigo`, `detail.mensaje`, `detail.version_vigente` cuando corresponda. Referencia inválida/incompleta o tipo incompatible: 422. Versión vigente cambió: 409 `PLANTILLA_VERSION_CONFLICTO`; histórico no disponible: 409 `PLANTILLA_HISTORICA_NO_DISPONIBLE`; alta externa no disponible: 503 `PLANTILLA_NO_DISPONIBLE`. Propagar 401/403 de E5 en listado, detalle e histórico; no confundir estos errores con otros 409 de negocio. |

### 2.2 Requisitos derivados de integración inter-equipos

- **Equipo 1 (A01, arquitectura):** reutilizar PostgreSQL, `get_db`, modelos, bitácora y almacenamiento comunes. Mantener las siete tablas aprobadas de E4 (`cap_tipos_entidad`, `evidencias`, `cap_archivos_evidencia`, `cap_cadena_custodia`, `cap_relaciones_evidencia`, `cap_etiquetas`, `cap_evidencias_etiquetas`), sin duplicar ORM, routers ni migraciones. API E4 `/api/v1/capturista`; montaje frontend E4 `/evidencias` con navegación de casos; correcciones publicadas en a84a75c, compilación local reportada, montaje central no fusionado; E5 conserva `/capturista` y su router `capturista.py`. Eliminar colisiones y conservar el OpenAPI central en `/docs` y `/openapi.json`. Integración institucional futura coordinada con E1; esta entrega central es exclusivamente documental.
- **Equipo 2 (A02, autenticación):** reutilizar `app.auth_jwt`, usuarios, roles y revocación institucionales existentes, sin exigir nuevos desarrollos ni crear autenticación paralela. Perfil `/api/v1/auth/perfil`. Credencial ausente/inválida/expirada/revocada: 401; permiso insuficiente: 403. No compartir secreto JWT. Sesión frontend y autenticación real por verificar; modo desarrollo no acredita seguridad final. Delegación deshabilitada por defecto según RNF-04.01.
- **Equipo 3 (A03, administración de casos):** `GET /api/v1/capturista/casos/{id_caso}/resumen` entrega `id_caso`, `total_evidencias`, `total_archivos`, `total_relaciones`, `ultima_captura`, `capturistas`, `por_tipo_entidad` dentro de `data`. Autorizar por expediente, contar activos sin multiplicar resultados y conservar lectura sensible del INVESTIGADOR autorizado. PR #25/#26 fusionados según la minuta; conexión efectiva del resumen y pruebas pendientes.
- **Equipo 5 (A05/A05.1/A05.2, plantillas):** consumir definiciones vigentes e históricas conforme a RF-04.08 y sección 2.1; E5 referencia `id_evidencia` sin duplicar originales ni custodia. Mantener lista/detalle/descarga autorizados, sin ampliar permisos por ser consumidor de otro módulo. Las tres rutas E5 acordadas no están acreditadas en el snapshot anterior; YAML y API real pendientes.
- **Equipo 7 (A07, Consultor):** fuera de integración directa E4. Denegar CONSULTOR directo incluso contextual o delegado; no añadir rutas, vistas ni claves E4. E7 conserva responsabilidad por sus vistas, permisos, máscaras y auditoría; no se acredita consumo positivo de E4.
- **Equipo 8 (A08, Reportes):** consulta directa de `evidencias`, `cap_tipos_entidad`, `cap_archivos_evidencia` activos; sin nuevas vistas ni API Key E4. PR #22 revisado estáticamente: `COUNT(DISTINCT)` y fechas de registro/carga; archivos con hash registrado no equivalen a verificación física. Conservar compatibilidad SQL; validar semántica propia con bajas, múltiples adjuntos y autor distinto de cargador (PI-07/PI-12). Los indicadores y correcciones de reportes E8 son responsabilidad de E8, no una dependencia de entrega E4. Conservar `/estadisticas` como interfaz propia E4, solo ADMINISTRADOR; actividad por fecha de registro/carga y atribución de archivos por usuario de carga conforme al criterio propio, sin equipararla automáticamente con E8. Homologar zona horaria y filtros.
- **Equipo 9 (A09, agente IA/RAG):** consumo API delegado fuera de entrega; E9 utiliza SQL directo bajo su responsabilidad. Se conserva el antecedente de listado/detalle con `evidencias:leer` en HU-09 como trabajo futuro. E4 no garantiza permisos, indexación ni tratamiento de contenido del consumidor externo. Mantener esquema aprobado y denegación de delegación.
- **Equipo 10 (A10, Chatbots):** delegación fuera de entrega; no se exige integración E2/E10 ni emisión/vinculación nueva. Se conserva el resumen ordinario A03 sin ruta adicional. La simulación previa y el alcance `evidencias:resumen` son antecedentes de trabajo futuro, no consumo real acreditado. Ver HU-08.
- **Equipos 6 y 11:** sin interfaz directa acordada. E6 conserva catálogo de herramientas; E4 registra herramienta como dato sin FK o API adicional obligatoria. E11 no requiere API de voz propia E4.

---

## 3. Requerimientos No Funcionales (`RNF`)

- **RNF-04.01 — Autenticación y autorización:** reutilizar autenticación central `app.auth_jwt` (interfaz común `obtener_usuario_actual`, dependencia de roles y de API Key; nombres/firmas/retornos definitivos por homologar con E1/E2). Validar JWT, sesión, expiración, revocación, usuario activo y rol vigente consultado en BD; aplicar asignación activa, rol contextual y estatus en backend. No confiar en claims de rol sin corroboración, encabezados declarados ni administrador por defecto. Desarrollo solo en entorno controlado. Consultas ordinarias con JWT. `EVIDENCIAS_DELEGACION_HABILITADA=false` por defecto; primero autenticar (401 sin JWT o inválido incluso con X-API-Key); JWT válido con clave presente incluso vacía: 403; JWT delegado sin clave: 403. Reutilizar controles institucionales confiables; no aceptar marcas de identidad sin verificación. Correcciones publicadas en a84a75c; ejecución sobre ese corte por acreditar. El código delegado se conserva como futuro, activar la bandera no acredita seguridad. No afirmar que OpenAPI resuelve por sí solo esta distinción. No compartir secreto JWT; no reenviar credenciales a destinos arbitrarios.
- **RNF-04.02 — Seguridad de entradas y archivos:** consultas parametrizadas SQLAlchemy, sanitización contra XSS, prevención de Path Traversal, permisos restrictivos en almacenamiento (600 en archivos cuando aplique), validación extensión/MIME/contenido/tamaño y SHA-256. No exponer rutas internas ni URL pública. Rechazar entradas no autorizadas o excesivas sin truncar silenciosamente datos; homologar límites de textos dinámicos (v0.3 refería 500/5000; candidato no define nuevo límite aprobado). Proteger campos reservados, contexto institucional e identidad; validar reglas externas compatibles y tipos estrictos.
- **RNF-04.03 — Auditoría institucional:** registrar operaciones relevantes en `bitacora_auditoria`, `modulo = 'CAPTURISTA'`, actor autenticado y caso/entidad según proceda. Incluye lecturas sensibles INVESTIGADOR, verificación, descarga y consulta de custodia. Mantener cadena de custodia de solo inserción, servicio común homologado y consistencia transaccional/compensación; no modificar movimientos históricos ni atribuir a un actor ficticio. Registrar resultados según operación sin generar evidencia de éxito inexistente.
- **RNF-04.04 — Formato estándar de respuestas:** éxitos JSON `{ok, data, mensaje}`; errores `detail` de FastAPI, incluida validación 422. Descarga binaria sin envoltorio JSON. Errores estructurados de plantilla según contrato interno 2.1; el cliente diferencia `detail.codigo` de otros errores. Adaptador interpreta errores de E5 (`{error,codigo}` declarados 401/404; 403 se propaga si ocurre), sin alterar autorización ni inventar contrato externo; confirmar YAML. Códigos de credenciales definitivos según E2 (401/403); diferencias provisionales deben identificarse en pruebas.
- **RNF-04.05 — Privacidad (LFPDPPP):** utilizar estrictamente datos ficticios en pruebas, dominios `.example` e IP de documentación (RFC 5737 para IPv4). No incorporar CURP, RFC ni identificaciones oficiales al catálogo; no exponer secretos, datos ajenos ni rutas privadas. Es criterio de diseño, no certificación legal.
- **RNF-04.06 — Usabilidad y responsividad:** interfaz React + Vite + Tailwind CSS en español, adaptable a escritorio y móvil (referencia 390 px), con retroalimentación clara por campo, permisos de UI acordes al backend, controles de referencia completa, edición histórica y errores diferenciados. Montar E4 en `/evidencias/*` sin colisión con E5. Homologar eventos de sesión y concurrencia con E1/E2; no depender de un parche global del almacenamiento del navegador.
- **RNF-04.07 — Contrato de API verificable:** especificación OpenAPI 3.1.0; versión publicada v1.3.1 en `docs/04_integracion/openapi_eq04.json` del repositorio exclusivo; objetivo de cierre v1.4.0 en `openapi_eq04_v1.4.0.json`, aún pendiente de elaboración al corte de este documento. Conservar rutas y operaciones propias pactadas; no duplicar endpoints externos ni `/health` central. Validar referencias y esquemas y contrastar con `/openapi.json` de FastAPI una vez integrado. Pruebas unitarias, PostgreSQL/Docker, API, UI y regresión; cobertura objetivo ≥80% según plan/matriz, no porcentaje obtenido. Usar base desechable para pruebas que ejecuten DELETE o limpiezas; no borrar volúmenes ni datos compartidos. El contrato estático no sustituye la implementación.

---

## 4. Historias de Usuario y Criterios de Aceptación

Los IDs de HU y CA se conservan de v0.3. Los criterios nuevos se agregan al final de cada historia; los existentes afectados se actualizan sin reciclar sus identificadores. Los 64 CA se conservan, sin renumeración. Los CA positivos de HU-09 y HU-08 CA-03–05 relativos a delegación se clasifican explícitamente como trabajo futuro; las variantes de rechazo son criterios vigentes de seguridad. No se consideran aprobados por exclusión.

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
- **CA-06:** Metadatos comunes cumplen límites de RF-04.03 y `fecha_obtencion` no se sustituye por fecha de captura. Datos institucionales enviados por cliente no cambian identidad o contexto; aplicar acuerdo de los tres campos institucionales de la sección 2.1 (CAT-15); los restantes continúan por homologar.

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
- **CA-04:** Baja lógica de relación mediante `PATCH /api/v1/capturista/relaciones/{id_relacion}/baja`, con motivo y trazabilidad; conservar origen/destino. Validar custodia de ambos extremos y versión vigente; H24-05 permite baja de relación activa con uno o ambos extremos inactivos, en el mismo caso editable y por actor humano autorizado.
- **CA-05:** Escrituras de relaciones/etiquetas respetan asignación y estatus; lectura/grafo no conceden escritura. H24-06.2 publicada: ADMINISTRADOR ve catálogo global; CAPTURISTA con asignación activa compatible ve nombres asociados a evidencias activas de casos autorizados, sin asociaciones ni conteos ajenos; sin casos, lista vacía. CONSULTOR/delegados denegados. La política completa de colisión, reutilización y color requiere aprobación; no declarar validada sobre el corte publicado.
- **CA-06:** Ejecutar los escenarios propios de T24 con fixtures comunes y PostgreSQL desechable, incluyendo permisos, bajas, duplicados, concurrencia y rollback; T24 v0.10 tiene 29 funciones/38 casos backend; el reporte de Juanfra registra 38/38 en PostgreSQL local, incluidas ocho variantes concurrentes. Falta acreditar SHA exacto E4 ejecutado; no equivale a validación de H24-06 completo.

### HU-06: Buscar y filtrar evidencias del caso (`RF-04.07`)

**Como** Capturista o Investigador, **quiero** buscar evidencia por texto, tipo, etiqueta o fechas, **para** localizar datos clave rápidamente.

- **CA-01:** `GET /api/v1/capturista/casos/{id_caso}/evidencias` filtra `q` (valor, atributos, fuente, herramienta y notas), `tipo`, `etiqueta` independiente, `id_capturista`, `desde`, `hasta`, `con_archivo` e `incluir_bajas`; devuelve `total`, `page`, `limit`, `items`.
- **CA-02:** Paginación 20 por defecto, máximo 100; filtros combinados, bajas excluidas por defecto, comodines escapados; sin ampliar permisos.
- **CA-03:** `incluir_contenido=true` añade atributos/notas autorizados y no binarios; `false`/omisión conserva resumen. Criterio de consulta humana autorizada; no habilita delegación. Su implementación permanece por verificar, sin eliminar unilateralmente el parámetro.
- **CA-04:** Rango de búsqueda usa `fecha_obtencion`, no fecha de registro/carga; comprobar extremos y zona horaria al homologar. Consultas JSONB no deben exponer ni inferir datos reservados `_plantilla` o de casos ajenos.

### HU-07: Administrar evidencias con permisos globales (RF-04.01 a RF-04.07)

**Como** Administrador, **quiero** gestionar evidencias de cualquier caso habilitado para escritura, **para** corregir o supervisar registros sin asignación individual.

- **CA-01:** ADMINISTRADOR registra, modifica y da de baja lógica en ABIERTO y EN INVESTIGACION sin asignación activa.
- **CA-02:** EN PAUSA/CERRADO impiden escrituras de evidencia, archivos, relaciones y etiquetas; lectura se conserva según permisos, incluidas operaciones sensibles auditadas.
- **CA-03:** Atribuir operaciones al administrador autenticado en custodia/auditoría; no permitir eliminación física.
- **CA-04:** `GET /api/v1/capturista/estadisticas` de E4 solo para ADMINISTRADOR; validar registros activos, fechas de registro/carga, atribución de carga y conteos sin duplicación. Zona horaria/filtros por homologar; E8 no depende de esta ruta.

### HU-08: Consultar el resumen del expediente (integración E3; extensión E10 futura)

**Como** usuario autorizado del módulo de casos, **quiero** consultar el resumen de evidencias, **para** presentar el estado de captura del expediente.

- **CA-01:** `GET /api/v1/capturista/casos/{id_caso}/resumen` retorna en `data` `id_caso`, `total_evidencias`, `total_archivos`, `total_relaciones`, `ultima_captura`, `capturistas`, `por_tipo_entidad`.
- **CA-02:** Conteos activos exactos sin duplicaciones; caso vacío devuelve ceros, listas vacías y `ultima_captura=null`. Verificar con varios adjuntos/relaciones y bajas (PI-07, PI-12); no confundir conteo de hash registrado con verificación física.
- **CA-03 (extensión E10 futura; resumen humano vigente):** E10 reutilizaría el mismo resumen, sin rutas nuevas ni detalle, atributos, etiquetas o binarios; consulta ordinaria JWT permanece autorizada por expediente. Compatibilidad funcional de E10 reportada mediante simulación, no consumo real.
- **CA-04 (trabajo futuro, fuera de entrega):** llamada E10 identificada como delegada exige JWT institucional del usuario y API Key `evidencias:resumen`, ambas válidas, más permiso del usuario en el caso. Clave sola, identidad arbitraria, clave `evidencias:leer` de E9 o alcance incorrecto no autorizan. Credencial inválida/expirada/revocada: 401; permiso/alcance insuficiente: 403, según contrato institucional final.
- **CA-05 (trabajo futuro, fuera de entrega):** validar emisión, vinculación vigente, revocación, restricción del token delegado al servicio/operación y rechazo de omisión de clave; no habilitar acceso delegado E10 hasta resolver E1/E2/E10 y verificar escenarios. Propuesta E4 de intercambio bajo demanda no constituye decisión definitiva de emisión.

### HU-09: Recuperar evidencias autorizadas para RAG (integración E9 — trabajo futuro)

**Estado de historia:** fuera de entrega por delimitación aprobada. Se preservan los cinco CA positivos para trazabilidad histórica; no autorizan consumo actual. La aceptación vigente es el rechazo de delegación conforme RNF-04.01, incluyendo el rechazo del JWT delegado sin clave.

**Como** usuario autenticado del agente de IA, **quiero** recuperar atributos y notas de las evidencias que puedo consultar, **para** obtener respuestas fundamentadas sin consultar individualmente cada registro.

- **CA-01 (trabajo futuro, fuera de entrega):** Consulta delegada exige JWT válido y API Key activa `evidencias:leer`; credencial ausente en solicitud identificada como delegada o inválida deniega; no fallback a JWT ante clave inválida ni aceptación de `id_usuario` arbitrario. Identificación inequívoca de delegación sin clave en rutas compartidas pendiente con E2/E9; prueba final condicionada.
- **CA-02 (trabajo futuro, fuera de entrega):** Clave insuficiente no autoriza; clave válida no amplía acceso a expedientes, roles o datos.
- **CA-03 (trabajo futuro, fuera de entrega):** `incluir_contenido=true` devuelve atributos/notas autorizados por página, sin binarios ni metadatos internos no autorizados; `false` conserva resumen. Bajas excluidas por defecto; política exacta de doble credencial para el parámetro por homologar.
- **CA-04 (trabajo futuro, fuera de entrega):** E9 no reutiliza contenido indexado para usuarios no autorizados; comprobar intermodularmente cuando E9 consuma efectivamente la API. No confundir revisión SQL directa con integración API.
- **CA-05 (trabajo futuro, fuera de entrega):** Delegación E9 limitada a listado y detalle: no resumen, estadísticas, grafo, custodia, archivos, catálogos ni escrituras. Clave `evidencias:resumen` E10 no autoriza operaciones E9.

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
- **CA-12 (acuerdo funcional SIN_REFERENCIA):** históricos sin metadatos se distinguen de CATALOGO_LOCAL; no añadir marcas retroactivas ni reclasificar. Edición con definición local aplicable y preservación si es segura, de otro modo bloquear. Metadatos externos dañados no se degradan a SIN_REFERENCIA/local; acuerdo funcional confirmado por Arturo y Moi; implementación y pruebas pendientes (CAT-13).
- **CA-13:** PUT sin `atributos` conserva íntegramente el objeto; con cambios, mantener históricos intactos y rechazar nuevos desconocidos, cambios en no editables o metadatos `_plantilla`. No migrar ni normalizar innecesariamente históricos; booleano no equivale a número. Respetar eliminación explícita de opcionales editables según contrato homologado sin borrar protegidos/omitidos. No eludir bloqueo histórico omitiendo atributos (CAT-14/CAT-18).
- **CA-14 (acuerdo parcial de proyección):** resolver/excluir campos institucionales desde ruta/E3/JWT; aplicar los tres campos acordados en sección 2.1, clasificar los restantes, sin duplicar identidad, procedencia o contexto ni exigir ocultos administrados por servidor. Campo principal por tipo; referencias/vínculos no son adjuntos o relaciones automáticas. Verificar equivalencias pendientes sin alterar semilla (CAT-15).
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
| A09 E9 | HU-06, HU-09 | Rechazo de delegación vigente; CA positivos futuros | M05, M06, M18 |
| A10 E10 | HU-08 CA-03 a CA-05 | Resumen humano vigente; pruebas positivas delegadas futuras | M05, M19 |
| RNF-04.01 a RNF-04.07 | Transversal | Seguridad, auditoría, formato, privacidad, UI, contrato y pruebas | M01–M07, M13, M21–M24, M29 |

### 5.2 Criterios nuevos y enlace al plan de pruebas

El plan publicado v0.4 conserva 112 escenarios diseñados (66 PU, 23 PI, 23 PA). Esta revisión no cambia IDs ni certifica su ejecución. Las referencias siguientes remiten al plan existente; las pruebas positivas de E9/E10 quedan fuera de entrega y se mantienen para futuro, mientras el rechazo de delegación sigue siendo exigible. La futura actualización del plan debe conservar trazabilidad.

| Área | Criterios de esta versión | Referencia existente / trabajo pendiente |
| --- | --- | --- |
| Listado, detalle e histórico E5; vigencia y proyección | HU-10 CA-06, CA-14, CA-15; CAT-09, CAT-15, CAT-16 | PU-28, PU-50, PI-14: ampliar históricos, 401/403, campos institucionales y compatibilidad. |
| Campos, principal y preservación | HU-02 CA-05/06; HU-10 CA-07/13/14; CAT-10, CAT-14/15/18 | PU-35, PU-36, PU-51, PA-13: ampliar equivalencias, protección y valores históricos. |
| Referencia y conflicto de alta | HU-10 CA-08/09/10/16; CAT-11, CAT-13, CAT-17 | PU-52, PU-53, PI-16, PA-17: actualizar protocolo de 409/503/422, referencias locales/externas. |
| Edición histórica / SIN_REFERENCIA | HU-10 CA-11/12/13/17; CAT-12–CAT-14, CAT-18 | PU-54, PI-16, PA-17/18: ampliar identidad histórica, bloqueo, preservación; variante SIN_REFERENCIA acordada funcionalmente, pendiente de implementación/prueba. |
| Custodia, adjuntos y relaciones | HU-03 CA-06, HU-04 CA-03/05/06, HU-05 CA-04/05/06 | Revisar escenarios de RF-04.04/05/06; homologar orden/versiones, fixtures T24, concurrencia y rollback. |
| Resumen y estadísticas | HU-07 CA-04, HU-08 CA-01/02 | PI-07/PI-12: conteos, bajas, atribución y fechas. |
| Delegación E9/E10 y roles vigentes | HU-09 CA-01/05, HU-08 CA-03/04/05; RNF-04.01 | PU-63/64, PI-21: rechazo vigente; variantes positivas fuera de entrega, conservar para futuro. |

## 6. Decisiones pendientes y control de versión

### 6.1 Estado de decisiones

| Tema | Estado al corte documental y condición de cierre |
| --- | --- |
| Autenticación E1/E2 y montaje E4 | Reutilización institucional acordada, correcciones de seguridad y frontend publicadas a84a75c; ejecución local reportada, no fusión central. Validar sesión real, permisos y montaje sobre corte exacto. |
| E9 y E10 | Delegación fuera de entrega; bandera apagada por defecto, rechazo con clave y token delegado sin clave. Resumen humano E3 conservado; código futuro no certificado. |
| Interfaz E5 | Tres rutas e historial inmutable acordados; YAML definitivo no revisado y API real no acreditada. Confirmar ID, esquemas y errores exactos, proyecciones y disponibilidad. |
| Arturo–Moisés | SIN_REFERENCIA y tres institucionales acordados funcionalmente; adaptador, referencia, definición histórica, errores y preservación por completar. Falla contractual de referencia_plantilla reportada; A28–A30 permanecen pendientes. |
| Evidencia, custodia y adjuntos | Criterios internos de incremento de versión por cambio/baja y orden ascendente por ID definidos; homologar servicio y transacciones, límite configurable y ejecución PostgreSQL/API/UI. |
| Relaciones/etiquetas | H24-05 aprobado y OpenAPI v1.3.1 actualizado; H24-06.2 publicado; política global completa pendiente. Fixtures comunes adoptados, 38/38 T24 reportadas en PG local, sin SHA exacto E4. |
| Fechas y estadísticas | ADMINISTRADOR, búsqueda por obtención y actividad por registro/carga como criterios internos; homologar zona horaria, límites, filtros y conteos con responsables. |
| Pruebas y consolidación | Evidencias locales del ZIP: 150 aprobadas/1 fallida/12 omitidas SQLite, 162/1/0 PG, 207/1/24 backend completo; geometría 7/7 y compilación esbuild satisfactoria. Suites superpuestas, no sumar. Falla contractual por referencia_plantilla ausente. Base central abreviada 0e37578 y ZIP E4 más correcciones; falta SHA E4 exacto y nueva ejecución. |

### 6.2 Registro de cambios

- **v0.1:** requerimientos iniciales.
- **v0.2:** adecuación general y HU-07 a HU-10.
- **v0.3 (06/12/2026):** acuerdos E3/E5/E7, ALIAS, lectura sensible, revisión estática E8, trazabilidad y criterios adicionales.
- **v0.4 (07/12/2026):** conserva ocho RF, siete RNF y diez HU, con sus CA previos actualizados cuando corresponde. Incorpora acuerdos E1/E2/E10, criterios internos de versionamiento/custodia, contrato de plantillas y recuperación histórica, propuesta SIN_REFERENCIA, protección de atributos, alcance delegado y trazabilidad con M01–M29 y CAT-01–CAT-18. Se mantiene HU-08 como historia de resumen, extendida para E10 condicionado; no se añade noveno RF ni ruta de resumen adicional. Documento de requerimientos en revisión; OpenAPI v1.3.0, modelo de datos v0.4 y plan v0.4 pendientes de actualización independiente.

- **v0.5 (08/12/2026):** delimita entrega documental, conserva 8 RF, 7 RNF, 10 HU y 64 CA, actualiza H24-05, H24-06.2, SIN_REFERENCIA, contexto institucional y rechazo de delegación; mantiene E5 en alcance y registra limitaciones y resultados locales sin certificar integración central.

### 6.3 Referencias

- [Alcance y delimitación final v0.5](01_Alcance_y_Delimitacion.md).
- [Requerimientos v0.4, fuente exacta](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/a84a75cfc1b829139c96e7f216a59b9c189de0f5/docs/02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md), blob `6ca52cad2765c21621c6a17f2bb93c286e3149ac`.
- [Documentos originales y técnicos del equipo](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/a84a75cfc1b829139c96e7f216a59b9c189de0f5/docs): minuta/matriz/catálogo/modelo/plan v0.4, OpenAPI v1.3.1 y notas T24.
- [Migración aprobada](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/a84a75cfc1b829139c96e7f216a59b9c189de0f5/database/migrations/V202611250401__eq04_capturista_evidencias.sql), blob de referencia `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Reporte de pruebas](04_Reporte_de_Pruebas.md), [evidencias de ejecución](evidencias/) y [limitaciones](05_Limitaciones_y_Trabajo_Futuro.md) del paquete de cierre, sujetos a revisión del equipo.
- [Contrato publicado v1.3.1](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/a84a75cfc1b829139c96e7f216a59b9c189de0f5/docs/04_integracion/openapi_eq04.json); versión objetivo v1.4.0 pendiente en esta revisión.
- [Central UDINT](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software); PR #13 migración E4, #25/#26 E3, #34 E2; no acreditar integración de código E4 por estas referencias.

**Nota de consistencia documental:** M09 de la matriz v0.4 menciona `cap_tipos_entidad.atributos` en la columna de componente. La minuta, alcance y catálogo v0.4 ubican `_plantilla` en `evidencias.atributos` (JSONB); se conserva esta ubicación. La errata de la matriz permanece pendiente.

### 6.4 Brechas de implementación y modalidad de cierre

| Hallazgos de auditoría | Estado y criterio de cierre |
| --- | --- |
| A23 | Parcial: excluir `_plantilla` de coincidencias de búsqueda. |
| A24–A26 | Pendientes: versión intacta al adjuntar, compensación disco/BD y bloqueo de evidencia al cargar. |
| A27 | Compatibilidad de firma IP publicada en `f2cfd7f`; validar procedencia de IP y ejecución. |
| A28–A30 | Pendientes críticos: adaptador E5, esquemas de referencia y serialización humana/histórica; falla contractual conocida. |
| A31 | Pendiente: bloqueos y revalidación de modificación/baja antes de commit. |
| A32–A33 | Parciales: validación estricta, preservación histórica, integridad de formatos y almacenamiento. |
| H24-06 | Visibilidad publicada; política global completa y concurrencia pendientes de acuerdo. |

La entrega documental no convierte brechas en requisitos excluidos ni elimina pruebas fallidas. Los riesgos de E5 permanecen dentro del alcance comprometido. El acceso delegado positivo E9/E10 queda fuera de entrega por delimitación, no por la falla contractual. La compilación local no acredita aceptación en navegador o despliegue central. No se declara cobertura obtenida ni se suman suites. El profesor deberá disponer de acceso autorizado al repositorio privado; no se publican credenciales.

Esta revisión no modifica código, SQL, ramas ni otros documentos. No se ejecutaron nuevas pruebas.
