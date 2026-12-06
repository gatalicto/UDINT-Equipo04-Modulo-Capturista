# Catálogo de los 12 Tipos de Entidad OSINT y sus Atributos

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP 
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 3  
**Versión:** 0.2 — 6 de diciembre de 2026  
**Estado:** catálogo base verificado; adecuaciones de integración especificadas, pendientes de implementación y pruebas.  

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
Nombre de usuario o alias en una plataforma. La composición del valor principal prevista para la integración se detalla en la sección 4; la semilla vigente aún utiliza `usuario` como campo principal.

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
| ALIAS | cuenta | nombre_usuario + plataforma | usuario (compatibilidad local); valor principal compuesto `plataforma:nombre_usuario` |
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

**ALIAS.** E5 propuso el valor principal compuesto, por ejemplo `Instagram:@usuario_demo`, conservando `plataforma` y `nombre_usuario` originales en atributos. La adecuación deberá aceptar el campo local `usuario` y evitar duplicar o perder datos al transformar `nombre_usuario`. El catálogo SQL actual admite plataforma opcional: no se impone todavía una plataforma ficticia ni se cambia su obligatoriedad. El tratamiento de plataforma desconocida y la normalización de nombres siguen pendientes; como alternativa de compatibilidad se propone conservar el nombre de usuario sin prefijo cuando no se conoce la plataforma, sujeto a confirmación antes de cerrar el contrato. No se exige URL para un ALIAS por el solo hecho de reutilizar la plantilla `cuenta`.

**PERFIL_RED_SOCIAL.** El valor principal permanece en `url_perfil`. Se conserva la plataforma de origen; debe homologarse con el campo local `red_social` sin perder su valor ni invalidar registros previos. Las diferencias de opciones (p. ej. `X (Twitter)` frente a `X`) requieren una tabla de equivalencias explícita, no una sustitución ciega.

### 4.2 Transformación de definiciones de campo

| E5 | E4 | Regla |
| --- | --- | --- |
| id / tipo_entidad de plantilla | clave_tipo | Mapear mediante la tabla anterior; no utilizar identificadores de plantilla como claves de entidad. |
| nombre | nombre | Mantener o traducir según equivalencia explícita. |
| etiqueta | etiqueta | Conservar etiqueta visible. |
| tipo_dato | tipo | Traducir `lista` a `seleccion`; mantener tipos escalares compatibles, incluido booleano cuando corresponda. |
| obligatorio | requerido | Conservar obligatoriedad de los campos aplicables sin debilitar requisitos locales ni trasladar requisitos de contexto. |
| opciones | opciones | Validar contra opciones homologadas; no aceptar valores arbitrarios. |
| multiple | multiple | Conservar cardinalidad; validar cada elemento de un arreglo, no convertirlo a texto. Pendiente de implementar. |
| — | principal | Determinarlo por clave E4 y reglas de la sección 4.1. |
| vinculo / evidencia | Relaciones o referencias | No almacenar como atributos escalares ni crear relaciones automáticamente sin autorización y validación. |
| solo_lectura / fuente / oculto | Metadatos de interfaz | No confiar en el cliente para campos administrados por el servidor. |
| validacion / seccion / orden | Metadatos de presentación y validación | Aplicar restricciones compatibles y explícitas; no ejecutar reglas externas arbitrarias. |

Las definiciones externas se normalizan antes de entregarlas como `campos` al frontend. Se mantiene el catálogo local si no hay plantilla compatible, si no está disponible o si la definición no puede validarse. No se sustituye silenciosamente una definición por otra que impida leer o editar evidencias existentes. El mecanismo de recuperación en el backend central se adecuará según la interfaz vigente de E5; `PLANTILLAS_URL` describe la implementación independiente previa, no una dependencia definitiva obligatoria.

### 4.3 Separación de datos

| Grupo | Tratamiento previsto |
| --- | --- |
| id_caso, numero_caso, titulo_caso, categoria_delito, prioridad_caso, estatus_caso | Contexto de E3; verificar contra el expediente, no duplicarlo como atributos. |
| id_capturista, fecha_captura | Identidad autenticada y fecha de captura del sistema; no confiar en valores enviados por el usuario. |
| fuente, herramienta, fecha_obtencion, notas | Metadatos propios de E4, fuera de `atributos`. La fecha de captura de E5 no equivale automáticamente a fecha de obtención. |
| fuentes, herramientas_usadas, nivel_confianza y otros campos analíticos | No copiar indiscriminadamente. E5 conserva su captura analítica; la eventual incorporación de atributos adicionales requiere una definición validada. |
| vinculos y evidencia_relacionada | Referenciar evidencias existentes mediante identificadores y operaciones autorizadas de relaciones cuando corresponda. |
| plantilla_slug | Identificador de plantilla de E5, no reemplaza `clave_tipo` ni crea una nueva entidad. |
| rfc de organizacion y datos excluidos por el alcance | No incorporar al formulario E4. |

### 4.4 Equivalencias adicionales propuestas para revisión técnica

Las siguientes transformaciones no constituyen cambios ya aprobados de la semilla SQL:

