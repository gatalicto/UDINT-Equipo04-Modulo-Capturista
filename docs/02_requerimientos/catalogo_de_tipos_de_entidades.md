# Catálogo de los 12 Tipos de Entidad OSINT y sus Atributos

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP 
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 3  
**Versión:** 0.3 — 6 de diciembre de 2026  
**Estado:** catálogo base aprobado sin cambios; acuerdos funcionales E5 confirmados el 6 de diciembre de 2026; adaptación técnica, persistencia de metadatos de plantilla y pruebas pendientes.  

---

## 1. Propósito y alineación técnica

Este catálogo define los **12 tipos de entidad OSINT** (`RF-04.02`) sembrados en la tabla `cap_tipos_entidad` y expuestos en el endpoint `GET /api/v1/capturista/tipos-entidad`. Cada tipo describe los **campos dinámicos** (`campos`) que renderiza el frontend y valida el backend. Las secciones 2 y 3 reproducen el catálogo local aprobado en SQL; las secciones 4 a 7 especifican la adecuación prevista para integrar plantillas del Equipo 5 sin sustituir indiscriminadamente el catálogo ni sus validaciones.

- **Metadatos comunes obligatorios en todas las evidencias (`RF-04.03`):** `fuente` (máx. 300), `herramienta` (máx. 150), `fecha_obtencion` (ISO 8601, no futura), `id_capturista` (identificador obtenido de la autenticación compartida; también registra al ADMINISTRADOR cuando realiza el alta) y `notas` (opcional).
- **Protección de datos:** no se solicitan CURP, RFC ni identificaciones oficiales en este catálogo; no se incorporan automáticamente campos externos de esa naturaleza. Todos los registros de prueba emplean datos ficticios, dominios `.example` e IP de documentación (RFC 5737 para IPv4). Esta restricción es un criterio de diseño y no una certificación de cumplimiento legal.
- **Tipos de campo soportados:** `texto`, `texto_largo`, `correo`, `telefono`, `dominio`, `ip`, `url`, `fecha`, `numero`, `booleano` y `seleccion` (con arreglo `opciones`).

---

## 2. Resumen del catálogo local aprobado (`cap_tipos_entidad`)

| # | Clave | Nombre visible | Campo principal | Requiere archivo |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `PERSONA` | Persona | `nombre_completo` | No |
| 2 | `ALIAS` | Nombre de usuario / alias | `usuario` | No |
| 3 | `CORREO` | Correo electrónico | `correo` | No |
| 4 | `TELEFONO` | Teléfono | `numero` | No |
| 5 | `DOMINIO` | Dominio | `dominio` | No |
| 6 | `IP` | Dirección IP | `direccion_ip` | No |
| 7 | `PERFIL_RED_SOCIAL` | Perfil de red social | `url_perfil` | No |
| 8 | `UBICACION` | Ubicación | `descripcion` | No |
| 9 | `ORGANIZACION` | Organización | `nombre` | No |
| 10 | `VEHICULO` | Vehículo | `placa` | No |
| 11 | `IMAGEN` | Imagen | `titulo` | **Sí** |
| 12 | `DOCUMENTO` | Documento | `titulo` | **Sí** |

---

## 3. Definición detallada de campos del catálogo local aprobado

### 1. `PERSONA` — Persona
Persona física relacionada con el caso.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `nombre_completo` | Nombre completo | `texto` | Sí | Sí |
| `alias` | Alias conocido | `texto` | No | No |
| `fecha_nacimiento` | Fecha de nacimiento | `fecha` | No | No |
| `nacionalidad` | Nacionalidad | `texto` | No | No |
| `ocupacion` | Ocupación | `texto` | No | No |

### 2. `ALIAS` — Nombre de usuario / alias
Nombre de usuario o alias en una plataforma. La composición acordada del valor principal se detalla en la sección 4; la semilla vigente utiliza `usuario` como campo principal.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `usuario` | Nombre de usuario | `texto` | Sí | Sí |
| `plataforma` | Plataforma | `texto` | No | No |

### 3. `CORREO` — Correo electrónico
Dirección de correo electrónico.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `correo` | Correo | `correo` | Sí | Sí |
| `proveedor` | Proveedor | `texto` | No | No |
| `verificado` | Existencia verificada | `booleano` | No | No |

