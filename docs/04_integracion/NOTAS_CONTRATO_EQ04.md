# Contrato OpenAPI consolidado E4 — v1.1.0

**Fecha:** 6 de diciembre de 2026. **Responsable:** Héctor Josué Gómez Salazar — Tarea 13. **Estado:** contrato de implementación, pendiente de pruebas y revisión grupal. No sustituye el OpenAPI generado por FastAPI en el backend central.

## Base y alcance

Se compararon los contratos individual (blob `4a8898c53ade4bd29fdd5da7ddbea9509cde92ee`) y grupal (`9a4cbdaa816ea67e6005bfb9435dc39f2a087d89`); coinciden en sus 19 rutas y 21 operaciones, incluida /health de E1. El individual fue la base por sus esquemas y respuestas más detallados. Se conservan los operationId y métodos. La versión 1.1.0 distingue esta adecuación del 1.0.0 anterior. No se añaden rutas ni tablas.

[Contrato JSON](openapi_eq04.json) · [Catálogo v0.2](../02_requerimientos/catalogo_de_tipos_de_entidades.md) · [Requerimientos v0.2](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md) · [Modelo v0.2](../03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md) · [Alcance](../01_alcance/Alcance_Modulo4_UDINT_v0.1.docx) · [Minuta](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.2.docx).

## Matriz de autorización prevista

| Operación | ADMINISTRADOR | CAPTURISTA asignado como CAPTURISTA | CAPTURISTA asignado solo como INVESTIGADOR | CONSULTOR | E9 |
| --- | --- | --- | --- | --- | --- | --- |
| Catálogos | Sí | Sí | Sí | Pendiente; denegar directo | No requerido |
| Casos asignados / lista / detalle / grafo / resumen | Global | Caso asignado | Lectura del caso asignado | Pendiente; denegar directo | Solo lista/detalle con JWT + clave y permisos del usuario |
| Archivos: verificación/descarga; custodia | Global | Caso asignado | Pendiente; denegar | Pendiente; denegar directo | No requerido |
| Altas, ediciones, bajas, archivos (carga), relaciones y etiquetas | Global en estatus de escritura | Caso asignado, estatus de escritura | No | No | No |
| Estadísticas | Global (propuesta) | No por defecto | No | No por defecto | No |

En todas las filas, un rol contextual no eleva el rol general; EN PAUSA y CERRADO son de solo lectura, incluso para ADMINISTRADOR. CAPTURISTA sin asignación activa no tiene acceso al caso. La lectura sensible autorizada puede escribir auditoría/custodia sin modificar evidencia.

## Autenticación

E1 publicó `obtener_usuario_actual`, `validar_jwt`, `requerir_api_key` en [auth_jwt.py](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee/backend/app/auth_jwt.py). Reutilizar dependencias centrales, no decodificar JWT ni validar claves por duplicado en E4. En la solución definitiva E2, el rol se consulta en BD; no depender del claim rol. X-Dev-User-Id y X-Dev-Rol son simulaciones locales con JWT_AUTH_ENABLED=false; no figuran como credenciales del contrato final. No usar administrador por defecto en integración final.

Para lista y detalle, OpenAPI expresa dos modos: BearerAuth para cliente humano; BearerAuth y ServiceApiKey juntos para E9. Una alternativa con ambas claves en el mismo objeto significa AND. No se incluye una alternativa de API Key sola. La presencia de X-API-Key obliga a verificarla; si es inválida no se acepta el JWT como respaldo. La clave no sustituye las asignaciones ni amplía el acceso.

**Decisión propuesta para cerrar parte del riesgo:** incluir_contenido=true exige ambas credenciales, ya que el frontend dispone del detalle individual y E9 solicitó este parámetro. Requiere confirmación al integrar. Para el detalle compartido y llamadas de lista sin el parámetro, un JWT humano y una llamada E9 que omite X-API-Key pueden ser indistinguibles; OpenAPI por sí solo no resuelve esa condición. E9 debe enviar las dos credenciales y E2/E9 deberán concretar identificación confiable de llamadas delegadas (p. ej. contexto de token/gateway) si se requiere rechazar una omisión indistinguible del acceso humano. No declarar esa garantía implementada. Las credenciales delegadas no se admiten para escrituras.

## Consumo intermodular

- E3: GET /api/v1/capturista/casos/{id_caso}/resumen, leer data; total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad, además de id_caso.
- E5: catálogo/plantillas compatibles conforme al catálogo v0.2; captura analítica referencia id_evidencia, sin duplicar archivos ni custodia.
- E7: consulta directa pendiente; no habilitar acceso global ni saltarse permisos y máscaras.
- E8: consulta directa de tablas activas; /estadisticas permanece como interfaz propia, no como dependencia de E8.
- E9: GET /casos/{id_caso}/evidencias?incluir_contenido=true y GET /evidencias/{id_evidencia}, bajo prefijo /api/v1/capturista; JWT y X-API-Key evidencias:leer. No hay procesos autónomos ni endpoint masivo adicional.
- E10: integración de consumo pospuesta. Equipos 6 y 11 sin integración directa acordada.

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

## Adecuaciones pendientes

1. Conectar autenticación definitiva E2 y resolver identificación delegada; durante pruebas la interfaz E1 devuelve 403 para clave inválida/expirada/inactiva. E2 deberá homologar códigos definitivos; no asumir igualdad exacta.
2. Confirmar ALIAS sin plataforma, opciones/campos múltiples y mecanismo de plantillas E5. Confirmar política de visibilidad del catálogo global de etiquetas.
3. Confirmar acceso directo CONSULTOR E7 y lectura de archivos/custodia para INVESTIGADOR; hasta entonces denegación por defecto.
4. Versionamiento de carga de archivo: código grupal incrementa version; modelo v0.2 propone registrar versión vigente sin incremento. Resolver con Arturo antes de cerrar pruebas. Edición y baja incrementan versión.
5. Confirmar base temporal de estadísticas y zona horaria de rangos; estadísticas solo ADMINISTRADOR es propuesta conservadora.
6. Homologar errores, esquemas de respuesta, restricciones por estatus, auditoría de lecturas y seguridad del archivo con routers centrales. /health es compartido, no registrar otro health.
7. Validar formalmente OpenAPI 3.1 y comparar con /openapi.json una vez integrado el router. Ejecutar pruebas positivas y negativas, incluida doble credencial, filtros, custodia y ausencia de regresiones. Una revisión estática no acredita despliegue.

No se modifica código fuente, migración SQL ni archivos de otros equipos.
