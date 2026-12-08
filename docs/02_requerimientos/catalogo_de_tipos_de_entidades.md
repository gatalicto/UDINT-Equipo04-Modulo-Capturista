# Catálogo de los 12 Tipos de Entidad OSINT y sus Atributos

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 3  
**Versión:** 0.4 — 7 de diciembre de 2026  
**Estado:** borrador para revisión de la tercera actualización documental. Catálogo local aprobado sin cambios. Contrato de adaptación E5 en homologación; implementación candidata y pruebas pendientes de integración.

---

## 1. Propósito y alineación técnica

Este catálogo define los **12 tipos de entidad OSINT** (`RF-04.02`) sembrados en la tabla `cap_tipos_entidad` y expuestos en `GET /api/v1/capturista/tipos-entidad`. Cada tipo describe los **campos dinámicos** (`campos`) que renderiza el frontend y valida el backend. Las secciones 2 y 3 conservan el catálogo local aprobado en SQL (44 campos); las secciones 4 a 7 actualizan el contrato de adaptación a E5 (`RF-04.08`) sin cambiar la semilla, la migración aprobada ni las rutas propias de E4.

- **Metadatos comunes (`RF-04.03`):** `fuente` (máx. 300), `herramienta` (máx. 150), `fecha_obtencion` (ISO 8601, no futura), `id_capturista` (identificador obtenido de la autenticación compartida; también registra al ADMINISTRADOR cuando realiza el alta) y `notas` (opcional, máx. 5000). Los metadatos obligatorios no se sustituyen por atributos analíticos de E5.
- **Protección de datos:** no se solicitan CURP, RFC ni identificaciones oficiales en este catálogo; no se incorporan automáticamente campos externos de esa naturaleza. Todos los registros de prueba emplean datos ficticios, dominios `.example` e IP de documentación (RFC 5737 para IPv4). Esta restricción es un criterio de diseño, no una certificación de cumplimiento legal.
- **Tipos locales:** `texto`, `texto_largo`, `correo`, `telefono`, `dominio`, `ip`, `url`, `fecha`, `numero`, `booleano` y `seleccion` (con arreglo `opciones`). La extensión `multiple` permite arreglos sin crear tipos de entidad adicionales; la representación de selección múltiple se homologa en 4.2.
- **Corte de evidencia:** E4 `f0daa65` (matriz v0.4 publicada; código de Arturo hasta `67e46b0`, de Moi hasta `3426d02`); repositorio central `b9e0dc7`. Las revisiones de código son estáticas. Los acuerdos funcionales, propuestas internas, implementaciones candidatas y pruebas ejecutadas se distinguen expresamente.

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
Nombre de usuario o alias en una plataforma. La composición del valor principal se detalla en la sección 4.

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

Se mantienen las doce claves. Las siete plantillas de E5 permiten proyectar nueve tipos de E4 al desdoblar `cuenta` y `dominio_ip`; los otros tres conservan su formulario local. Esta cobertura es un objetivo de integración, no una afirmación de que los nueve tipos ya funcionen con la API real. No se crean tipos adicionales ni se duplican las capturas analíticas de E5 como evidencias.

### 4.1 Correspondencia de tipos y valor principal

| Clave E4 | Plantilla E5 (id del JSON revisado) | Campo de origen | Campo canónico E4 / valor principal previsto |
| --- | --- | --- | --- |
| PERSONA | persona | nombre_completo | nombre_completo |
| ALIAS | cuenta | nombre_usuario + plataforma | usuario; `plataforma:usuario` si se conoce, `usuario` si no |
| CORREO | correo | direccion | correo |
| TELEFONO | telefono | numero | numero |
| DOMINIO | dominio_ip | valor; tipo = Dominio o Subdominio | dominio |
| IP | dominio_ip | valor; tipo = IPv4 o IPv6 | direccion_ip |
| PERFIL_RED_SOCIAL | cuenta | url_perfil | url_perfil |
| UBICACION | ubicacion | nombre_lugar | descripcion |
| ORGANIZACION | organizacion | nombre | nombre |
| VEHICULO | Sin equivalente | — | placa (local) |
| IMAGEN | Sin equivalente | — | titulo (local; archivo obligatorio) |
| DOCUMENTO | Sin equivalente | — | titulo (local; archivo obligatorio) |