### 4. `TELEFONO` — Teléfono
Número telefónico.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `numero` | Número (formato internacional) | `telefono` | Sí | Sí | — |
| `pais` | País | `texto` | No | No | — |
| `compania` | Compañía | `texto` | No | No | — |
| `tipo_linea` | Tipo de línea | `seleccion` | No | No | `MOVIL`, `FIJO`, `VOIP` |

### 5. `DOMINIO` — Dominio
Nombre de dominio de Internet.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `dominio` | Dominio | `dominio` | Sí | Sí |
| `registrante` | Registrante | `texto` | No | No |
| `fecha_registro` | Fecha de registro | `fecha` | No | No |
| `servidores_dns` | Servidores DNS | `texto` | No | No |

### 6. `IP` — Dirección IP
Dirección IPv4 o IPv6.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `direccion_ip` | Dirección IP | `ip` | Sí | Sí |
| `asn` | ASN | `texto` | No | No |
| `pais` | País | `texto` | No | No |
| `proveedor` | Proveedor | `texto` | No | No |

### 7. `PERFIL_RED_SOCIAL` — Perfil de red social
Perfil público en una red social.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `url_perfil` | URL del perfil | `url` | Sí | Sí | — |
| `red_social` | Red social | `seleccion` | Sí | No | `Facebook`, `Instagram`, `X`, `TikTok`, `LinkedIn`, `YouTube`, `Telegram`, `Otra` |
| `usuario` | Usuario | `texto` | No | No | — |
| `seguidores` | Seguidores | `numero` | No | No | — |

### 8. `UBICACION` — Ubicación
Lugar físico o coordenadas.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `descripcion` | Descripción del lugar | `texto` | Sí | Sí |
| `direccion` | Dirección | `texto` | No | No |
| `latitud` | Latitud | `numero` | No | No |
| `longitud` | Longitud | `numero` | No | No |

### 9. `ORGANIZACION` — Organización
Empresa, grupo u organización.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `nombre` | Nombre | `texto` | Sí | Sí |
| `giro` | Giro | `texto` | No | No |
| `sitio_web` | Sitio web | `url` | No | No |

### 10. `VEHICULO` — Vehículo
Vehículo automotor.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `placa` | Placa | `texto` | Sí | Sí |
| `marca` | Marca | `texto` | No | No |
| `modelo` | Modelo | `texto` | No | No |
| `color` | Color | `texto` | No | No |
| `anio` | Año | `numero` | No | No |

### 11. `IMAGEN` — Imagen
Fotografía o captura de pantalla (`requiere_archivo = TRUE`). Solo admite archivos adjuntos de tipo imagen.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `titulo` | Título | `texto` | Sí | Sí |
| `origen_url` | URL de origen | `url` | No | No |
| `descripcion` | Descripción | `texto_largo` | No | No |

### 12. `DOCUMENTO` — Documento
Documento digital en formato PDF, Office o texto (`requiere_archivo = TRUE`).

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal |
| :--- | :--- | :--- | :---: | :---: |
| `titulo` | Título | `texto` | Sí | Sí |
| `tipo_documento` | Tipo de documento | `texto` | No | No |
| `descripcion` | Descripción | `texto_largo` | No | No |

---

## 4. Integración con las plantillas del Equipo 5 (RF-04.08)

Se mantiene el catálogo de 12 claves del Equipo 4. Las siete plantillas de E5 cubren nueve tipos cuando se desdoblan `cuenta` y `dominio_ip`. Los otros tres tipos conservan su formulario local. No se crean tipos adicionales ni se duplican las capturas analíticas de E5 como evidencias.

### 4.1 Correspondencia de tipos y valor principal

| Clave E4 | Plantilla E5 (id) | Campo(s) de origen | Campo base E4 / valor principal previsto |
| --- | --- | --- | --- |
| PERSONA | persona | nombre_completo | nombre_completo |
| ALIAS | cuenta | nombre_usuario + plataforma | usuario (compatibilidad local); valor principal `plataforma:nombre_usuario` si plataforma conocida; `nombre_usuario` si desconocida |
| CORREO | correo | direccion | correo |
| TELEFONO | telefono | numero | numero |
| DOMINIO | dominio_ip | valor; tipo = Dominio o Subdominio | dominio |
| IP | dominio_ip | valor; tipo = IPv4 o IPv6 | direccion_ip |
| PERFIL_RED_SOCIAL | cuenta | url_perfil | url_perfil; plataforma como atributo |
| UBICACION | ubicacion | nombre_lugar | descripcion |
| ORGANIZACION | organizacion | nombre | nombre |
| VEHICULO | Sin equivalente | — | placa (local) |
| IMAGEN | Sin equivalente | — | titulo (local; archivo obligatorio) |
| DOCUMENTO | Sin equivalente | — | titulo (local; archivo obligatorio) |

