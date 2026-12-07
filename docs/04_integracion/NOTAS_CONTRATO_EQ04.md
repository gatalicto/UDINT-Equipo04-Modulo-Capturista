# Contrato OpenAPI consolidado E4 — v1.2.0

**Fecha:** 6 de diciembre de 2026. **Responsable:** Héctor Josué Gómez Salazar — Tarea 13. **Estado:** contrato de implementación, pendiente de pruebas y revisión grupal. No sustituye el OpenAPI generado por FastAPI en el backend central.

## Base y alcance

Se compararon los contratos individual (blob `4a8898c53ade4bd29fdd5da7ddbea9509cde92ee`) y grupal (`9a4cbdaa816ea67e6005bfb9435dc39f2a087d89`); coinciden en sus 19 rutas y 21 operaciones, incluida /health de E1. El individual fue la base por sus esquemas y respuestas más detallados. Se conservan los operationId y métodos. La v1.2.0 parte directamente de v1.1.0 (blob 3acaad1c870bdb8e52cb9587795869e9d632c4b4), incorpora acuerdos E3/E5/E7, revisión estática E8 y extensiones candidatas de esquemas. Conserva 19 rutas, 21 operaciones y sus operationId; no añade rutas ni tablas. Las extensiones marcadas PROPUESTA_INTERNA_PENDIENTE requieren homologación y no equivalen a decisiones internas aprobadas.

[Contrato JSON](openapi_eq04.json) · [Catálogo v0.3](../02_requerimientos/catalogo_de_tipos_de_entidades.md) · [Requerimientos v0.3](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md) · [Modelo v0.3](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md) · [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.2.docx) · [Minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.3.docx).

## Matriz de autorización prevista

| Operación | ADMINISTRADOR | CAPTURISTA asignado como CAPTURISTA | CAPTURISTA asignado solo como INVESTIGADOR | CONSULTOR | E9 |
| --- | --- | --- | --- | --- | --- | --- |
| Catálogos | Sí | Sí | Sí | No (acuerdo E7) | No requerido |
| Casos asignados / lista / detalle / grafo / resumen | Global | Caso asignado | Lectura del caso asignado | No (acuerdo E7) | Solo lista/detalle con JWT + clave y permisos del usuario |
| Archivos: verificación/descarga; custodia | Global | Caso asignado | Sí, caso asignado activo (acuerdo E3) | No (acuerdo E7) | No; solo lista/detalle |
| Altas, ediciones, bajas, archivos (carga), relaciones y etiquetas | Global en estatus de escritura | Caso asignado, estatus de escritura | No | No | No |
| Estadísticas | Global (propuesta) | No por defecto | No | No por defecto | No |

En todas las filas, un rol contextual no eleva el rol general; EN PAUSA y CERRADO son de solo lectura, incluso para ADMINISTRADOR. CAPTURISTA sin asignación activa no tiene acceso al caso. La lectura sensible autorizada registra auditoría/custodia sin modificar evidencia: consulta de custodia en bitácora común; verificación/descarga mediante acciones existentes y auditoría según resultado. Los permisos INVESTIGADOR aplican a rol general CAPTURISTA con asignación activa; no elevan CONSULTOR. Denegar CONSULTOR directo incluso con asignación contextual. Catálogos sin id_caso no autorizan consultar expedientes.

## Autenticación

E1 publicó `obtener_usuario_actual`, `validar_jwt`, `requerir_api_key` en [auth_jwt.py](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py). Reutilizar dependencias centrales, no decodificar JWT ni validar claves por duplicado en E4. En la solución definitiva E2, el rol se consulta en BD; no depender del claim rol. X-Dev-User-Id y X-Dev-Rol son simulaciones locales con JWT_AUTH_ENABLED=false; no figuran como credenciales del contrato final. No usar administrador por defecto en integración final.

Para lista y detalle, OpenAPI expresa dos modos: BearerAuth para cliente humano; BearerAuth y ServiceApiKey juntos para E9. Una alternativa con ambas claves en el mismo objeto significa AND. No se incluye una alternativa de API Key sola. La presencia de X-API-Key obliga a verificarla; si es inválida no se acepta el JWT como respaldo. La clave no sustituye las asignaciones ni amplía el acceso.