**Reglas de proyección:** `tipo_entidad` de E5 (o `clave_tipo` si la interfaz definitiva así lo permite) debe existir explícitamente y corresponder a la clave E4 mediante la tabla, no mediante igualdad literal de ambas cadenas. No sustituir el tipo por el ID de la plantilla. `cuenta` puede proyectarse a ALIAS o PERFIL_RED_SOCIAL; `dominio_ip` a DOMINIO o IP. La proyección se valida según la clave elegida y el valor/subtipo, tanto en alta como en recuperación histórica. La clave de la evidencia no cambia al editarla. Los ID de la tabla son los de los JSON publicados, no valores garantizados por la futura API.

**Campo principal:** se elige expresamente por clave E4, nunca por orden de aparición ni por el primer campo obligatorio. En particular, `id_caso`, `numero_caso` e `id_capturista` no son valores principales. El backend deriva `valor_principal` y valida su formato y longitud (hasta 500 caracteres, sin truncamiento silencioso).

**ALIAS (criterio acordado):** conservar `usuario` como campo canónico y traducir `nombre_usuario`. Si se conoce la plataforma, derivar `plataforma:usuario` (p. ej. `Instagram:@usuario_demo`); si no, conservar solo el usuario. No inventar plataforma ni exigir URL por reutilizar `cuenta`. No recodificar identificadores históricos automáticamente. La normalización de espacios y variantes requiere pruebas.

**PERFIL_RED_SOCIAL:** `url_perfil` sigue siendo principal; homologar `plataforma` con `red_social` y `nombre_usuario` con `usuario` cuando corresponda. `X (Twitter)` → `X` es equivalencia acordada. No imponer al perfil el requisito de usuario de `cuenta` si el campo local es opcional. Las plataformas adicionales que no estén en el catálogo local requieren decisión técnica; no convertirlas automáticamente en `Otra` ni alterar la semilla.

**DOMINIO/IP:** `valor` se proyecta a `dominio` o `direccion_ip` y se aplica el validador E4 correspondiente. El subtipo Dominio/Subdominio o IPv4/IPv6 debe concordar con la clave y el valor; no admitir una IP como dominio ni confundir versiones de IP. No inventar el subtipo si falta información necesaria.

### 4.2 Transformación de definiciones de campo

| E5 | E4 | Regla y estado |
| --- | --- | --- |
| id, tipo_entidad, version, activa | identidad externa / clave_tipo | Validar identidad explícita y proyección; version entero positivo; activa para catálogo/alta vigente. No exigir activa para recuperar una versión histórica válida. Pendiente de completar en todos los caminos del adaptador. |
| nombre, etiqueta | nombre, etiqueta | Conservar etiqueta y traducir nombre solo con equivalencia explícita. No duplicar campos ni permitir colisiones de nombres tras transformar. |
| tipo_dato | tipo | Ya se lee en el candidato de Arturo. Traducir tipos comunes; `lista` → `seleccion`; `dominio` y `booleano` derivados solo por equivalencia explícita. No convertir tipos desconocidos automáticamente a texto. |
| obligatorio | requerido | Conservar obligatoriedad aplicable y requisitos locales, sin trasladar requisitos de contexto o de otra proyección. |
| opciones | opciones + opciones_detalle | `opciones`: arreglo de valores canónicos; `opciones_detalle`: arreglo `{valor, etiqueta}`. Validar por valor, no por etiqueta. Adaptar cadenas de los JSON actuales y objetos del contrato declarado. Para no selección, omitir opciones o respetar nulabilidad que se acuerde en OpenAPI. |
| multiple | multiple | Booleano; `true` requiere arreglo y validación de cada elemento. Conservar escalares históricos sin reescribirlos. Selección múltiple canónica: `tipo: seleccion`, `multiple: true`; aceptar `seleccion_multiple` transitoriamente en la interfaz, sin exigir nueva enumeración local. |
| — | principal | Determinado por 4.1, no por obligatoriedad. |
| vinculo, plantilla_destino | relación/referencia | No convertir a texto libre ni generar relaciones automáticamente. Solo mediante operaciones E4 autorizadas, validando destino, identidad y pertenencia al mismo caso cuando corresponda. Representación de referencias pendiente de acuerdo técnico. |
| evidencia | referencia a evidencia existente | No equivale a subir archivo ni a duplicar cadena de custodia. Validar ID, caso, permiso y estado; no exponer almacenamiento interno. Si no hay mecanismo acordado, no presentar como atributo ordinario editable. |
| solo_lectura, fuente, oculto | metadatos y restricciones | Los campos institucionales se resuelven o excluyen conforme a 4.3; no confiar en valores del cliente. Los valores históricos protegidos se conservan. `oculto` no equivale a autorización ni sustituye control de acceso. |
| validacion | restricción de formato | Regex o null según E5; aplicar únicamente reglas revisadas, acotadas y compatibles con E4; no ejecutar reglas externas arbitrarias. Pendiente de implementación. |
| ayuda, seccion, orden | presentación | Conservar metadatos aplicables; el orden no altera el principal ni las reglas de validación. |