La clave E4 determina el tipo de evidencia. Una plantilla compartida no autoriza cambiar de tipo implícitamente: se valida la correspondencia, y para `dominio_ip` se comprueba que el valor coincida con el subtipo seleccionado. El campo principal es independiente de la condición de obligatorio.

**ALIAS (acuerdo confirmado por E5).** El valor principal se deriva en el servidor como `plataforma:nombre_usuario` cuando la plataforma es conocida (p. ej. `Instagram:@usuario_demo`); si se desconoce, se conserva únicamente el nombre de usuario (p. ej. `@usuario_demo`). No inventar plataforma, no imponer su obligatoriedad ni exigir URL por reutilizar la plantilla `cuenta`. Mantener el campo canónico E4 `usuario` y traducir `nombre_usuario` sin pérdida. Conservar la plataforma cuando se conoce; no recodificar identificadores de evidencias históricas automáticamente. La normalización detallada de espacios, mayúsculas y variantes de plataforma debe validarse con ejemplos y sin alterar identificadores de usuario significativos.

**PERFIL_RED_SOCIAL.** El valor principal permanece en `url_perfil`. Homologar `plataforma` de E5 con `red_social` de E4. E5 confirmó el uso de equivalencias, incluyendo `X (Twitter)` → `X`; no transformar una etiqueta de presentación en valor persistido sin verificar la opción de origen. Las opciones canónicas de la semilla local permanecen intactas.

### 4.2 Transformación de definiciones de campo

| E5 | E4 | Regla |
| --- | --- | --- |
| id / tipo_entidad de plantilla | clave_tipo | Mapear mediante la tabla anterior; no utilizar identificadores de plantilla como claves de entidad. |
| nombre | nombre | Mantener o traducir según equivalencia explícita. |
| etiqueta | etiqueta | Conservar etiqueta visible. |
| tipo_dato | tipo | E5 declara texto, texto_largo, numero, fecha, correo, telefono, url, ip, lista, vinculo y evidencia. Traducir lista a seleccion; dominio y booleano son tipos locales E4 y se derivan solo mediante equivalencias explícitas. |
| obligatorio | requerido | Conservar obligatoriedad de los campos aplicables sin debilitar requisitos locales ni trasladar requisitos de contexto. |
| opciones | opciones | En E5: arreglo de objetos {valor, etiqueta} para lista; null para cualquier otro tipo. Preservar ambos datos al normalizar y validar por valor canónico, no por etiqueta. |
| multiple | multiple | Booleano siempre presente en E5; true requiere arreglo; validar cada elemento y no convertirlo a texto. Mantener compatibilidad de lectura con escalares históricos. |
| — | principal | Determinarlo por clave E4 y reglas de la sección 4.1. |
| vinculo / evidencia / plantilla_destino | Relaciones o referencias | No almacenar como atributos escalares ni crear relaciones automáticamente sin autorización y validación. Respetar el destino declarado cuando corresponda. |
| solo_lectura / fuente / oculto | Metadatos de interfaz | No confiar en el cliente para campos administrados por el servidor. |
| validacion / ayuda / seccion / orden | Metadatos de presentación y validación | validacion es regex o null; aceptar solo expresiones compatibles revisadas y acotadas para evitar consumo excesivo de recursos; no ejecutar reglas externas arbitrarias. Conservar ayuda, sección y orden aplicables. |

Las definiciones externas se normalizan antes de entregarlas como `campos` al frontend. Se mantiene el catálogo local si no hay plantilla compatible, si no está disponible o si la definición no puede validarse. No se sustituye silenciosamente una definición por otra que impida leer o editar evidencias existentes. El mecanismo acordado se especifica en 4.5. `PLANTILLAS_URL` describe la implementación independiente previa, no una dependencia definitiva obligatoria.

### 4.3 Separación de datos

