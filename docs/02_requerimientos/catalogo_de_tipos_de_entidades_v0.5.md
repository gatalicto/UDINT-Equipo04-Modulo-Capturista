# Catálogo de los 12 Tipos de Entidad OSINT y sus Atributos

> **Actualización de cierre — 8 de diciembre de 2026 (T03).** Catálogo local de 12 tipos y 44 campos sin cambios SQL. Compatibilidad versionada E5 propia de demo: siete definiciones V1 inicializadas, referencia persistida, arreglos validados por elemento y rechazo histórico 409 comprobados. Homologación externa y equivalencias restantes no certificadas. Rama definitiva de entrega: `demo-equipo4`; código funcional `22aa690`; contrato final `1.5.0` (`dfb9ba1`). Véase [reporte final de pruebas](../05_pruebas/04_Reporte_de_Pruebas.md). Los cortes, propuestas, incidencias y resultados anteriores que se conservan en el cuerpo son antecedentes históricos o criterios de diseño; no describen por sí solos el estado actual ni acreditan aceptación exhaustiva.


**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar — Analista y diseñador  
**Actividad:** T03, WBS 2.2; prevista del 10 al 11 de noviembre de 2026  
**Versión:** 0.5 — 8 de diciembre de 2026  
**Estado:** entrega final; catálogo SQL conservado, compatibilidad versionada E5 en demostración y contrato 1.5.0.  
**Corte E4:** `4c2d90d2664b97ef44fbba8c70a32b4b5fa6c473`.  
**Base documental:** catálogo v0.4, blob `e4ce8f90e674eca3b23ad9ffd6058d04c9ade336`.

## 1. Propósito y alineación técnica

Este catálogo define los doce tipos OSINT de RF-04.02, sembrados en `cap_tipos_entidad`, y las reglas de adaptación de plantillas RF-04.08. La definición base está en `cap_tipos_entidad.atributos`; los valores capturados están en `evidencias.atributos`. Ambos son JSONB en PostgreSQL, pero tienen responsabilidades diferentes. El catálogo se ofrece mediante `GET /api/v1/capturista/tipos-entidad`. Las secciones 2 y 3 conservan las claves, etiquetas, tipos, principales, obligatoriedad y opciones de la migración aprobada. No se modifica SQL ni se incorporan nuevas entidades.

Metadatos comunes RF-04.03: `fuente` (máximo 300), `herramienta` (150), `fecha_obtencion` (ISO 8601, no futura), `id_capturista` obtenido de la identidad autenticada, incluido ADMINISTRADOR cuando registra, y `notas` opcionales (5000). Se distinguen de atributos dinámicos y de fecha de captura institucional.

No se solicitan CURP, RFC ni identificaciones oficiales en el catálogo base; no incorporar automáticamente esos campos externos. Los ejemplos y pruebas deben usar datos ficticios, dominios `.example` y direcciones IP de documentación. Es un criterio de diseño, no certificación legal.

Tipos de campo locales admitidos por el contrato: `texto`, `texto_largo`, `correo`, `telefono`, `dominio`, `ip`, `url`, `fecha`, `numero`, `booleano`, `seleccion`. La propiedad `multiple` expresa cardinalidad de arreglos; no agrega tipos de entidad ni obliga a modificar la semilla. La adaptación externa requiere homologación.

La entrega al central es documental según el acuerdo comunicado por el líder; el código se conserva en la rama exclusiva. Se distinguen definición aprobada, contrato objetivo, código inspeccionado y ejecución reportada. RF-04.08 permanece en alcance completo aunque su implementación sea parcial.

## 2. Resumen del catálogo local aprobado

| # | Clave | Nombre visible | Campo principal | Campos | Requiere archivo |
|---:|---|---|---|---:|:---:|
| 1 | `PERSONA` | Persona | `nombre_completo` | 5 | No |
| 2 | `ALIAS` | Nombre de usuario / alias | `usuario` | 2 | No |
| 3 | `CORREO` | Correo electrónico | `correo` | 3 | No |
| 4 | `TELEFONO` | Teléfono | `numero` | 4 | No |
| 5 | `DOMINIO` | Dominio | `dominio` | 4 | No |
| 6 | `IP` | Dirección IP | `direccion_ip` | 4 | No |
| 7 | `PERFIL_RED_SOCIAL` | Perfil de red social | `url_perfil` | 4 | No |
| 8 | `UBICACION` | Ubicación | `descripcion` | 4 | No |
| 9 | `ORGANIZACION` | Organización | `nombre` | 3 | No |
| 10 | `VEHICULO` | Vehículo | `placa` | 5 | No |
| 11 | `IMAGEN` | Imagen | `titulo` | 3 | Sí |
| 12 | `DOCUMENTO` | Documento | `titulo` | 3 | Sí |