Ejemplo **propuesto** de normalización de una lista externa (no modifica el catálogo local):

```json
{
  "nombre": "tipo_linea",
  "etiqueta": "Tipo de línea",
  "tipo": "seleccion",
  "requerido": false,
  "principal": false,
  "multiple": false,
  "opciones": ["MOVIL", "FIJO", "VOIP"],
  "opciones_detalle": [
    {"valor": "MOVIL", "etiqueta": "Móvil"},
    {"valor": "FIJO", "etiqueta": "Fijo"},
    {"valor": "VOIP", "etiqueta": "VoIP"}
  ]
}
```

La opción externa `Desconocido` requiere una representación explícita (4.4); el ejemplo no pretende eliminarla de la definición original de E5. El adaptador debe conservar las etiquetas y la información histórica pertinente sin inventar un valor canónico. Las definiciones incompatibles no se ofrecen como externas válidas.

### 4.3 Separación de datos y campos institucionales

La inspección de los siete JSON actuales de E5 confirma que incluyen `id_caso`, `numero_caso`, `id_capturista`, `fecha_captura` y `nivel_confianza` obligatorios, además de otros datos del expediente. `id_caso` es oculto y de solo lectura; `numero_caso` e `id_capturista` son de solo lectura. En el candidato actual E4, un campo requerido que el formulario omite por ser oculto o de solo lectura puede provocar 422. Se propone la siguiente proyección, pendiente de confirmar entre Arturo y Moi y, si corresponde, con E5.

| Grupo | Tratamiento previsto / fuente confiable |
| --- | --- |
| id_caso | ID de la ruta y expediente autorizado; no duplicar como atributo dinámico. |
| numero_caso, titulo_caso, categoria_delito, prioridad_caso, estatus_caso | Contexto E3 obtenido de la consulta institucional autorizada; mostrar solo si es necesario, no pedirlo ni duplicarlo como atributos de evidencia. |
| id_capturista | Usuario autenticado, determinado por el backend; no aceptar ID arbitrario del cliente. |
| fecha_captura | Fecha de registro/captura del sistema; no equivale a `fecha_obtencion` ni se solicita como campo dinámico obligatorio. |
| fuente, herramienta, fecha_obtencion, notas | Metadatos propios de E4 fuera de atributos. No duplicarlos ni sustituirlos automáticamente. |
| nivel_confianza, fuentes, herramientas_usadas, otros campos analíticos | E5 conserva su captura analítica. No imponerlos como obligatorios en E4 solo por estar en la plantilla. Atributos adicionales requieren definición y alcance acordados. |
| vinculo / evidencia_relacionada / fotografia | Referencias, no adjuntos ni atributos escalares automáticos; seguir 4.2 y el contrato autorizado de relaciones/archivos. |
| id / version / plantilla_slug de E5 | Identidad de la definición, separada de `evidencias.version`; administrar en backend conforme a 4.6. |
| rfc de organizacion y otros datos excluidos | No incorporar al formulario E4. |

**Regla propuesta:** excluir del conjunto de `campos` dinámicos editables los datos ya representados por el modelo E4/E3; si una presentación necesita contexto, resolverlo en el servidor o con consultas autorizadas. La validación del alta debe trabajar sobre la definición proyectada a E4, no exigir al cliente todos los campos de la captura analítica de E5. Si se acuerda conservar algún campo de contexto como snapshot, definir previamente su fuente, protección, versionamiento y necesidad; no ampliar el alcance de forma unilateral.