| Grupo | Tratamiento previsto |
| --- | --- |
| id_caso, numero_caso, titulo_caso, categoria_delito, prioridad_caso, estatus_caso | Contexto de E3; verificar contra el expediente, no duplicarlo como atributos. |
| id_capturista, fecha_captura | Identidad autenticada y fecha de captura del sistema; no confiar en valores enviados por el usuario. |
| fuente, herramienta, fecha_obtencion, notas | Metadatos propios de E4, fuera de `atributos`. La fecha de captura de E5 no equivale automáticamente a fecha de obtención. |
| fuentes, herramientas_usadas, nivel_confianza y otros campos analíticos | No copiar indiscriminadamente. E5 conserva su captura analítica; la eventual incorporación de atributos adicionales requiere una definición validada. |
| vinculos y evidencia_relacionada | Referenciar evidencias existentes mediante identificadores y operaciones autorizadas de relaciones cuando corresponda. |
| plantilla_slug / id / version de plantilla | Identidad de la definición E5, independiente de clave_tipo y version de evidencia; conservar identificador real y versión utilizada como metadatos administrados por el backend. |
| rfc de organizacion y datos excluidos por el alcance | No incorporar al formulario E4. |

### 4.4 Equivalencias acordadas y transformaciones técnicas por revisar

E5 confirmó el uso de equivalencias para homologar ambos catálogos. Las correspondencias explícitas de plataforma y tipo de línea están acordadas como criterio funcional; las transformaciones semánticas adicionales de la tabla requieren revisión técnica con Arturo. Ninguna altera la semilla SQL aprobada.

| E5 | E4 / tratamiento | Estado |
| --- | --- | --- |
| cuenta.plataforma = X (Twitter) | red_social = X cuando corresponda a PERFIL_RED_SOCIAL | Equivalencia acordada |
| correo.valido = Sí / No / No verificado | `verificado` = true / false / ausente; no representar desconocido como false. | Transformación técnica por verificar |
| telefono.operador | `compania` | Correspondencia por verificar en definición efectiva |
| telefono.tipo_linea = Móvil / Fijo / VoIP | MOVIL / FIJO / VOIP | Equivalencias acordadas |
| telefono.tipo_linea = Desconocido | Sin valor canónico local; conservar información de origen cuando proceda, sin inventar un tipo de línea. La representación precisa debe acordarse internamente. | Pendiente técnico |
| persona.alias (multiple) | Validar arreglo de textos cuando proceda; conservar compatibilidad con texto escalar previo. | Cardinalidad acordada; implementación pendiente |
| dominio_ip.registros_dns | Revisar semántica antes de equipararlo a `servidores_dns`; no asumir equivalencia. | Pendiente técnico |
| organizacion.sitio_web (vinculo) | No convertir una referencia en URL sin resolverla y validarla; el campo local sigue siendo URL. | Pendiente técnico |

Los campos adicionales solo se exponen si están permitidos por el alcance, cuentan con una definición validada y se preserva la lectura de registros previos. Los cambios persistentes de la semilla se coordinarán con E1 mediante una migración de actualización; no se reescribe la migración aprobada.

### 4.5 Interfaz de recuperación acordada con E5

Según la respuesta de E5 del 6 de diciembre de 2026, el contrato de consumo previsto es:

| Método y ruta | Entradas | Respuesta declarada |
| --- | --- | --- |
| GET /api/v1/plantillas | JWT del usuario; filtros opcionales tipo_entidad y activa | {total, data: [{id, nombre, tipo_entidad, version, activa}]} |
| GET /api/v1/plantillas/{id} | JWT del usuario; id real obtenido del listado | Definición de la plantilla con campos[] |

E5 declara errores 401/404 con ErrorResponse {error, codigo}. El adaptador debe interpretar el error de origen y conservar el formato detail de E4 en su propia API. No reenviar JWT a destinos arbitrarios: usar el servicio configurado y confiable de E5. Un 401 no debe convertirse en autorización concedida: el acceso a E4 se verifica independientemente; cualquier fallback local solo se ofrece a un usuario autorizado por E4. Para 404, indisponibilidad o definición incompatible, recurrir al catálogo local según la política de compatibilidad, sin alterar evidencia existente.