## 3. Definición detallada de campos del catálogo local aprobado

### 1. `PERSONA` — Persona

Persona física relacionada con el caso

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `nombre_completo` | Nombre completo | `texto` | Sí | Sí | — |
| `alias` | Alias conocido | `texto` | No | No | — |
| `fecha_nacimiento` | Fecha de nacimiento | `fecha` | No | No | — |
| `nacionalidad` | Nacionalidad | `texto` | No | No | — |
| `ocupacion` | Ocupación | `texto` | No | No | — |

### 2. `ALIAS` — Nombre de usuario / alias

Nombre de usuario o alias en una plataforma

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `usuario` | Nombre de usuario | `texto` | Sí | Sí | — |
| `plataforma` | Plataforma | `texto` | No | No | — |

### 3. `CORREO` — Correo electrónico

Dirección de correo electrónico

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `correo` | Correo | `correo` | Sí | Sí | — |
| `proveedor` | Proveedor | `texto` | No | No | — |
| `verificado` | Existencia verificada | `booleano` | No | No | — |

### 4. `TELEFONO` — Teléfono

Número telefónico

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `numero` | Número (formato internacional) | `telefono` | Sí | Sí | — |
| `pais` | País | `texto` | No | No | — |
| `compania` | Compañía | `texto` | No | No | — |
| `tipo_linea` | Tipo de línea | `seleccion` | No | No | `MOVIL`, `FIJO`, `VOIP` |

### 5. `DOMINIO` — Dominio

Nombre de dominio de Internet

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `dominio` | Dominio | `dominio` | Sí | Sí | — |
| `registrante` | Registrante | `texto` | No | No | — |
| `fecha_registro` | Fecha de registro | `fecha` | No | No | — |
| `servidores_dns` | Servidores DNS | `texto` | No | No | — |

### 6. `IP` — Dirección IP

Dirección IPv4 o IPv6

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `direccion_ip` | Dirección IP | `ip` | Sí | Sí | — |
| `asn` | ASN | `texto` | No | No | — |
| `pais` | País | `texto` | No | No | — |
| `proveedor` | Proveedor | `texto` | No | No | — |

### 7. `PERFIL_RED_SOCIAL` — Perfil de red social

Perfil público en una red social

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `url_perfil` | URL del perfil | `url` | Sí | Sí | — |
| `red_social` | Red social | `seleccion` | Sí | No | `Facebook`, `Instagram`, `X`, `TikTok`, `LinkedIn`, `YouTube`, `Telegram`, `Otra` |
| `usuario` | Usuario | `texto` | No | No | — |
| `seguidores` | Seguidores | `numero` | No | No | — |

### 8. `UBICACION` — Ubicación

Lugar físico o coordenadas

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `descripcion` | Descripción del lugar | `texto` | Sí | Sí | — |
| `direccion` | Dirección | `texto` | No | No | — |
| `latitud` | Latitud | `numero` | No | No | — |
| `longitud` | Longitud | `numero` | No | No | — |

### 9. `ORGANIZACION` — Organización

Empresa, grupo u organización

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `nombre` | Nombre | `texto` | Sí | Sí | — |
| `giro` | Giro | `texto` | No | No | — |
| `sitio_web` | Sitio web | `url` | No | No | — |

### 10. `VEHICULO` — Vehículo

Vehículo automotor

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `placa` | Placa | `texto` | Sí | Sí | — |
| `marca` | Marca | `texto` | No | No | — |
| `modelo` | Modelo | `texto` | No | No | — |
| `color` | Color | `texto` | No | No | — |
| `anio` | Año | `numero` | No | No | — |

### 11. `IMAGEN` — Imagen

Fotografía o captura de pantalla. Solo admite archivos adjuntos de tipo imagen.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `titulo` | Título | `texto` | Sí | Sí | — |
| `origen_url` | URL de origen | `url` | No | No | — |
| `descripcion` | Descripción | `texto_largo` | No | No | — |

### 12. `DOCUMENTO` — Documento

Documento digital PDF, Office o texto.