### 4.4 Equivalencias acordadas y transformaciones por revisar

Las equivalencias de plataforma y tipo de línea son criterios funcionales previamente acordados; las otras transformaciones se apoyan en los JSON revisados y requieren homologación técnica. No alteran la semilla SQL.

| E5 | E4 / tratamiento | Estado |
| --- | --- | --- |
| cuenta.nombre_usuario | usuario | Correspondencia funcional; adaptación pendiente |
| cuenta.plataforma | plataforma (ALIAS) / red_social (PERFIL_RED_SOCIAL) | Proyección pendiente |
| cuenta.plataforma = X (Twitter) | red_social = X | Equivalencia acordada |
| cuenta.plataforma = WhatsApp, GitHub, Reddit, Discord | No existen como opciones locales de red_social; resolver extensión o compatibilidad sin perder origen | Pendiente técnico |
| correo.direccion | correo | Correspondencia funcional; adaptación pendiente |
| correo.valido = Sí / No / No verificado | verificado = true / false / ausente; no representar desconocido como false | Transformación por verificar |
| telefono.operador | compania | Correspondencia propuesta por verificar |
| telefono.tipo_linea = Móvil / Fijo / VoIP | MOVIL / FIJO / VOIP | Equivalencias acordadas |
| telefono.tipo_linea = Desconocido | Sin valor canónico local; conservar información de origen cuando proceda, sin inventar tipo | Representación pendiente |
| persona.alias (multiple) | Arreglo de textos si corresponde; conservar escalar histórico sin convertirlo automáticamente | Cardinalidad acordada; prueba pendiente |
| dominio_ip.valor + tipo | dominio o direccion_ip según 4.1 | Proyección y validación pendientes |
| dominio_ip.registros_dns | No equiparar automáticamente con servidores_dns: texto largo de registros no equivale necesariamente a lista de servidores | Pendiente técnico |
| ubicacion.nombre_lugar | descripcion | Correspondencia funcional; adaptación pendiente |
| ubicacion.direccion (texto_largo) | direccion (texto local) | Revisar compatibilidad de longitud; no truncar silenciosamente | Pendiente técnico |
| organizacion.sitio_web (vinculo) | sitio_web (URL local) solo si se resuelve y valida una URL autorizada; no convertir ID en URL | Pendiente técnico |

La equivalencia de campos adicionales requiere definición validada y preservación de registros previos. Si se necesitara una modificación persistente del catálogo SQL, debe coordinarse con E1 mediante nueva migración; no reescribir la aprobada.

### 4.5 Interfaz de recuperación acordada con E5

| Método y ruta de E5 | Entrada | Respuesta declarada / acuerdo |
| --- | --- | --- |
| GET /api/v1/plantillas | JWT; filtros opcionales tipo_entidad y activa | `{total, data: [{id, nombre, tipo_entidad, version, activa}]}` |
| GET /api/v1/plantillas/{id} | JWT; ID real del listado | Definición vigente con campos[] |
| GET /api/v1/plantillas/{id}/versiones/{version} | JWT; ID y versión exactos | Definición histórica con campos[]; 404 si no existe |

Acuerdo funcional: al modificar una plantilla E5 se crea una versión nueva; las anteriores se conservan para consultar evidencias históricas. Version positiva entera; ID real no inventado. El YAML definitivo debe confirmar tipo exacto de ID, version, nulabilidad y modelos. E5 declaró errores 401/404 `{error, codigo}`; E4 conserva su formato `detail`. No reenviar JWT a destinos arbitrarios; únicamente al servicio configurado y confiable (`PLANTILLAS_URL` / `EQUIPO5_API_URL` en el candidato, sujeto al montaje institucional). No compartir secretos JWT.

**Política:** propagar 401/403 tanto en listado como en detalle; no ocultarlos mediante respaldo local. Ante indisponibilidad, ausencia de plantilla compatible o definición inválida, el catálogo puede ofrecer una opción local explícita a un usuario autorizado. No cambiar automáticamente a local después de que el usuario haya seleccionado una definición E5. Una versión histórica no se sustituye por la vigente ni por local. Filtrar plantillas inactivas para catálogo/alta, no descartar versiones históricas válidas solo por inactividad actual.