Las propiedades declaradas para cada campo son nombre, etiqueta, tipo_dato, obligatorio, multiple, opciones, validacion, plantilla_destino, solo_lectura, fuente, oculto, ayuda, seccion y orden. La respuesta de detalle, los tipos exactos de id/version, enumeraciones, nulabilidad y formato de errores se comprobarán contra `openapi_plantillas.yaml` v1.0.0, que E5 reporta validado y probado con Prism. En el mock de Prism las rutas se sirven sin /api/v1 según E5; esta diferencia no cambia la ruta de producción acordada.

**Estado de la implementación:** el PR #14 revisado en bd6778e aún mostraba GET /api/v1/capturista/plantillas y no el nuevo detalle. No se ha recibido/revisado el YAML exacto en esta conversación ni se han probado las rutas nuevas. No afirmar disponibilidad en main ni duplicar las rutas de E5 en el OpenAPI propio de E4. Los identificadores de la tabla 4.1 son referencias semánticas de las plantillas revisadas anteriormente, no valores garantizados del id de la API nueva.

### 4.6 Versionamiento de la definición utilizada

E5 solicitó y E4 acepta conservar la versión de la plantilla utilizada al capturar una evidencia. El backend debe obtener el identificador y la versión de la definición efectivamente aplicada y distinguirlos de `evidencias.version`. Si una definición cambia entre la presentación del formulario y el guardado, no validar silenciosamente con una versión distinta: detectar la discrepancia y solicitar una recarga o aplicar la definición histórica autorizada si existe; el protocolo concreto se definirá en el OpenAPI actualizado. No confiar en una versión suministrada por el cliente sin verificarla.

- **Requisito acordado:** conservar origen, identificador y versión de la plantilla E5 utilizada; distinguir capturas con catálogo local. No inventar una versión E5 para registros históricos sin metadatos.
- **Propuesta interna, pendiente de Arturo:** utilizar metadatos reservados dentro del JSONB atributos (p. ej. _plantilla con origen, id y version), segregados de los atributos del formulario y administrados exclusivamente por el servidor. Alternativa: almacenamiento explícito coordinado con E1 si fuera necesario. No añadir una columna, tabla ni cambiar la semilla por esta propuesta.
- **Compatibilidad:** no perder ni sustituir automáticamente la referencia a la definición usada en evidencias anteriores. Si se decide migrar una evidencia a otra definición, la operación debe validarse y dejar trazabilidad conforme al modelo de custodia.
- **Pendiente E5:** confirmar disponibilidad y mecanismo de recuperación de definiciones históricas. Guardar id/version permite detectar cambios, pero no garantiza poder reconstruir el formulario histórico. Hasta resolverlo, conservar lectura de datos previos y evitar edición destructiva basada en una definición incompatible.

---

## 5. Reglas de validación y seguridad

- Mantener las 12 claves y comprobar que el tipo esté activo. Validar atributos en el backend; rechazar campos no definidos para la definición aplicable.
- Los campos requeridos no pueden estar vacíos. El valor principal se deriva en el servidor y no se acepta como dato confiable del cliente.
- Validar formato de correo, teléfono, dominio, IPv4/IPv6, URL HTTP(S), fecha, número, booleano y selección. Los arreglos se validarán elemento por elemento cuando el campo sea múltiple. No se deben truncar silenciosamente identificadores ni valores principales.
- Conservar los límites de metadatos del contrato: fuente hasta 300 caracteres, herramienta hasta 150, notas opcionales hasta 5000; fecha_obtencion válida y no futura. Para campos de texto se parte de los límites del validador actual (500 y 5000 para texto largo).
- IMAGEN y DOCUMENTO requieren archivo según el catálogo aprobado; verificar tipo permitido e integridad SHA-256. El estado de captura pendiente de archivo debe distinguirse de una evidencia completa.
- La escritura requiere ADMINISTRADOR o CAPTURISTA con asignación activa como CAPTURISTA y caso ABIERTO o EN INVESTIGACION. INVESTIGADOR es rol por caso de consulta/análisis; CONSULTOR no consume directamente los endpoints E4 durante esta fase por acuerdo con E7. E3 confirmó que CAPTURISTA con asignación contextual INVESTIGADOR activa puede además consultar custodia, verificar SHA-256 y descargar archivos autorizados; sin escrituras y con auditoría correspondiente. EN PAUSA y CERRADO son de solo lectura.
- El rol general proviene de autenticación compartida. Para desarrollo se utilizará la interfaz provisional de E1; la implementación definitiva de E2 consultará el rol vigente en BD.
- Las consultas delegadas de E9 requieren X-API-Key con alcance `evidencias:leer` y JWT. El parámetro previsto `incluir_contenido=true` devuelve solamente atributos y notas autorizados, conservando paginación; no amplía permisos.
- Aplicar auditoría y custodia conforme a las operaciones. Utilizar únicamente ejemplos ficticios y no exponer secretos.