| Nombre del campo | Etiqueta | Tipo | Requerido | Principal | Opciones |
|---|---|---|:---:|:---:|---|
| `titulo` | Título | `texto` | Sí | Sí | — |
| `tipo_documento` | Tipo de documento | `texto` | No | No | — |
| `descripcion` | Descripción | `texto_largo` | No | No | — |

## 4. Integración con las plantillas del Equipo 5 (RF-04.08)

Las siete plantillas E5 proyectan nueve claves E4 al desdoblar `cuenta` y `dominio_ip`; las otras tres son locales. Es una correspondencia de diseño, no evidencia de funcionamiento con API real. No duplicar la captura analítica de E5 ni crear tipos adicionales.

### 4.1 Correspondencia de tipos y valor principal

| Clave E4 | ID del JSON E5 revisado anteriormente | Campo origen | Campo canónico / valor principal |
|---|---|---|---|
| PERSONA | persona | nombre_completo | nombre_completo |
| ALIAS | cuenta | nombre_usuario + plataforma | usuario; plataforma:usuario si se conoce |
| CORREO | correo | direccion | correo |
| TELEFONO | telefono | numero | numero |
| DOMINIO | dominio_ip | valor; Dominio/Subdominio | dominio |
| IP | dominio_ip | valor; IPv4/IPv6 | direccion_ip |
| PERFIL_RED_SOCIAL | cuenta | url_perfil | url_perfil |
| UBICACION | ubicacion | nombre_lugar | descripcion |
| ORGANIZACION | organizacion | nombre | nombre |
| VEHICULO | Sin equivalente | — | placa |
| IMAGEN | Sin equivalente | — | titulo; archivo obligatorio |
| DOCUMENTO | Sin equivalente | — | titulo; archivo obligatorio |

La identidad del tipo externo debe ser explícita (`tipo_entidad`, o `clave_tipo` si la interfaz definitiva lo admite), no inferirse del ID. Validar la proyección contra la clave solicitada; no exigir igualdad literal. `cuenta` puede proyectarse a ALIAS/PERFIL_RED_SOCIAL y `dominio_ip` a DOMINIO/IP. Validar subtipo y valor en alta y consulta histórica. No cambiar la clave E4 durante la edición. Los IDs de JSON históricos no garantizan identidad de API definitiva.

El principal se determina por clave, no por posición, primer campo obligatorio ni campo institucional. El backend deriva `valor_principal` (máx. 500, rechazar exceso sin truncar). ALIAS traduce `nombre_usuario` a `usuario`; con plataforma conocida, el valor principal se compone como `Instagram:@usuario_demo`, sin plataforma se conserva usuario. No exigir URL ni inventar plataforma. No recodificar históricos. Normalización de espacios y variantes por probar.

PERFIL_RED_SOCIAL conserva `url_perfil` como principal, traduce plataforma a red_social y nombre_usuario a usuario cuando corresponda. `X (Twitter)` → `X` acordado; no forzar usuario obligatorio por compartir plantilla cuenta. Plataformas adicionales no se convierten automáticamente a Otra. DOMINIO/IP traducen valor y validan coherencia del subtipo Dominio/Subdominio o IPv4/IPv6; no inferir datos ausentes ni aceptar una IP como dominio.

### 4.2 Transformación de definiciones de campo

| E5 | E4 | Regla / estado |
|---|---|---|
| id, tipo_entidad, version, activa | identidad y clave_tipo | Identidad explícita, versión entera positiva, proyección compatible; alta vigente activa; histórico exacto puede estar inactivo. |
| nombre, etiqueta | nombre, etiqueta | Preservar etiqueta; traducir nombre solo por equivalencia explícita; detectar colisiones. |
| tipo_dato | tipo | lista → seleccion; otros tipos por equivalencias verificadas. No degradar desconocidos a texto. |
| obligatorio | requerido | Conservar exigencias aplicables y locales; no trasladar las de otra proyección o contexto. |
| opciones | opciones, opciones_detalle | Arreglo de valores canónicos y pares valor/etiqueta; validar valor, no etiqueta; adaptar cadenas y objetos; no inventar equivalencias. |
| multiple | multiple | Booleano; true requiere arreglo y validación elemento a elemento; preservar escalares históricos. Selección múltiple canónica tipo seleccion, multiple true; seleccion_multiple solo compatibilidad transitoria, no enum contractual nuevo. |
| — | principal | Determinado por 4.1. |
| vinculo, plantilla_destino | referencia | No convertir en texto libre ni generar relaciones automáticamente; validar identidad, permiso, destino y caso mediante operaciones acordadas; representación pendiente. |
| evidencia | referencia | No equivale a archivo ni duplica custodia; validar ID, caso, permiso y estado; E5 referencia id_evidencia; mecanismo final pendiente. |
| solo_lectura, fuente, oculto | restricciones/metadatos | Resolver contexto conforme a 4.3; preservar históricos protegidos; ocultar no autoriza. |
| validacion | restricción | Regex o null; reglas revisadas, acotadas y compatibles; no ejecutar expresiones arbitrarias. |
| ayuda, seccion, orden | presentación | Conservar metadatos aplicables; orden no cambia principal. |