**Verificación de repositorio central:** en `b9e0dc7` los siete JSON son activos y tienen versión 1, ID y tipo_entidad explícitos. Sus listas usan cadenas y algunas propiedades opcionales se omiten; no son el YAML definitivo. El snapshot `openapi_capturista.json` y el router central aún corresponden a `/api/v1/capturista/plantillas`, `/capturista/capturas` y `/capturista/exportar`; no acreditan las tres rutas nuevas. El YAML `openapi_plantillas.yaml` v1.0.0 anunciado y las pruebas contra API real siguen pendientes. No duplicar las rutas de E5 dentro del OpenAPI de E4.

### 4.6 Referencias, versionamiento y persistencia

El contrato interno candidato distingue tres orígenes. `SIN_REFERENCIA` es una propuesta de Arturo favorable en la quinta auditoría, pendiente de confirmación conjunta con Moi; no se considera un valor de alta.

| Origen | Alta | Consulta | Persistencia propuesta/candidata | Edición |
| --- | --- | --- | --- | --- |
| EQUIPO_5 | Sí, id y version obligatorios | Sí | `_plantilla = {origen, id, version}` | Definición histórica exacta y compatible |
| CATALOGO_LOCAL | Sí, solo origen | Sí | `_plantilla = {origen: CATALOGO_LOCAL}` | Catálogo local aplicable |
| SIN_REFERENCIA | No | Sí, solo origen | Ausencia histórica de `_plantilla`; no añadir marca retroactiva | Catálogo local aplicable con preservación histórica; bloquear si no es seguro |

No tratar metadatos E5 dañados, incompletos o desconocidos como una evidencia local editable. La ausencia histórica de referencia no prueba procedencia local. `_plantilla` se reserva al backend dentro de `evidencias.atributos` (JSONB); no requiere nueva columna ni tabla. El cliente no administra este bloque. La versión de plantilla y `evidencias.version` son independientes. La edición no cambia la referencia histórica ni convierte una evidencia antigua a local; cualquier futura migración de definición requeriría una operación acordada y trazabilidad.

#### 4.6.1 Catálogo y alta

En `GET /tipos-entidad`, cada tipo debe informar `origen_plantilla` y `referencia_plantilla` coherentes con la definición ofrecida. El candidato mantiene `plantilla_id` y `version_plantilla` como compatibilidad transitoria; para local ambos son null. No inventar ID/version externos. El frontend debe bloquear el alta externa si la referencia está incompleta.

```json
{"origen": "EQUIPO_5", "id": "telefono", "version": 1}
```

```json
{"origen": "CATALOGO_LOCAL"}
```

En `POST /casos/{id_caso}/evidencias` se utiliza `referencia_plantilla` junto con la clave o ID del tipo E4, atributos y metadatos de evidencia. Verificar en servidor que la definición seleccionada coincide con el ID, versión, tipo/proyección y estado activo real. No aceptar `SIN_REFERENCIA` en altas ni ID/version en referencias locales. El camino antiguo sin referencia y `plantilla_id` es compatibilidad del candidato; debe aplicar comprobaciones equivalentes o retirarse tras acuerdo, evitando eludir el control de versión. Una selección local explícita no debe transformarse en externa al guardar.

| Situación | Respuesta E4 prevista |
| --- | --- |
| Referencia incompleta, inválida o tipo incompatible | 422 |
| Versión seleccionada ya no vigente | 409, `detail.codigo = PLANTILLA_VERSION_CONFLICTO`, `detail.mensaje`, `detail.version_vigente` |
| Plantilla externa seleccionada no disponible/incompleta | 503, `detail.codigo = PLANTILLA_NO_DISPONIBLE`, `detail.mensaje` |
| Autorización de E5 rechazada | 401/403 conforme al rechazo; sin fallback silencioso |

La versión seleccionada debe ser positiva y entera; no completar versiones ausentes, inválidas o identidades por inferencia. La discrepancia de plantilla o tipo debe distinguirse de otros conflictos de negocio. No ofrecer recarga ante cualquier 409.

