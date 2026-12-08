# Contrato OpenAPI consolidado E4 — v1.3.1

**Fecha:** 7 de diciembre de 2026. **Responsable:** Héctor Josué Gómez Salazar — Tarea 13. **Estado:** contrato de implementación, pendiente de pruebas y revisión grupal. No sustituye el OpenAPI generado por FastAPI en el backend central.

## Base y alcance

Se compararon los contratos individual (blob `4a8898c53ade4bd29fdd5da7ddbea9509cde92ee`) y grupal (`9a4cbdaa816ea67e6005bfb9435dc39f2a087d89`); coinciden en sus 19 rutas y 21 operaciones, incluida /health de E1. El individual fue la base por sus esquemas y respuestas más detallados. Se conservan los operationId y métodos. La v1.2.0 parte directamente de v1.1.0 (blob 3acaad1c870bdb8e52cb9587795869e9d632c4b4), incorpora acuerdos E3/E5/E7, revisión estática E8 y extensiones candidatas de esquemas. Conserva 19 rutas, 21 operaciones y sus operationId; no añade rutas ni tablas. La v1.3.0 parte de v1.2.0 (blob `341d2259d56f83f358b02c08dcc2a68d619cd882`), incorpora modelo/requerimientos/catálogo v0.4 y auditoría Arturo–Moi `4e61b4a`. Conserva 19 rutas, 21 operaciones y todos los operationId. Las extensiones condicionadas o pendientes requieren homologación; el contrato no certifica implementación.

[Contrato JSON](openapi_eq04.json) · [Catálogo v0.4](../02_requerimientos/catalogo_de_tipos_de_entidades.md) · [Requerimientos v0.4](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md) · [Modelo v0.4](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md) · [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.3.docx) · [Minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx).

## Matriz de autorización prevista

| Operación | ADMINISTRADOR | CAPTURISTA asignado como CAPTURISTA | CAPTURISTA asignado solo como INVESTIGADOR | CONSULTOR | E9 |
| --- | --- | --- | --- | --- | --- | --- |
| Catálogos | Sí | Sí | Sí | No (acuerdo E7) | No requerido |
| Casos asignados / lista / detalle / grafo / resumen | Global | Caso asignado | Lectura del caso asignado | No (acuerdo E7) | Solo lista/detalle con JWT + clave y permisos del usuario |
| Archivos: verificación/descarga; custodia | Global | Caso asignado | Sí, caso asignado activo (acuerdo E3) | No (acuerdo E7) | No; solo lista/detalle |
| Altas, ediciones, bajas, archivos (carga), relaciones y etiquetas | Global en estatus de escritura | Caso asignado, estatus de escritura | No | No | No |
| Estadísticas | Global (criterio interno v0.4) | No | No | No por defecto | No |

En todas las filas, un rol contextual no eleva el rol general; EN PAUSA y CERRADO son de solo lectura, incluso para ADMINISTRADOR. CAPTURISTA sin asignación activa no tiene acceso al caso. La lectura sensible autorizada registra auditoría/custodia sin modificar evidencia: consulta de custodia en bitácora común; verificación/descarga mediante acciones existentes y auditoría según resultado. Los permisos INVESTIGADOR aplican a rol general CAPTURISTA con asignación activa; no elevan CONSULTOR. Denegar CONSULTOR directo incluso con asignación contextual. Catálogos sin id_caso no autorizan consultar expedientes.

## Autenticación

E1 publicó `obtener_usuario_actual`, `validar_jwt`, `requerir_api_key` en [auth_jwt.py](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py). Reutilizar dependencias centrales, no decodificar JWT ni validar claves por duplicado en E4. En la solución definitiva E2, el rol se consulta en BD; no depender del claim rol. X-Dev-User-Id y X-Dev-Rol son simulaciones locales con JWT_AUTH_ENABLED=false; no figuran como credenciales del contrato final. No usar administrador por defecto en integración final.

Para lista y detalle, OpenAPI expresa dos modos: BearerAuth para cliente humano; BearerAuth y ServiceApiKey juntos para E9. Una alternativa con ambas claves en el mismo objeto significa AND. No se incluye una alternativa de API Key sola. La presencia de X-API-Key obliga a verificarla; si es inválida no se acepta el JWT como respaldo. La clave no sustituye las asignaciones ni amplía el acceso.

**Decisión propuesta para cerrar parte del riesgo:** incluir_contenido=true exige ambas credenciales, ya que el frontend dispone del detalle individual y E9 solicitó este parámetro. Requiere confirmación al integrar. Para el detalle compartido y llamadas de lista sin el parámetro, un JWT humano y una llamada E9 que omite X-API-Key pueden ser indistinguibles; OpenAPI por sí solo no resuelve esa condición. E9 debe enviar las dos credenciales y E2/E9 deberán concretar identificación confiable de llamadas delegadas (p. ej. contexto de token/gateway) si se requiere rechazar una omisión indistinguible del acceso humano. No declarar esa garantía implementada. Las credenciales delegadas no se admiten para escrituras.