Ejemplo de normalización propuesta (no cambia la semilla):

```json
{"nombre":"tipo_linea","etiqueta":"Tipo de línea","tipo":"seleccion","requerido":false,"principal":false,"multiple":false,"opciones":["MOVIL","FIJO","VOIP"],"opciones_detalle":[{"valor":"MOVIL","etiqueta":"Móvil"},{"valor":"FIJO","etiqueta":"Fijo"},{"valor":"VOIP","etiqueta":"VoIP"}]}
```

Desconocido no se elimina de la definición original externa ni se representa por un valor inventado; su representación queda por homologar. Una definición incompatible no debe ofrecerse como E5 válida. `CampoPlantilla` de OpenAPI v1.4.0 conserva once tipos de campo; referencias externas requieren acuerdo de representación, no ampliación unilateral del enum.

### 4.3 Separación de datos y campos institucionales

Los siete JSON inspeccionados en v0.4 incluyen id_caso, numero_caso, id_capturista, fecha_captura y nivel_confianza obligatorios, además de otros datos de expediente. La proyección debe evitar exigir al cliente campos ocultos o administrados por servidor. Acuerdo funcional Arturo/Moisés: los tres primeros se obtienen del contexto confiable y no se persisten como atributos ordinarios. Si se omiten, se acepta; si llegan coincidentes, se descartan; si difieren, 422. En PUT, id_capturista corresponde al autor original de la evidencia, no al editor.

| Grupo | Fuente y tratamiento |
|---|---|
| id_caso | Ruta y expediente autorizado (acordado). |
| numero_caso | E3, consulta autorizada (acordado). |
| id_capturista | JWT/identidad autenticada al alta, autor original al editar (acordado). |
| titulo_caso, categoria_delito, prioridad_caso, estatus_caso | Contexto E3; clasificación adicional pendiente, no exigirlos por defecto ni duplicarlos. |
| fecha_captura | Fecha del sistema; distinta de fecha_obtencion; clasificación/proyección pendiente. |
| fuente, herramienta, fecha_obtencion, notas | Metadatos E4, fuera de atributos; no sustituir ni duplicar automáticamente. |
| nivel_confianza, fuentes, herramientas_usadas y otros analíticos | Captura analítica E5; no imponer obligatoriedad por defecto; atributos adicionales requieren acuerdo. |
| vinculo, evidencia_relacionada, fotografia | Referencias; no generar adjunto ni relación automáticamente. |
| id, version, plantilla_slug | Identidad de definición, independiente de evidencias.version; administrada por backend. |
| rfc, curp, otros excluidos | No incorporar automáticamente. |

Cualquier snapshot adicional requiere justificar fuente, protección, versionamiento y necesidad. Los históricos intactos se conservan. La clasificación de los campos adicionales no se da por aprobada por aparecer en código candidato.

### 4.4 Equivalencias acordadas y transformaciones por revisar

| E5 | E4 / tratamiento | Estado |
|---|---|---|
| cuenta.nombre_usuario | usuario | Correspondencia funcional; homologación |
| cuenta.plataforma | plataforma / red_social | Proyección pendiente de verificación |
| X (Twitter) | X | Equivalencia acordada |
| WhatsApp, GitHub, Reddit, Discord | Sin opción local equivalente | Representación pendiente; no perder origen |
| correo.direccion | correo | Correspondencia funcional |
| correo.valido Sí / No / No verificado | true / false / ausente | Transformación por verificar; desconocido no es false |
| telefono.operador | compania | Propuesta por verificar |
| Móvil / Fijo / VoIP | MOVIL / FIJO / VOIP | Equivalencias acordadas |
| Desconocido | Sin valor canónico local | Representación pendiente |
| persona.alias multiple | Arreglo de textos; histórico escalar intacto | Cardinalidad acordada; prueba pendiente |
| dominio_ip.valor + tipo | dominio / direccion_ip | Validación pendiente |
| dominio_ip.registros_dns | No equiparar automáticamente a servidores_dns | Semántica pendiente |
| ubicacion.nombre_lugar | descripcion | Correspondencia funcional |
| ubicacion.direccion texto_largo | direccion texto local | Longitud por homologar, sin truncar |
| organizacion.sitio_web vinculo | URL solo si se resuelve y valida | No convertir ID en URL |