#### 4.6.2 Consulta y edición histórica

`GET /evidencias/{id_evidencia}` conserva la estructura de detalle existente y añade las siguientes propiedades del contrato interno candidato:

```json
{
  "referencia_plantilla": {"origen": "EQUIPO_5", "id": "telefono", "version": 1},
  "definicion_plantilla": {
    "origen": "EQUIPO_5",
    "id": "telefono",
    "version": 1,
    "clave_tipo": "TELEFONO",
    "campos": []
  },
  "edicion_habilitada": true,
  "error_plantilla_historica": null
}
```

Fragmento ilustrativo de estructura; `campos` debe contener la definición proyectada válida (el arreglo vacío no habilita edición real). Para definición local, se propone `id: null`, `version: null`, `origen: CATALOGO_LOCAL`, `clave_tipo` y `campos` aplicables; el candidato aún genera identidad/version local en `_plantilla_local`, pendiente de homologar. Para `SIN_REFERENCIA`, la referencia conserva ese origen aun si se usa una definición local aplicable.

Cuando no es posible recuperar la definición exacta de E5 por ausencia, incompatibilidad o indisponibilidad, se conserva el detalle autorizado, `definicion_plantilla: null`, `edicion_habilitada: false` y un mensaje en `error_plantilla_historica`; el PUT se bloquea con 409 y `detail.codigo = PLANTILLA_HISTORICA_NO_DISPONIBLE`. Los rechazos 401/403 se propagan. La edición de datos de esa evidencia se bloquea, no todo el expediente; las demás operaciones siguen sus permisos y reglas. No confundir indisponibilidad de plantilla con baja, expediente cerrado u otros 409.

En PUT, `atributos` es opcional: si solo cambian notas/metadatos de procedencia, no se envía el objeto y se preserva íntegro. No se relaja la regla de bloqueo histórico sin nuevo acuerdo. Si cambian campos dinámicos, conservar valores históricos intactos y atributos preexistentes fuera de la definición (no editables); rechazar nuevos desconocidos o cambios de solo lectura. Respetar eliminación explícita de campos opcionales editables según el contrato de formulario completo; no borrar campos protegidos u omitidos por el frontend. No revalidar ni normalizar innecesariamente valores históricos sin cambios; verificar cambios de tipo JSON de forma estricta (booleano no equivale a número). No truncar ni migrar silenciosamente. Los cambios válidos incrementan la versión de evidencia y generan custodia; los rechazos no modifican datos ni versiones. La preservación y la protección en alta/PUT deben comprobarse en backend, no solo en UI.

---

## 5. Reglas de validación y seguridad

- Mantener las 12 claves y comprobar que el tipo esté activo; validar atributos contra la definición proyectada, con la excepción controlada de históricos intactos de 4.6. Rechazar campos nuevos desconocidos. Los campos requeridos aplicables no pueden quedar vacíos; el principal se deriva en servidor.
- Validar correo, teléfono, dominio, IPv4/IPv6, URL HTTP(S), fecha, número, booleano y selección. Los arreglos se validan por elemento. Los límites de los textos dinámicos deben homologarse con OpenAPI: v0.3 refería 500/5000 para texto y texto largo; el candidato aplica limpieza hasta 2000, lo que no constituye un nuevo límite aprobado. Rechazar exceso según el límite acordado y evitar truncamiento de valores históricos/principales.
- Conservar los límites de metadatos comunes de la sección 1. IMAGEN/DOCUMENTO requieren archivo permitido y SHA-256; distinguir captura pendiente de archivo de evidencia completa. No crear archivos a partir de campos de referencia de E5.
- Escritura: ADMINISTRADOR o CAPTURISTA con asignación activa CAPTURISTA y caso ABIERTO o EN INVESTIGACION. INVESTIGADOR es rol por caso; CAPTURISTA con asignación activa INVESTIGADOR puede consultar custodia, verificar SHA-256 y descargar archivos autorizados, sin escritura y con auditoría. CONSULTOR no consume directamente E4 según E7. EN PAUSA y CERRADO son solo lectura. La homologación efectiva del permiso sensible sigue pendiente.
- Autenticación compartida `app.auth_jwt`: rol e identidad vigentes, revocación y API Key institucional conforme a E1/E2; modo provisional solo para desarrollo. No aceptar identidad arbitraria ni compartir secreto de firma.
- E9: JWT y API Key `evidencias:leer` únicamente para listado/detalle autorizados; `incluir_contenido=true` no amplía permisos ni habilita custodia, archivos, relaciones o resumen. E10: viabilidad confirmada por E2 de API Key exclusiva `evidencias:resumen`, independiente de E9; identidad delegada pendiente de decisión E1/E2/E10. No habilitarla hasta acordar y verificar el flujo. Resumen ordinario con JWT autorizado permanece separado de la llamada delegada.
- Auditoría y custodia conforme a las operaciones; orden de devolución candidato ascendente por `id_movimiento`, presentación puede invertirlo. No confundir versión de evidencia con versión de plantilla. Emplear datos ficticios y no exponer secretos ni rutas privadas de almacenamiento.