| E5 | E4 / propuesta |
| --- | --- |
| correo.valido = Sí / No / No verificado | `verificado` = true / false / ausente; no representar desconocido como false. |
| telefono.operador | `compania` |
| telefono.tipo_linea = Móvil / Fijo / VoIP | MOVIL / FIJO / VOIP; Desconocido queda sin valor mientras no exista opción canónica. |
| persona.alias (multiple) | Validar arreglo de textos cuando proceda; conservar compatibilidad con texto escalar previo. |
| dominio_ip.registros_dns | Revisar semántica antes de equipararlo a `servidores_dns`; no asumir equivalencia. |
| organizacion.sitio_web (vinculo) | No convertir una referencia en URL sin resolverla y validarla; el campo local sigue siendo URL. |

Los campos adicionales solo se exponen si están permitidos por el alcance, cuentan con una definición validada y se preserva la lectura de registros previos. Los cambios persistentes de la semilla se coordinarán con E1 mediante una migración de actualización; no se reescribe la migración aprobada.

---

## 5. Reglas de validación y seguridad

- Mantener las 12 claves y comprobar que el tipo esté activo. Validar atributos en el backend; rechazar campos no definidos para la definición aplicable.
- Los campos requeridos no pueden estar vacíos. El valor principal se deriva en el servidor y no se acepta como dato confiable del cliente.
- Validar formato de correo, teléfono, dominio, IPv4/IPv6, URL HTTP(S), fecha, número, booleano y selección. Los arreglos se validarán elemento por elemento cuando el campo sea múltiple. No se deben truncar silenciosamente identificadores ni valores principales.
- Conservar los límites de metadatos del contrato: fuente hasta 300 caracteres, herramienta hasta 150, notas opcionales hasta 5000; fecha_obtencion válida y no futura. Para campos de texto se parte de los límites del validador actual (500 y 5000 para texto largo).
- IMAGEN y DOCUMENTO requieren archivo según el catálogo aprobado; verificar tipo permitido e integridad SHA-256. El estado de captura pendiente de archivo debe distinguirse de una evidencia completa.
- La escritura requiere ADMINISTRADOR o CAPTURISTA con asignación activa como CAPTURISTA y caso ABIERTO o EN INVESTIGACION. INVESTIGADOR es rol por caso de consulta/análisis; CONSULTOR no adquiere acceso global por una asignación. EN PAUSA y CERRADO son de solo lectura.
- El rol general proviene de autenticación compartida. Para desarrollo se utilizará la interfaz provisional de E1; la implementación definitiva de E2 consultará el rol vigente en BD.
- Las consultas delegadas de E9 requieren X-API-Key con alcance `evidencias:leer` y JWT. El parámetro previsto `incluir_contenido=true` devuelve solamente atributos y notas autorizados, conservando paginación; no amplía permisos.
- Aplicar auditoría y custodia conforme a las operaciones. Utilizar únicamente ejemplos ficticios y no exponer secretos.

## 6. Criterios de aceptación de la adecuación

| ID | Verificación prevista |
| --- | --- |
| CAT-01 | Los 12 tipos activos y sus campos base coinciden con la migración aprobada. |
| CAT-02 | Las siete plantillas se traducen a las nueve claves compatibles; los tres tipos restantes conservan su catálogo local. |
| CAT-03 | Se conservan los campos principales y se valida la composición de ALIAS; plataforma desconocida queda pendiente de definición. |
| CAT-04 | El campo múltiple se valida por elemento y no se confunde con un vínculo ni un archivo. |
| CAT-05 | Una plantilla ausente, incompatible o no disponible permite recurrir al catálogo local sin perder registros existentes. |
| CAT-06 | Se rechazan datos inválidos, campos no autorizados y escrituras sin permisos o en expedientes de solo lectura. |
| CAT-07 | IMAGEN y DOCUMENTO no se consideran completos sin un archivo permitido y su hash. |
| CAT-08 | Una consulta E9 no devuelve contenido de evidencias no autorizadas, incluso si solicita contenido adicional. |

Estos criterios son casos previstos, no resultados de ejecución. La definición final de los campos extendidos, la interfaz de plantillas y los casos límite de ALIAS deberán reflejarse en el OpenAPI y plan de pruebas.

## 7. Control de versión y referencias

- v0.1: catálogo base de 12 tipos.
- v0.2: catálogo base contrastado con SQL aprobado; incorpora correspondencias de plantillas, acuerdos de autorización y criterios de validación pendientes de implementar.
- [Migración SQL aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql) — blob Git `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Alcance del Módulo 4 v0.1](../01_alcance/Alcance_Modulo4_UDINT_v0.1.docx).
- [Minuta de acuerdos v0.2](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.2.docx).
- [Matriz de adecuaciones v0.2](../07_gestion/Matriz_adecuaciones_Equipo4_v0.2.xlsx).
- [Plantillas E5 revisadas (PR #14, revisión bd6778e)](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/bd6778e7779cf2390605d3b71769af15d1599cfc/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json). Referencia de transformación, no contrato definitivo de main.
- [Interfaz provisional de autenticación E1](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py).

**Pendientes:** confirmar tratamiento de plataforma desconocida y equivalencias de opciones; implementar transformación y validación de campos múltiples; sustituir autenticación provisional cuando E2 entregue su interfaz final; ejecutar pruebas integradas. Esta actualización documental no altera la base de datos ni el código de otros integrantes.