No alterar la migración aprobada. Si una ampliación persistente resulta necesaria, coordinar nueva migración con E1.

### 4.5 Interfaz de recuperación acordada con E5

| Método/ruta E5 | Entrada | Respuesta declarada |
|---|---|---|
| GET /api/v1/plantillas | JWT, filtros tipo_entidad y activa opcionales | {total,data:[{id,nombre,tipo_entidad,version,activa}]} |
| GET /api/v1/plantillas/{id} | JWT, ID real | Definición vigente con campos[] |
| GET /api/v1/plantillas/{id}/versiones/{version} | JWT, ID y versión exactos | Definición histórica con campos[]; 404 si no existe |

Las modificaciones crean nuevas versiones, conservando anteriores. ID real, versión positiva entera; tipo exacto de ID, nulabilidad y modelos pendientes del YAML definitivo. OpenAPI E4 v1.4.0 acepta ID entero o cadena no vacía como contrato interno en homologación. E5 declaró errores 401/404 {error,codigo}; E4 conserva detail. Reenviar JWT exclusivamente a servicio configurado confiable; no compartir secreto de firma. Propagar 401/403 sin fallback. Ante ausencia, incompatibilidad o indisponibilidad antes de selección, ofrecer local explícito a usuario autorizado; después de selección E5 no sustituir silenciosamente. Histórico exacto no se reemplaza por vigente o local. Filtrar inactivos para alta, no invalidar históricos solo por inactividad.

La evidencia histórica del central b9e0dc7 en v0.4 describe siete JSON activos versión 1 y rutas antiguas `/api/v1/capturista/plantillas`, `/capturista/capturas`, `/capturista/exportar`. Esa inspección no acredita las tres rutas acordadas. Esta revisión no vuelve a inspeccionar el central ni acredita recepción de YAML/API definitiva. No duplicar rutas E5 en contrato E4.

### 4.6 Referencias, versionamiento y persistencia

| Origen | Alta | Consulta | Persistencia objetivo | Edición |
|---|---|---|---|---|
| EQUIPO_5 | Sí, id/version reales | Sí | _plantilla={origen,id,version} | Definición histórica exacta y compatible |
| CATALOGO_LOCAL | Sí, solo origen | Sí | _plantilla={origen:CATALOGO_LOCAL} | Definición local aplicable |
| SIN_REFERENCIA | No | Sí | Ausencia histórica de _plantilla; no añadir retroactivamente | Local aplicable si preservación segura |

SIN_REFERENCIA es acuerdo funcional confirmado por Arturo y Moi, no prueba de implementación. La referencia dañada no se considera local ni SIN_REFERENCIA. Contrato v1.4.0 propone null en la propiedad de referencia y bloqueo de edición; representación de error por homologar. `_plantilla` se reserva al backend en `evidencias.atributos`, sin nueva columna; el cliente no administra el bloque. Versión E5 y evidencias.version son independientes. No cambiar procedencia durante PUT ni migrar históricos sin operación acordada y custodia.

#### 4.6.1 Catálogo y alta

GET /tipos-entidad devuelve origen_plantilla y referencia_plantilla coherentes con campos ofrecidos. plantilla_id/version_plantilla son compatibilidad transitoria obsoleta (local null, externa coincide con referencia). No inferir ni inventar referencias. Bloquear alta externa incompleta.

```json
{"origen":"EQUIPO_5","id":"telefono","version":1}
```

```json
{"origen":"CATALOGO_LOCAL"}
```

Los ejemplos representan estructuras, no IDs garantizados. POST /casos/{id_caso}/evidencias usa referencia_plantilla, tipo, atributos y metadatos. Validar identidad, vigencia, proyección y permisos en servidor; local no admite id/version; SIN_REFERENCIA no se admite en alta. Camino antiguo sin referencia/plantilla_id debe aplicar equivalentes controles o retirarse por acuerdo. Selección local explícita no cambia a externa al guardar.