## 6. Criterios de aceptación de la adecuación

Se conservan CAT-01 a CAT-12 y se precisan sus condiciones. CAT-13 a CAT-18 amplían escenarios de contrato, preservación e integridad. Son criterios previstos, no pruebas ejecutadas ni nuevos requisitos funcionales independientes.

| ID | Verificación prevista |
| --- | --- |
| CAT-01 | Los 12 tipos activos y los 44 campos base coinciden con la migración aprobada, sin alterar principales ni archivo obligatorio. |
| CAT-02 | Siete plantillas proyectadas a nueve claves compatibles; tres tipos restantes conservan catálogo local. Probar ambas proyecciones de cuenta y dominio_ip. |
| CAT-03 | Principal por clave E4, no por orden u obligatoriedad; ALIAS con/sin plataforma; DOMINIO/IP con subtipo y valor coherentes. |
| CAT-04 | Campo múltiple valida cada elemento; no confundir vínculo ni referencia con atributo escalar o archivo; preservar escalar histórico. |
| CAT-05 | Catálogo local explícito ante ausencia, incompatibilidad o caída; alta externa seleccionada no cambia a local silenciosamente. |
| CAT-06 | Rechazar datos inválidos, campos nuevos no autorizados y escrituras sin permiso o en expediente de solo lectura. |
| CAT-07 | IMAGEN/DOCUMENTO no completos sin archivo permitido y su hash. |
| CAT-08 | E9 no obtiene contenido no autorizado, aun con incluir_contenido; sin acceso a operaciones fuera de alcance. |
| CAT-09 | Listado, detalle vigente e histórico mediante JWT; filtros y activa aplicables; 401/403 propagados y caída diferenciada; prueba real condicionada a YAML y API. |
| CAT-10 | Opciones valor/etiqueta y equivalencias correctas; `tipo_dato`, `obligatorio`, multiple y metadatos normalizados; regex compatible; protección de campos institucionales y solo lectura. |
| CAT-11 | Alta conserva id/version reales, independientes de versión de evidencia; referencia incompleta 422, versión desactualizada 409 estructurado, indisponibilidad 503; metadatos cliente no cambian `_plantilla`. |
| CAT-12 | Consulta y edición históricas requieren identidad y proyección exactas; ausencia/incompatibilidad bloquea PUT 409 y conserva lectura autorizada sin sustitución. |
| CAT-13 | Catálogo local sin ID/version ficticios; alta local rechaza id/version no permitidos; consulta distingue `SIN_REFERENCIA`, que no se admite en altas. |
| CAT-14 | PUT sin atributos los conserva íntegros; PUT con cambios conserva históricos intactos, rechaza atributos nuevos desconocidos o cambios en históricos no definidos y respeta solo lectura/ocultos. |
| CAT-15 | Proyección excluye o resuelve datos institucionales desde ruta, E3 y JWT; alta no exige campos ocultos administrados ni permite suplantación; principal de entidad correcto. |
| CAT-16 | Plantilla vigente incompleta/inactiva o tipo erróneo no se ofrece como E5 válida; validar también el camino antiguo; versión histórica inactiva pero válida no se confunde con una vigente. |
| CAT-17 | El frontend distingue `detail.codigo` y muestra mensaje de plantilla; otros 409 no ofrecen recarga errónea; referencia externa incompleta bloquea alta. |
| CAT-18 | Rechazos de alta/edición no alteran persistencia, versión ni custodia; cambios válidos conservan origen/versión de plantilla y generan trazabilidad. |