## 6. Criterios de aceptación de la adecuación

| ID | Verificación prevista |
| --- | --- |
| CAT-01 | Los 12 tipos activos y sus campos base coinciden con la migración aprobada. |
| CAT-02 | Las siete plantillas se traducen a las nueve claves compatibles; los tres tipos restantes conservan su catálogo local. |
| CAT-03 | Se conservan los campos principales y se valida la composición de ALIAS; sin plataforma conocida se deriva únicamente el nombre de usuario conforme al acuerdo E5. |
| CAT-04 | El campo múltiple se valida por elemento y no se confunde con un vínculo ni un archivo. |
| CAT-05 | Una plantilla ausente, incompatible o no disponible permite recurrir al catálogo local sin perder registros existentes. |
| CAT-06 | Se rechazan datos inválidos, campos no autorizados y escrituras sin permisos o en expedientes de solo lectura. |
| CAT-07 | IMAGEN y DOCUMENTO no se consideran completos sin un archivo permitido y su hash. |
| CAT-08 | Una consulta E9 no devuelve contenido de evidencias no autorizadas, incluso si solicita contenido adicional. |
| CAT-09 | Listado y detalle de E5 se recuperan mediante JWT; se respetan los filtros, se transforma la respuesta declarada y se gestiona error/indisponibilidad sin conceder acceso no autorizado. Prueba real condicionada a implementación y YAML. |
| CAT-10 | Las opciones valor/etiqueta se conservan y se validan con equivalencias; opciones nulas fuera de lista y campos de solo lectura/ocultos se gestionan sin permitir sobrescritura de metadatos. |
| CAT-11 | Alta con plantilla conserva id/version efectivos, independientes de version de evidencia; detectar un cambio de definición y no aceptar metadatos manipulados. Almacenamiento y protocolo pendientes de homologación. |
| CAT-12 | Una evidencia histórica o capturada con catálogo local conserva sus datos al cambiar o faltar una plantilla. Recuperación histórica y estrategia de edición condicionadas a confirmación E5 e implementación interna. |

Estos criterios son casos previstos, no resultados de ejecución. Los acuerdos de ALIAS, equivalencias, interfaz y versionamiento deberán reflejarse en OpenAPI v1.2.0 y plan de pruebas v0.3; no se declaran implementados. La definición exacta de campos extendidos y compatibilidad histórica requiere revisión técnica.

## 7. Control de versión y referencias

- v0.1: catálogo base de 12 tipos.
- v0.2: catálogo base contrastado con SQL aprobado; incorpora correspondencias de plantillas, acuerdos de autorización y criterios de validación pendientes de implementar.
- v0.3: incorpora confirmaciones E3/E5/E7, interfaz de consulta E5 declarada, equivalencias y ALIAS acordados, requisito de conservar versión de plantilla y CAT-09 a CAT-12. Conserva las doce claves, los campos base y CAT-01 a CAT-08.
- [Migración SQL aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql) — blob Git `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Alcance del Módulo 4 v0.2](../01_alcance/Alcance_Modulo4_UDINT_v0.2.docx).
- [Minuta de acuerdos v0.3](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.3.docx).
- [Matriz de adecuaciones v0.3](../07_gestion/Matriz_adecuaciones_Equipo4_v0.3.xlsx).
- [Plantillas E5 revisadas (PR #14, revisión bd6778e)](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/bd6778e7779cf2390605d3b71769af15d1599cfc/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json). Referencia de transformación, no contrato definitivo de main.
- [Interfaz provisional de autenticación E1](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py).

**Pendientes:** revisar YAML exacto de E5 y rutas implementadas; confirmar recuperación histórica de definiciones; resolver persistencia de metadatos y protocolo de cambio de versión con Arturo; implementar equivalencias detalladas, transformación y validación de campos múltiples; sustituir autenticación provisional cuando E2 entregue su interfaz final; ejecutar pruebas integradas. Esta actualización documental no altera la base de datos ni el código de otros integrantes.