| Situación | Respuesta objetivo E4 |
|---|---|
| Referencia inválida/incompleta o tipo incompatible | 422 |
| Versión seleccionada no vigente | 409, detail.codigo PLANTILLA_VERSION_CONFLICTO, mensaje; version_vigente cuando disponible |
| Definición externa seleccionada no disponible/incompleta | 503, detail.codigo PLANTILLA_NO_DISPONIBLE y mensaje |
| Rechazo autorización E5 | 401/403 sin respaldo silencioso |

No inferir versión, identidad o tipo; no ofrecer recarga ante todo 409.

#### 4.6.2 Consulta y edición histórica

GET /evidencias/{id_evidencia} conserva detalle y añade referencia_plantilla, definicion_plantilla, edicion_habilitada y error_plantilla_historica. Definición E5 contiene origen, id/version exactos, clave_tipo y campos proyectados no vacíos. Definición local contiene origen CATALOGO_LOCAL, id/version null, clave_tipo y campos aplicables. Para SIN_REFERENCIA se conserva ese origen aun cuando la definición aplicable sea local.

Ejemplo ilustrativo de definición local para ALIAS (dos campos base):

```json
{"referencia_plantilla":{"origen":"CATALOGO_LOCAL"},"definicion_plantilla":{"origen":"CATALOGO_LOCAL","id":null,"version":null,"clave_tipo":"ALIAS","campos":[{"nombre":"usuario","etiqueta":"Nombre de usuario","tipo":"texto","requerido":true,"principal":true},{"nombre":"plataforma","etiqueta":"Plataforma","tipo":"texto","requerido":false}]},"edicion_habilitada":true,"error_plantilla_historica":null}
```

Si definición histórica exacta no se recupera por ausencia, incompatibilidad o indisponibilidad: lectura autorizada se conserva, definicion_plantilla null, edicion_habilitada false, mensaje en error_plantilla_historica; PUT 409 PLANTILLA_HISTORICA_NO_DISPONIBLE. Rechazos 401/403 se propagan. Bloquear edición de datos, no todas las operaciones del expediente; cada operación mantiene permisos propios. No confundir con baja o caso cerrado.

En PUT, atributos es opcional y omisión conserva íntegramente el objeto; incluso edición de metadatos está sujeta al bloqueo histórico. Cambios dinámicos preservan históricos intactos y atributos fuera de definición; rechazar nuevos desconocidos y cambios de solo lectura. Respetar eliminación explícita de opcionales editables según contrato de formulario completo, no borrar protegidos u omitidos por UI. No normalizar históricos intactos; comparar tipos estrictamente (booleano no equivale a número). Rechazar cambios externos de _plantilla, truncamiento o migración silenciosa. Modificaciones válidas incrementan versión de evidencia y generan custodia; rechazos no cambian persistencia ni versión. Validar en servidor, no solamente frontend.

## 5. Reglas de validación y seguridad

- Mantener doce claves activas; validar atributos contra definición proyectada, salvo preservación controlada de históricos intactos. Rechazar campos nuevos desconocidos y obligatorios vacíos. Principal derivado en servidor.
- Validar correo, teléfono, dominio, IPv4/IPv6, URL HTTP(S), fecha, número, booleano y selección; arreglos por elemento. Límites de referencia texto/texto_largo 500/5000, presentes en el validador activo; no truncar principal ni históricos, homologar aplicación íntegra con OpenAPI. El validador activo todavía convierte tipos implícitamente, acepta prefijos de fecha y usa un principal de respaldo; no acreditar validación estricta completa (A32).
- Conservar metadatos de sección 1. IMAGEN/DOCUMENTO requieren archivo admitido y SHA-256 para completitud; se distingue pendiente de archivo. IMAGEN solo imágenes. No crear archivos desde referencias E5. Robustez de carga, versión, compensación, concurrencia e integridad pendientes A24–A26/A33.
- Escritura ADMINISTRADOR o CAPTURISTA con asignación CAPTURISTA activa y caso ABIERTO/EN INVESTIGACION. INVESTIGADOR contextual del rol general CAPTURISTA: lectura, custodia, verificación y descarga autorizadas, sin escritura. EN PAUSA/CERRADO solo lectura. CONSULTOR sin consumo directo E4. Permisos sensibles deben probarse.
- Autenticación compartida app.auth_jwt; credencial inválida/ausente 401, permiso insuficiente 403. Verificar identidad, rol vigente, asignación y revocación institucional. Modo desarrollo controlado; JWT_AUTH_ENABLED=true institucional; no compartir secreto ni confiar en identidad arbitraria.
- EVIDENCIAS_DELEGACION_HABILITADA=false. Autenticar primero: 401 para JWT ausente/inválido incluso con X-API-Key; con JWT válido, clave presente (incluso vacía) o JWT delegado sin clave: 403. E9/E10 delegación fuera de entrega; conservar contrato anterior como antecedente, no autorizar por API Key. E9 SQL directo bajo su responsabilidad. Resumen E3 humano autorizado permanece en alcance. incluir_contenido es criterio de consulta humana autorizada (false resumen, true atributos/notas, sin binarios), implementación pendiente de acreditar.
- Auditoría/custodia según operaciones, orden de retorno objetivo por id_movimiento ascendente; UI puede invertirlo. Proteger metadatos internos, rutas privadas y secretos; usar datos ficticios. La versión de definición no es la versión de evidencia.