E10: reutiliza el resumen E3 con JWT delegado institucional y API Key exclusiva `evidencias:resumen`, vínculo vigente, rol/usuario vigentes, revocación y permiso de caso. La emisión/intercambio e identificación de delegación están pendientes E1/E2/E10. La alternativa objetivo figura en `x-acceso-delegado-condicionado`, NO en security operativo: no habilitar antes de acuerdo y prueba. No intercambiar alcances E9/E10 ni aceptar clave sola, ID arbitrario o token delegado en otras rutas.

## Consumo intermodular

- E3: GET /api/v1/capturista/casos/{id_caso}/resumen, leer data; total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad, además de id_caso.
- E5: catálogo v0.4; consulta de listado/detalle/histórico mediante JWT; equivalencias, ALIAS con/sin plataforma y cardinalidad acordados; conservar id/version efectivos de plantilla. Captura analítica referencia id_evidencia sin duplicar archivos ni custodia. Ver sección específica.
- E7: acuerdo mutuo de no consumo directo E4 esta fase. CONSULTOR usa vistas y /api/v1/consultor/* propios de E7; no habilitar rutas/credenciales E4 ni ampliar permisos por rol contextual.
- E8: consulta directa de tablas activas; /estadisticas permanece como interfaz propia, no como dependencia E8. PR #22 revisión b9ebd471 comprobó consulta directa de evidencias, tipos y adjuntos activos; archivos_sha256 cuenta registros, no verificaciones físicas. Su agrupación por autor de evidencia difiere del indicador propio E4 por usuario de carga. No afirmar fusión ni prueba integrada.
- E9: GET /casos/{id_caso}/evidencias?incluir_contenido=true y GET /evidencias/{id_evidencia}, bajo prefijo /api/v1/capturista; JWT y X-API-Key evidencias:leer. No hay procesos autónomos ni endpoint masivo adicional.
- E10: resumen funcional acordado, seguridad condicionada; simulación no acredita integración. Equipos 6 y 11 sin integración directa acordada.

## Integración de plantillas E5 (acuerdos del 6–7 de diciembre)

| Operación de E5 (externa a E4) | Contrato declarado por E5 |
| --- | --- |
| GET /api/v1/plantillas | JWT; filtros opcionales tipo_entidad y activa; {total,data:[{id,nombre,tipo_entidad,version,activa}]} |
| GET /api/v1/plantillas/{id} | JWT; detalle vigente con campos[] |
| GET /api/v1/plantillas/{id}/versiones/{version} | JWT; histórico exacto inmutable; 404 si no existe |

E5 declara 401/404 ErrorResponse {error,codigo}, campos nombre, etiqueta, tipo_dato, obligatorio, multiple, opciones, validacion, plantilla_destino, solo_lectura, fuente, oculto, ayuda, seccion y orden. tipo_dato: texto, texto_largo, numero, fecha, correo, telefono, url, ip, lista, vinculo, evidencia. opciones es arreglo de {valor,etiqueta} para lista y null en los demás. multiple=true exige arreglo. Traducir lista a seleccion, conservar equivalencias, separar contexto y referencias. No reenviar JWT a un servicio no confiable; errores de E5 no conceden autorización E4. El YAML v1.0.0 fue reportado validado y probado por E5 con Prism (mock sin /api/v1), pero aún no se recibió/revisó aquí. PR #14 bd6778e revisado antes del nuevo contrato no contenía dichas dos rutas; no afirmar implementación disponible. No agregar rutas externas a paths de E4.

**Requisito acordado:** guardar identificador y versión efectiva de plantilla E5; distinguir catálogo local e históricos sin referencia. No confundir con version de evidencia ni sobrescribir registros históricos.

**Contrato objetivo v1.3.0 (homologación pendiente):**

- `CampoPlantilla`: normalizar lista a seleccion, multiple por elemento, opciones canónicas y opciones_detalle; conservar metadatos compatibles. No convertir tipos desconocidos automáticamente a texto. Vínculo/evidencia y validación externa requieren homologación. Proyectar siete plantillas a nueve claves E4 (cuenta y dominio_ip con dos proyecciones cada una), principal semántico por catálogo, sin inferir ID ni tipo.
- `ReferenciaPlantilla` (alta): EQUIPO_5 con ID explícito real y versión entera positiva, o CATALOGO_LOCAL sin ID/version. ID entero/texto transitorio hasta YAML; candidato usa texto. `ReferenciaPlantillaConsulta` agrega SIN_REFERENCIA exclusivamente para ausencia de _plantilla, no nueva marca persistida. Referencia corrupta: se propone null y edición bloqueada con mensaje; no confundir con SIN_REFERENCIA ni inventar otro origen. Esta representación requiere homologación.
- `TipoEntidadCatalogo`: referencia coherente con origen, campos no vacíos, definición compatible, activa e identidad solicitada. Campos auxiliares plantilla_id/version_plantilla son transitorios y locales null. Alta sin referencia solo compatibilidad local comprobable; plantilla_id legado no sustituye referencia completa y no permite elegir E5 implícitamente.
- `DefinicionPlantilla`: origen, id, version, clave_tipo E4, campos no vacíos; local con id/version null. Consulta humana incluye referencia_plantilla, definicion_plantilla, edicion_habilitada y error_plantilla_historica. E5 histórica exacta ID/version/proyección; si falla, detalle autorizado con definición null, edición false y mensaje. No usar E5 vigente para históricos locales. El indicador no sustituye permisos/estatus. E9 solo contenido autorizado, sin definición de edición ni _plantilla interno; referencia explícita solo si autorizada/necesaria. Separación de respuesta humana/delegada en homologación.
- Alta: 422 referencia inválida/incompleta, SIN_REFERENCIA o proyección incompatible; 409 con detail.codigo=PLANTILLA_VERSION_CONFLICTO, mensaje y version_vigente cuando conocida; 503 PLANTILLA_NO_DISPONIBLE si E5 seleccionado no recuperable/incompleto. Nunca fallback silencioso de una selección E5, ni encubrir 401/403. Histórica válida puede estar inactiva.
- PUT: resolver histórica antes de modificar incluso notas; 409 PLANTILLA_HISTORICA_NO_DISPONIBLE si no compatible. Omitir atributos si no cambian; conservar históricos intactos/huérfanos, proteger ocultos/solo lectura, rechazar nuevos desconocidos y manipulación de _plantilla. Comparación estricta de tipo JSON; eliminación de opcionales editables según formulario completo en homologación. No modificar procedencia/tipo por edición ordinaria.
- Institucionales acordados id_caso, numero_caso, id_capturista: omisión aceptada; si enviados coinciden con ruta/caso/sesión en alta o evidencia/caso/autor original en edición, descartar sin nuevas copias; si difieren, 422. Edición conserva institucional histórico intacto (también si se envía valor actual coincidente). Actor de edición distinto del autor se registra en custodia. Clasificación de restantes y alias pendiente. No equiparar oculto/solo lectura con institucional.
- Persistencia candidata en evidencias.atributos JSONB reservado _plantilla; no columna nueva ni FK E5. M09 de matriz tiene errata cap_tipos_entidad.atributos; corregir posteriormente. Separar búsqueda/serialización/vistas E7/E9 y conservar referencia efectiva en ALTA/custodia. No backfill histórico.
- UI debe conservar detail.codigo/mensaje/version_vigente; solo conflicto de versión ofrece recarga. Otros 409 (baja, estatus, etc.) no son conflicto de plantilla. No guardar ante error ni generar custodia de éxito. 

## Ejemplos ficticios

Alta de correo (POST /api/v1/capturista/casos/1/evidencias; usuario autorizado, caso de escritura):

```json
{
  "clave_tipo": "CORREO",
  "atributos": {"correo": "contacto@ficticio.example"},
  "fuente": "Registro de prueba",
  "herramienta": "Revisión manual",
  "fecha_obtencion": "2026-12-05T12:00:00Z",
  "notas": "Ejemplo ficticio",
  "referencia_plantilla": {"origen": "CATALOGO_LOCAL"}
}
```

Consulta E9 (tokens de ejemplo, no credenciales reales):

```http
GET /api/v1/capturista/casos/1/evidencias?incluir_contenido=true&page=1&limit=20
Authorization: Bearer <JWT_USUARIO>
X-API-Key: <API_KEY_E9>
```

Respuesta vacía de resumen E3:

```json
{
  "ok": true,
  "data": {
    "id_caso": 1,
    "total_evidencias": 0,
    "total_archivos": 0,
    "total_relaciones": 0,
    "ultima_captura": null,
    "capturistas": [],
    "por_tipo_entidad": []
  },
  "mensaje": "Resumen obtenido"
}
```

Error de negocio: HTTP 403, `{"detail":"No tiene asignado este caso"}`. Error de validación HTTP 422: detail textual o arreglo estándar FastAPI con loc, msg, type. Descarga binaria no usa envoltorio.

Ejemplo de extensión candidata en formulario E5 (id/version ficticios, no garantizan tipos externos):

```json
{"origen_plantilla":"EQUIPO_5","referencia_plantilla":{"origen":"EQUIPO_5","id":"persona-demo","version":1}}
```

El cliente reenvía referencia_plantilla en alta según contrato objetivo, y el servidor comprobaría la definición efectiva. La referencia no sustituye id_tipo_entidad/clave_tipo ni acredita autorización. Captura local: {"origen":"CATALOGO_LOCAL"}. Hay implementación candidata parcial; falta homologación y pruebas.

## Adecuaciones pendientes y verificación

1. E1/E2: autenticación definitiva, revocación, roles vigentes, eventos de sesión y montaje único; identificación delegada E9 y política incluir_contenido=true; E10 condicionado. Mantener /health central y no duplicar rutas.
2. E5: recibir YAML/API real, cerrar siete proyecciones/nueve claves, equivalencias, campos institucionales restantes, identidad/vigencia en todos los caminos, principal semántico, referencias dañadas, local sin IDs ficticios y protección histórica. A01–A07 de auditoría 4e61b4a.
3. Moi: MO01–MO05 (detail estructurado, referencia de alta completa, identidad histórica estricta, fallback local seguro y contexto). No declarar compatibilidad por inspección.
4. Custodia: orden ascendente id_movimiento; versión inicial 1, incremento solo modificación/baja; carga, relaciones, etiquetas y lecturas registran versión vigente. Servicio único, transacción, rollback/compensación disco, actor real. Permisos INVESTIGADOR sensible y denegación CONSULTOR directa ya acordados. Visibilidad y colisión de etiquetas pendientes. Baja de relación activa con uno o ambos extremos inactivos aprobada por los cuatro integrantes, si pertenecen al mismo caso editable y el usuario humano tiene permiso de escritura; custodia de ambos extremos sin incrementar versión. Grafo solo activo.
5. Estadísticas E4 solo ADMINISTRADOR, actividad por fecha_registro/fecha_carga; búsqueda por fecha_obtencion, zona horaria e inclusividad pendientes. E8 SQL directo y conteos activos, sin confundir registros de hash con verificaciones.
6. Consolidar backend central, routers/ORM/seguridad, fixtures T24 coordinados con Juan, pruebas API/PostgreSQL/UI del mismo commit. No modificar SQL aprobado ni volúmenes compartidos.
7. Trazabilidad: CAT-01–CAT-18, HU-10 CA-01–CA-17, MD-01–MD-16, M01–M29; actualizar plan v0.4 después. E10 variante positiva condicionada; E7 consumo directo no aplica. Los resultados históricos de otros cortes no acreditan este contrato.

**Comprobación estática de esta actualización:** JSON parseado, 19 rutas, 21 operaciones y sus operationId idénticos a v1.2.0; 37 esquemas, 154 referencias locales resueltas, parámetros de ruta y esquemas de seguridad referenciados comprobados. No se ejecutó un validador OpenAPI externo, pytest, compilación frontend ni API real E5. Validación formal OpenAPI 3.1 y comparación con /openapi.json generado siguen pendientes.

[Contrato v1.3.0, commit cdeace9](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/cdeace92537d78938049ed34f43a89bf5b5e8099/docs/04_integracion/openapi_eq04.json) · [Auditoría base 4e61b4a](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e) · [Matriz v0.4](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx) · [Plan vigente v0.4](../05_pruebas/plan_de_pruebas.md).

No se modifica código fuente, migración SQL ni archivos de otros equipos.


## Revisión v1.3.1 (07/12/2026)

El commit 4b8f0a2 sincroniza la descripción de PATCH /relaciones/{id_relacion}/baja con el acuerdo H24-05. Se conservan rutas, métodos, operationId, parámetros, esquemas y seguridad; solo cambian info.version y esa descripción. No habilita E10 ni modifica SQL. La versión histórica v1.3.0 permanece en Git.

El commit db793cd añade backend/tests/capturista/test_contrato_openapi.py, que lee directamente este contrato oficial desde docs/04_integracion (sin copia JSON). Conserva comprobaciones de respuesta y encabezado documentado, exige códigos esperados, añade montaje único y baja histórica. Requiere incluir docs/04_integracion/openapi_eq04.json en el entorno central de pruebas y jsonschema. No se ha ejecutado pytest ni se ha validado formalmente el contrato OpenAPI 3.1 completo. La prueba de encabezado es documental, no verifica CORS ni descarga efectiva. Mantener copia y prueba antiguas hasta limpieza coordinada.


### Homologación de infraestructura J15 (T24 v0.9)

bdec9dc: la prueba contractual usa ruta_repo() de Juan para localizar el documento oficial desde host o /repo con UDINT_RAIZ_REPO; requiere la migración central en raíz. Se añaden comprobaciones de descarga binaria, hash real, rutas adicionales y exposición CORS mediante /health. Cinco funciones previstas, no ejecutadas. Solicitud de montaje de recursos de solo lectura enviada a E1 por Héctor; pendiente respuesta. No se modifica OpenAPI v1.3.1 ni SQL. La validación formal del documento sigue pendiente.