**Decisión propuesta para cerrar parte del riesgo:** incluir_contenido=true exige ambas credenciales, ya que el frontend dispone del detalle individual y E9 solicitó este parámetro. Requiere confirmación al integrar. Para el detalle compartido y llamadas de lista sin el parámetro, un JWT humano y una llamada E9 que omite X-API-Key pueden ser indistinguibles; OpenAPI por sí solo no resuelve esa condición. E9 debe enviar las dos credenciales y E2/E9 deberán concretar identificación confiable de llamadas delegadas (p. ej. contexto de token/gateway) si se requiere rechazar una omisión indistinguible del acceso humano. No declarar esa garantía implementada. Las credenciales delegadas no se admiten para escrituras.

## Consumo intermodular

- E3: GET /api/v1/capturista/casos/{id_caso}/resumen, leer data; total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad, además de id_caso.
- E5: catálogo v0.3; consulta de listado/detalle mediante JWT; equivalencias, ALIAS con/sin plataforma y cardinalidad acordados; conservar id/version efectivos de plantilla. Captura analítica referencia id_evidencia sin duplicar archivos ni custodia. Ver sección específica.
- E7: acuerdo mutuo de no consumo directo E4 esta fase. CONSULTOR usa vistas y /api/v1/consultor/* propios de E7; no habilitar rutas/credenciales E4 ni ampliar permisos por rol contextual.
- E8: consulta directa de tablas activas; /estadisticas permanece como interfaz propia, no como dependencia E8. PR #22 revisión b9ebd471 comprobó consulta directa de evidencias, tipos y adjuntos activos; archivos_sha256 cuenta registros, no verificaciones físicas. Su agrupación por autor de evidencia difiere del indicador propio E4 por usuario de carga. No afirmar fusión ni prueba integrada.
- E9: GET /casos/{id_caso}/evidencias?incluir_contenido=true y GET /evidencias/{id_evidencia}, bajo prefijo /api/v1/capturista; JWT y X-API-Key evidencias:leer. No hay procesos autónomos ni endpoint masivo adicional.
- E10: integración de consumo pospuesta. Equipos 6 y 11 sin integración directa acordada.

## Integración de plantillas E5 (acuerdo del 6 de diciembre)

| Operación de E5 (externa a E4) | Contrato declarado por E5 |
| --- | --- |
| GET /api/v1/plantillas | JWT; filtros opcionales tipo_entidad y activa; {total,data:[{id,nombre,tipo_entidad,version,activa}]} |
| GET /api/v1/plantillas/{id} | JWT; detalle con campos[] |

E5 declara 401/404 ErrorResponse {error,codigo}, campos nombre, etiqueta, tipo_dato, obligatorio, multiple, opciones, validacion, plantilla_destino, solo_lectura, fuente, oculto, ayuda, seccion y orden. tipo_dato: texto, texto_largo, numero, fecha, correo, telefono, url, ip, lista, vinculo, evidencia. opciones es arreglo de {valor,etiqueta} para lista y null en los demás. multiple=true exige arreglo. Traducir lista a seleccion, conservar equivalencias, separar contexto y referencias. No reenviar JWT a un servicio no confiable; errores de E5 no conceden autorización E4. El YAML v1.0.0 fue reportado validado y probado por E5 con Prism (mock sin /api/v1), pero aún no se recibió/revisó aquí. PR #14 bd6778e revisado antes del nuevo contrato no contenía dichas dos rutas; no afirmar implementación disponible. No agregar rutas externas a paths de E4.

**Requisito acordado:** guardar identificador y versión efectiva de plantilla E5; distinguir catálogo local e históricos sin referencia. No confundir con version de evidencia ni sobrescribir registros históricos.

**Extensiones candidatas del contrato E4 (pendientes de Arturo/Moisés y YAML):**

- CampoPlantilla mantiene opciones como arreglo de textos canónicos para evitar romper consumidores v1.1.0; opciones_detalle agrega pares valor/etiqueta. Los tipos exactos externos y representación de valores originales se confirman con YAML y adaptador. Se agregan metadatos opcionales de presentación; fuente y plantilla_destino se interpretan internamente, sin exponer contexto o vínculos como atributos escalares.
- TipoEntidadCatalogo conserva origen_plantilla; referencia_plantilla opcional identifica la definición efectiva y debe coincidir con origen_plantilla.
- EvidenciaCrear admite la misma referencia candidata para verificar qué definición vio el usuario; si se elige E5, el backend exige referencia verificable y no confía en ella como metadato persistido. id/version admiten entero o texto no vacío provisionalmente, sin coerción. CATALOGO_LOCAL no inventa id/version E5.
- Propuesta de comportamiento: si cambia definición antes del guardado, 409 y recarga; solicitudes antiguas sin referencia solo se aceptan con captura local explícita/compatible, nunca sustituyendo silenciosamente E5. Esto requiere confirmar el protocolo con frontend/backend; no es garantía de compatibilidad para clientes antiguos que ya usen E5.
- Edición ordinaria preserva referencia y atributos históricos; no admitir modificación directa de referencia ni clave reservada. Si no se puede validar definición compatible, no editar; posible 409 pendiente de homologar. Acceso a versiones históricas y estrategia de edición humana aún pendientes; no exponer metadatos internos a E9 por defecto.
- Persistencia propuesta en atributos JSONB reservado (_plantilla), pendiente de Arturo; separar campos de negocio de metadatos, comprobar búsqueda, serialización, vistas/máscaras E7 y custodia. Alternativa de almacenamiento separado requeriría coordinación E1. El contrato candidato no obliga a una migración física ni decide el mecanismo histórico.

## Ejemplos ficticios

Alta de correo (POST /api/v1/capturista/casos/1/evidencias; usuario autorizado, caso de escritura):

```json
{
  "clave_tipo": "CORREO",
  "atributos": {"correo": "contacto@ficticio.example"},
  "fuente": "Registro de prueba",
  "herramienta": "Revisión manual",
  "fecha_obtencion": "2026-12-05T12:00:00Z",
  "notas": "Ejemplo ficticio"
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

El cliente reenviaría referencia_plantilla en alta, y el servidor comprobaría la definición efectiva. La referencia no sustituye id_tipo_entidad/clave_tipo ni acredita autorización. Captura local propuesta: {"origen":"CATALOGO_LOCAL"}. Los campos nuevos no están implementados.

## Adecuaciones pendientes

1. Conectar autenticación definitiva E2 y resolver identificación delegada; durante pruebas la interfaz E1 devuelve 403 para clave inválida/expirada/inactiva. E2 deberá homologar códigos definitivos; no asumir igualdad exacta.
2. Implementar ALIAS y equivalencias confirmadas, campos múltiples y rutas E5 declaradas; revisar YAML exacto, definición histórica, representación candidata y protocolo de cambio de versión. Aprobar persistencia con Arturo y homologar interfaz con Moisés. Confirmar política de visibilidad del catálogo global de etiquetas.
3. Implementar y probar los permisos ya acordados: INVESTIGADOR activo con rol CAPTURISTA puede consultar custodia, verificar y descargar; CONSULTOR directo denegado. No se requiere prueba positiva de consumo E7 directo.
4. Versionamiento de carga de archivo: código grupal incrementa version; modelo v0.3 propone registrar versión vigente sin incremento. Resolver con Arturo antes de cerrar pruebas. Edición y baja incrementan versión.
5. Confirmar base temporal de estadísticas y zona horaria de rangos; estadísticas solo ADMINISTRADOR es propuesta conservadora.
6. Homologar errores, esquemas de respuesta, restricciones por estatus, auditoría de lecturas y seguridad del archivo con routers centrales. /health es compartido, no registrar otro health.
7. Validar formalmente OpenAPI 3.1 y comparar con /openapi.json una vez integrado el router. Ejecutar pruebas positivas y negativas, incluida doble credencial, filtros, custodia, permisos E3/E7, opciones/campos múltiples, versionamiento de plantilla, históricos y ausencia de regresiones. Validar CAT-09 a CAT-12, HU-10/CA-06 a CA-09 y MD-10 a MD-12; pruebas condicionadas a las decisiones internas y disponibilidad externa. Una revisión estática no acredita despliegue.

No se modifica código fuente, migración SQL ni archivos de otros equipos.