## 6. Criterios de aceptación de la adecuación

Se conservan CAT-01 a CAT-18 como identificadores de diseño, no resultados. CAT-08 se ajusta a la desactivación de delegación, conservando su variante positiva previa como futuro. No se crean requisitos funcionales independientes.

| ID | Verificación prevista |
|---|---|
| CAT-01 | 12 claves y 44 campos coinciden con SQL; principales y archivos obligatorios intactos. |
| CAT-02 | Siete plantillas proyectadas a nueve claves; tres locales; probar ambas proyecciones cuenta/dominio_ip. |
| CAT-03 | Principal por clave; ALIAS con/sin plataforma; DOMINIO/IP subtipo y valor coherentes. |
| CAT-04 | Arreglos por elemento; referencias distintas de escalares/archivos; preservar escalar histórico. |
| CAT-05 | Local explícito ante ausencia/incompatibilidad/caída antes de selección; no sustitución silenciosa después. |
| CAT-06 | Rechazar datos inválidos, nuevos campos no autorizados, escrituras sin permiso o caso solo lectura. |
| CAT-07 | IMAGEN/DOCUMENTO no completos sin archivo admitido y hash. |
| CAT-08 | Rechazar delegación E9/E10, incluso con incluir_contenido; 401 precede a 403; verificar consulta humana autorizada. Variante positiva anterior E9 se conserva como trabajo futuro. |
| CAT-09 | Listado, detalle e histórico E5 por JWT; filtros y activa; propagar 401/403; distinguir caída; prueba real condicionada a API/YAML. |
| CAT-10 | Opciones valor/etiqueta, equivalencias, tipo_dato, obligatorio, multiple y metadatos; regex compatible; protección contexto/solo lectura. |
| CAT-11 | Alta ID/version reales independientes de versión evidencia; 422/409/503 según causa; cliente no modifica _plantilla. |
| CAT-12 | Histórico exacto; ausencia/incompatibilidad bloquea PUT 409 y conserva lectura autorizada sin sustitución. |
| CAT-13 | Local sin ID/version ficticios; alta local rechaza ID/version; SIN_REFERENCIA solo consulta, dañada no se reclasifica. |
| CAT-14 | PUT sin atributos preserva; con cambios conserva históricos y rechaza nuevos desconocidos/cambios protegidos. |
| CAT-15 | Tres campos institucionales acordados resueltos desde ruta/E3/JWT o autor original; omitir/descartar coincidentes, 422 discrepantes; otros pendientes de clasificación; principal correcto. |
| CAT-16 | Definición vigente incompleta/inactiva/incompatible no se ofrece; camino antiguo con controles; histórico inactivo válido no se confunde con vigente. |
| CAT-17 | UI distingue detail.codigo, recarga solo conflicto de versión, bloquea referencia externa incompleta. |
| CAT-18 | Rechazos no alteran persistencia/versión/custodia; cambios válidos conservan referencia y generan trazabilidad. |

### 6.1 Estado comprobado y pendientes de prueba