### 6.1 Estado comprobado y pendientes de prueba

| Elemento | Evidencia al corte | Estado |
| --- | --- | --- |
| Catálogo base | SQL aprobado `318cf28`, 12 tipos / 44 campos | Contrastado estáticamente |
| API de E5 | JSON actuales + snapshot antiguo de E5; acuerdo de nuevas rutas | API definitiva y YAML pendientes |
| Arturo | Candidato `67e46b0`: tipo_dato, referencia, errores estructurados, listado 401/403, validación histórica y preservación mejorada | Favorable con observaciones; faltan equivalencias, proyección institucional, filtros activos, comprobaciones de todos los caminos y ajustes de identidad local |
| Moi | Candidato `3426d02`: referencia, definición histórica, opciones, preservación frontend | Favorable con observaciones; falta consumo de detail.codigo, referencia estricta y confirmación de SIN_REFERENCIA |
| Pruebas Arturo | 14 passed reportados sobre versión anterior y base PostgreSQL 16 desechable; 21 casos previstos actualmente (6 evidencias + 15 adaptador) | No se ha recibido nuevo resultado de los 21 ni se reprodujo el anterior |
| Pruebas E4/E5 | Simulaciones disponibles; rutas reales pendientes | Integración sin verificar |

Los criterios deben enlazarse con los identificadores del plan de pruebas v0.4 y el OpenAPI v1.3.0 en preparación. No marcar pruebas como aprobadas solo por existir código o por una inspección estática.

---

## 7. Control de versión y referencias

- v0.1: catálogo base de 12 tipos.
- v0.2: catálogo contrastado con SQL aprobado; correspondencias, autorización y criterios previstos.
- v0.3: confirmaciones E3/E5/E7, interfaz de consulta declarada, equivalencias ALIAS y versionamiento, CAT-09 a CAT-12; conserva CAT-01 a CAT-08.
- v0.4: conserva íntegramente las doce claves y 44 campos locales; actualiza proyecciones de los siete JSON, tratamiento de campos institucionales, versión histórica, contrato interno de referencias y errores, propuesta SIN_REFERENCIA, preservación de atributos y criterios CAT-13 a CAT-18. No implica cambios al SQL ni certificación de integración.
- [Migración SQL aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql) — blob `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Catálogo v0.3, versión anterior](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/f0daa65ed0a130191aeba643e2537cdb416d0c9e/docs/02_requerimientos/catalogo_de_tipos_de_entidades.md).
- [Alcance v0.3](../01_alcance/Alcance_Modulo4_UDINT_v0.3.docx), [Minuta v0.4](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx), [Matriz v0.4](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx).
- [Siete plantillas JSON E5, central b9e0dc7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json).
- [Documento de integración E4/E5 del paquete E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/referencias/INTEGRACION_EQ04_EQ05.md) y [snapshot OpenAPI actual E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/referencias/openapi_capturista.json).
- [Adaptador candidato Arturo](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/67e46b0fccb359d754d77ee86f07ce58aac9247e/backend/app/services/plantillas.py), [router candidato](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/67e46b0fccb359d754d77ee86f07ce58aac9247e/backend/app/routers/evidencias.py), [formulario candidato Moi](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/3426d026f51d5022ee999192809750bca81ed4e6/frontend/src/modules/capturista/components/FormularioEvidencia.jsx).
- [OpenAPI E4 vigente v1.2.0](../04_integracion/openapi_eq04.json), [plan de pruebas vigente v0.3](../05_pruebas/plan_de_pruebas.md). Sus siguientes versiones están pendientes de revisión y publicación.
- [Interfaz provisional de autenticación central](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/backend/app/auth_jwt.py).

**Pendientes:** recibir YAML/API definitiva E5; confirmar proyección de campos institucionales, equivalencias y referencias con Arturo/Moi, incluyendo SIN_REFERENCIA; cerrar seguridad E1/E2; completar validaciones y pruebas simuladas y reales; homologar contrato y plan de pruebas. Esta actualización documental no modifica la base de datos, no ejecuta pruebas y no altera código de otros integrantes.