| Elemento | Evidencia y estado al corte |
|---|---|
| Catálogo SQL | Migración blob 318cf28; inspección estática de las 12 filas, 44 campos, 12 principales, 13 requeridos y 2 tipos con archivo obligatorio. |
| Rutas activas | routers/casos_asignados.py y routers/evidencias.py importan evidencias_plantillas; no el adaptador avanzado plantillas.py. |
| A28 | evidencias_plantillas.py blob d793255: GET simplificado sin JWT, caché global 300 s, espera clave_tipo/campos, fallback silencioso, no histórico ni referencia. Pendiente. |
| A29 | Esquemas de referencia deben homologarse con v1.4.0; no se acredita implementación por la existencia del contrato. |
| A30 | evidencias_serializacion.py blob f9bdb4c: devuelve atributos directos y no referencia/definición histórica ni bandera de edición. Pendiente. |
| A32 | evidencias_validacion.py blob 380097b: límites 500/5000 rechazan exceso del texto limpiado; dominio y otros formatos validados; convierte tipos, fecha [:10], principal de respaldo y [:500], sin tratamiento completo de multiple ni protección histórica. Parcial. |
| Código avanzado disponible | services/plantillas.py blob fa800b3, services/serializacion.py blob 20da80c y services/validacion.py blob ae20e0c: conservar como material de recuperación selectiva; su presencia no demuestra ejecución en routers activos ni conformidad. |
| Frontend | FormularioEvidencia.jsx contempla referencias, histórico y códigos de error según revisión previa; depende de respuestas del backend. Sin prueba nueva en navegador. |
| Pruebas reportadas por Juanfra | PostgreSQL E4 162 aprobadas, 1 fallida; SQLite E4 150 aprobadas, 1 fallida, 12 omitidas; contrato v1.3.1 falla por ausencia de referencia_plantilla en /tipos-entidad; comprobaciones posteriores de esa función no se acreditan. No atribuir esos resultados al corte actual ni a v1.4.0. |
| API E5 real | No acreditada; contrato YAML, recuperación real, proyección, preservación y autorización por homologar. |

La línea base del plan v0.4 conserva 112 escenarios (66 PU, 23 PI y 23 PA). Relacionar CAT-01–18 con el plan en T18; no inferir cobertura de todos los criterios de un total de pruebas automatizadas. Esta actualización no ejecuta pruebas.

## 7. Control de versión y referencias

- v0.1: catálogo base de 12 tipos.
- v0.2: contraste SQL y correspondencias, autorización y criterios previstos.
- v0.3: confirmaciones E3/E5/E7, interfaz declarada, equivalencias y versiones, CAT-09 a CAT-12; conserva CAT-01 a CAT-08.
- v0.4: conserva las 12 claves y 44 campos; proyecciones, contexto institucional, referencias, preservación y CAT-13 a CAT-18.
- v0.5: conserva catálogo y criterios; incorpora alcance final, acuerdo de tres campos y SIN_REFERENCIA, desactivación de delegación, contrato v1.4.0, contraste de imports activos y limitaciones. Reorganización editorial de las reglas v0.4, no modificación de SQL ni ampliación unilateral del alcance.

Referencias dentro del repositorio exclusivo (ubicación prevista: docs/02_requerimientos/):

- [Migración SQL aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql), blob `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Catálogo v0.4 histórico](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4c2d90d2664b97ef44fbba8c70a32b4b5fa6c473/docs/02_requerimientos/catalogo_de_tipos_de_entidades.md).
- [Alcance final](../01_alcance/01_Alcance_y_Delimitacion.md), [requisitos v0.5](06_Requerimientos_e_Historias_de_Usuario.md), [minuta T02](../07_gestion/Minuta_de_dudas_y_decisiones_T02_v0.5.md).
- [Minuta v0.4](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx), [matriz v0.4](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx): referencias históricas; no reabiertas en esta revisión.
- [OpenAPI v1.4.0 objetivo](../04_integracion/openapi_eq04_v1.4.0.json), [contrato anterior probado](../04_integracion/openapi_eq04.json), [plan v0.4](../05_pruebas/plan_de_pruebas.md).
- [Router catálogo](../../backend/app/routers/casos_asignados.py), [router evidencia](../../backend/app/routers/evidencias.py), [adaptador activo](../../backend/app/services/evidencias_plantillas.py), [validador activo](../../backend/app/services/evidencias_validacion.py), [serializador activo](../../backend/app/services/evidencias_serializacion.py), [adaptador avanzado disponible](../../backend/app/services/plantillas.py).
- Antecedentes E5 citados en v0.4: [siete JSON](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json), [documento de integración](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/referencias/INTEGRACION_EQ04_EQ05.md), [snapshot OpenAPI E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/referencias/openapi_capturista.json). No constituyen verificación nueva del central.

**Pendientes:** homologar API/YAML E5 y equivalencias; implementar referencias, proyección y preservación en rutas activas; cerrar validación estricta y seguridad institucional; actualizar trazabilidad T18; verificar pruebas reales y en navegador. Mantener las versiones históricas y someter la propuesta a revisión conjunta. No se modificó código ni migración ni se ejecutaron pruebas.
