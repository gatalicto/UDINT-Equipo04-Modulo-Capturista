# Alcance y delimitación del Módulo 4

**Plataforma de Inteligencia UDINT — Módulo Capturista: casos asignados y evidencia**  
**Universidad Politécnica de San Luis Potosí · Ingeniería de Software II**  
**Docente:** Mtro. Rafael Llamas C.  
**Equipo:** 4  
**Versión:** 0.6 · 8 de diciembre de 2026

**Integrantes:** Juan Francisco Ortega Jiménez, Héctor Josué Gómez Salazar, Luis Arturo Rocha Zarazúa y Moisés Medina Ávila.

## 1. Propósito y objetivo

El Módulo Capturista tiene como objetivo permitir la consulta de casos autorizados y el registro, organización, búsqueda y conservación de evidencia estructurada obtenida mediante actividades OSINT, con información de procedencia, control de acceso, integridad de archivos y trazabilidad.

Este documento define las funcionalidades, responsabilidades, restricciones e interfaces del Equipo 4 (E4) dentro de UDINT. Complementa la asignación docente y recoge la delimitación intermodular acordada internamente por los cuatro integrantes. Se conservan los ocho requisitos funcionales y los siete requisitos no funcionales de la especificación E4, incluidos los requisitos de prioridad S adoptados por el equipo.

El documento establece compromisos de alcance y criterios de aceptación, no una certificación de cumplimiento. Las interfaces previstas deben contrastarse con sus contratos y pruebas correspondientes. La delimitación interna no elimina requisitos obligatorios ni constituye aprobación académica adicional.

## 2. Alcance funcional

| ID / prioridad | Funcionalidad comprometida |
| --- | --- |
| RF-04.01 · M | Casos asignados del capturista, estatus y última actualización. |
| RF-04.02 · M | Alta y consulta de evidencias de los doce tipos de entidad; modificación y baja lógica. |
| RF-04.03 · M | Fuente, herramienta, fecha de obtención y capturista responsable. |
| RF-04.04 · M | Adjuntos, SHA-256, verificación de integridad y descarga protegida. |
| RF-04.05 · M | Historial de altas y cambios, sin borrado físico; cadena de custodia. |
| RF-04.06 · S | Relaciones, etiquetas y grafo de entidades. Se conserva dentro del alcance. |
| RF-04.07 · M | Búsqueda y filtros de evidencia dentro de un caso. |
| RF-04.08 · S | Formularios dinámicos basados en plantillas E5, con catálogo local de respaldo. La integración de plantillas permanece dentro del alcance. |

M = Debe (obligatorio); S = Debería (adoptado por E4). Fuente: asignación del Equipo 4, sección 3.1.

## 3. Alcance no funcional

| ID | Compromiso |
| --- | --- |
| RNF-04.01 | Autenticación y autorización institucional: JWT válido, sesión, usuario activo, rol vigente, asignación y estatus en backend; rechazar delegación fuera del alcance. |
| RNF-04.02 | Seguridad de entradas y archivos: SQLi, XSS, traversal, extensión/MIME/contenido y tamaño configurable (20 MB por defecto); almacenamiento privado, SHA-256, sin URL pública ni truncamiento silencioso. |
| RNF-04.03 | Auditoría institucional: actor real, caso y operación; custodia inmutable, transacción y compensación coherentes. |
| RNF-04.04 | Formato de respuestas: éxitos {ok, data, mensaje}, errores detail, descarga binaria sin envoltorio y X-Hash-SHA256. |
| RNF-04.05 | Privacidad: datos ficticios, sin secretos ni información de personas reales; no constituye certificación legal. |
| RNF-04.06 | Usabilidad en español, responsiva, permisos de UI coherentes con backend y errores diferenciados. |
| RNF-04.07 | OpenAPI 3.1 verificable, documentación y pruebas reproducibles; cobertura objetivo ≥80%, meta de calidad, no resultado medido. |

Los RNF corresponden a la especificación del Equipo 4.

## 4. Datos, restricciones y permisos

### 4.1 Catálogo y modelo de evidencia

El catálogo local comprende doce tipos de entidad y 44 definiciones de campos dinámicos.

| Clave | Campo principal | Archivo requerido |
| --- | --- | --- |
| PERSONA | nombre_completo | No |
| ALIAS | usuario | No |
| CORREO | correo | No |
| TELEFONO | numero | No |
| DOMINIO | dominio | No |
| IP | direccion_ip | No |
| PERFIL_RED_SOCIAL | url_perfil | No |
| UBICACION | descripcion | No |
| ORGANIZACION | nombre | No |
| VEHICULO | placa | No |
| IMAGEN | titulo | Sí |
| DOCUMENTO | titulo | Sí |

ALIAS admite usuario sin plataforma. IMAGEN y DOCUMENTO requieren adjunto activo válido para considerarse completos. Cada evidencia debe conservar tipo, valor principal, atributos validados, fuente, herramienta, fecha de obtención, capturista responsable, versión y estado.

El modelo comprende siete tablas: cap_tipos_entidad, evidencias, cap_archivos_evidencia, cap_cadena_custodia, cap_relaciones_evidencia, cap_etiquetas y cap_evidencias_etiquetas. Se conserva el esquema de la migración V202611250401__eq04_capturista_evidencias.sql. Las definiciones locales se almacenan en cap_tipos_entidad.atributos y los valores de evidencia en evidencias.atributos (JSONB).

### 4.2 Conservación, integridad y organización

- La versión de evidencia inicia en 1 y aumenta por modificación válida de datos o baja lógica; archivos, relaciones y etiquetas registran la versión vigente. La custodia es de solo inserción y la API ordena por id_movimiento ascendente. Las mutaciones, custodia y bitácora obligatorias deben confirmarse en la misma transacción; el almacenamiento requiere limpieza o compensación ante fallo.
- Los archivos se mantienen en almacenamiento privado, con SHA-256 calculado por el servidor, validación de contenido y descarga protegida. La coincidencia de hash aporta evidencia de integridad respecto a la huella registrada, no autenticidad de origen.
- No se permiten autorrelaciones, relaciones entre casos ni duplicados activos directos o inversos del mismo tipo. El alta requiere extremos activos. La baja de una relación activa del mismo caso admite extremos inactivos con autorización de escritura y motivo (H24-05). El grafo conserva nodos activos, incluidos aislados, y aristas activas entre extremos activos.
- El administrador consulta el catálogo global de etiquetas; el capturista autorizado solo las asociadas a evidencias activas de sus casos asignados (H24-06.2). No se exponen asociaciones ni conteos ajenos. La política integral de reutilización concurrente, color global y riesgo residual de inferencia (H24-06) requiere definición adicional.
- La búsqueda y los filtros se restringen al caso autorizado y excluyen bajas por defecto y metadatos técnicos de búsqueda. Estadísticas propias solo ADMINISTRADOR; búsqueda por fecha de obtención y estadísticas por fecha de registro/carga. Zona horaria institucional e inclusividad de filtros por homologar.

### 4.3 Autorización por rol, asignación y estatus

| Identidad / condición | Alcance de acceso |
| --- | --- |
| ADMINISTRADOR | Acceso global sin asignación. Escritura en estatus permitidos; actor real en auditoría y custodia. |
| CAPTURISTA general + CAPTURISTA en caso | Consulta y escritura con asignación activa y estatus permitido. |
| INVESTIGADOR contextual | CAPTURISTA general con asignación INVESTIGADOR activa: lectura y análisis, incluida custodia, verificación SHA-256 y descarga protegida. Sin escritura por ese rol. |
| CONSULTOR | Sin acceso directo E4, aun con asignación contextual. E7 conserva sus mecanismos propios, fuera de la integración directa de E4. |
| Servicios E9 y E10 | Sin acceso delegado dentro del alcance delimitado. No se amplían roles ni permisos ni se habilitan credenciales de servicio para estos consumidores. |

Escritura solo en ABIERTO o EN INVESTIGACION. EN PAUSA y CERRADO: solo lectura incluso para administrador. Consultas autorizadas pueden generar auditoría o custodia sin mutar evidencia. No se permite borrado físico.

## 5. Dependencias e interfaces intermodulares

Las siguientes disposiciones describen dependencias, interfaces funcionales y compatibilidad de datos previstas, sin presuponer disponibilidad efectiva de todas las interfaces.

### Equipo 1 · Arquitectura, base de datos e integración

E4 utiliza PostgreSQL, FastAPI, React y Docker conforme a la arquitectura común, modelos institucionales, get_db, bitácora y almacenamiento privado (ruta de referencia /data/evidencias). Debe conservar el esquema SQL aprobado sin duplicar tablas ni infraestructura.

La API E4 utiliza el prefijo /api/v1/capturista y su vista frontend corresponde a /evidencias. La vista /capturista de E5 permanece diferenciada. Se contempla el montaje de los cinco routers E4, los recursos de catálogo y contrato en el ambiente de ejecución y la exposición CORS de X-Hash-SHA256.

### Equipo 2 · Autenticación y usuarios

E4 reutiliza app.auth_jwt, usuarios y roles institucionales sin autenticación paralela ni nuevos desarrollos de E2. Debe verificar identidad, usuario activo, rol vigente, revocación y permisos por caso. Se exige JWT_AUTH_ENABLED=true en aceptación, sin identidad administrativa de desarrollo por defecto.

EVIDENCIAS_DELEGACION_HABILITADA=false: JWT ausente o inválido implica 401 incluso con X-API-Key; JWT válido con dicha cabecera presente, incluso vacía, implica 403. Debe rechazarse también JWT delegado válido sin clave. No se comparten secretos ni se habilitan credenciales delegadas.

### Equipo 3 · Administración de casos

E3 administra casos y asignaciones. E4 valida id_caso, activo, rol_en_caso y estatus. Se contempla GET /api/v1/capturista/casos/{id_caso}/resumen para usuarios humanos autorizados y E3, con id_caso, total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad dentro de data.

Los conteos deben considerar evidencias y archivos activos, relaciones activas con extremos activos y evitar duplicados. Caso vacío con ceros, listas vacías y última captura null. INVESTIGADOR contextual conserva lectura sensible autorizada y auditada.

### Equipo 5 · Plantillas OSINT

RF-04.08 conserva la integración completa de formularios dinámicos dentro del alcance. Se contemplan las interfaces declaradas por E5: GET /api/v1/plantillas (filtros tipo_entidad, activa; respuesta total/data), GET /api/v1/plantillas/{id} y GET /api/v1/plantillas/{id}/versiones/{version}, con JWT. Historial inmutable y versión entera positiva; el contrato externo exacto y disponibilidad deben verificarse.

Siete plantillas se proyectan a nueve tipos E4; VEHICULO, IMAGEN y DOCUMENTO permanecen locales. E5 referencia id_evidencia; E4 conserva originales, custodia, relaciones y archivos sin duplicarlos. El respaldo local se admite ante ausencia, incompatibilidad o indisponibilidad admisible antes de seleccionar una definición externa, nunca para ocultar 401/403 ni sustituir silenciosamente la referencia externa elegida.

#### Contrato interno de plantillas

Alta mediante referencia_plantilla {origen: EQUIPO_5, id, version} o {origen: CATALOGO_LOCAL}; catálogo expone referencia seleccionable. ID externo real y versión positiva, sin ID/version locales ficticios. SIN_REFERENCIA solo en consulta de históricos sin metadatos; referencias dañadas bloquean edición sin fallback. El contrato objetivo v1.4.0 representa una referencia corrupta mediante null y bloqueo de edición; homologación pendiente.

GET detalle: referencia_plantilla, definicion_plantilla {origen, id, version, clave_tipo, campos}, edicion_habilitada y error_plantilla_historica (texto o null). Edición exige coincidencia explícita de ID, versión, tipo y definición histórica exacta; si falta, bloquear PUT sin impedir otras operaciones autorizadas. No convertir históricos a catálogo local ni reemplazar versiones.

Errores: detail.codigo, detail.mensaje y, cuando corresponda, detail.version_vigente. 409 PLANTILLA_VERSION_CONFLICTO (recargar vigente); 409 PLANTILLA_HISTORICA_NO_DISPONIBLE (no editar); 503 PLANTILLA_NO_DISPONIBLE (alta externa indisponible); 422 referencia o tipo incompatible. Propagar 401/403 de E5 y distinguir otros 409.

Normalizar tipo_dato, obligatorio, selección múltiple, opciones y opciones_detalle, equivalencias y principal semántico; conservar solo_lectura, oculto, ayuda, seccion, orden y validacion. Contexto institucional id_caso, numero_caso e id_capturista: admitir omisión, comprobar contra fuente confiable y descartar copias coincidentes; rechazar discrepancias no autorizadas. En edición conservar autor original e históricos intactos. PUT sin atributos conserva los valores; si cambia, preservar históricos y huérfanos intactos, rechazar nuevos desconocidos y modificaciones no autorizadas; _plantilla exclusiva del backend y excluida de búsqueda y atributos públicos.

### Equipo 6 · Herramientas y referencias

Sin dependencia directa. E4 registra herramienta como dato de procedencia; no exige FK ni API directa ni ejecuta herramientas automáticamente.

### Equipo 7 · Consultor

Sin integración directa E4. E7 conserva /api/v1/consultor/*, vistas, permisos, vigencia, máscaras y auditoría propios. E4 deniega CONSULTOR directo y no crea rutas, vistas ni credenciales especiales. La protección de datos en sus consultas corresponde a E7.

### Equipo 8 · Reportes

Compatibilidad SQL: E4 conserva columnas, restricciones y significado de evidencias, cap_tipos_entidad y cap_archivos_evidencia. Reportes, filtros e indicadores generales corresponden a E8. Archivos con hash registrado no equivalen a integridad verificada; autor de evidencia y usuario de carga son actores distintos. No se requiere API exclusiva de reportes E4.

### Equipo 9 · IA / RAG

El consumo SQL directo corresponde a E9, incluida autorización, recuperación, tratamiento y protección de datos. Se excluyen del alcance delimitado la API delegada E4, evidencias:leer, proyecciones exclusivas de servicio y pruebas positivas de dicha interfaz. Cualquier interfaz delegada futura requiere acuerdo específico de identidad, autorización y protección de datos.

### Equipo 10 · Chatbots

Se excluyen acceso delegado de bots, vinculación, emisión de JWT delegado y evidencias:resumen para servicio. Se conserva el resumen ordinario para usuarios humanos autorizados y E3, sin ampliar acceso a detalle, etiquetas ni binarios. Una interfaz delegada futura requiere coordinación institucional.

### Equipo 11 · Skill de Alexa

Sin interfaz de voz propia ni servicio E4 específico para Alexa. La consulta de casos y alertas mediante voz corresponde a los componentes responsables de E11.

## 6. Exclusiones del alcance

No incluye generación de reportes en formato de plantillas OSINT (E5), ejecución automática de herramientas, administración de usuarios o casos, gestión de credenciales, reportes generales, motores RAG ni bots/voz. Se excluyen eliminación física y exposición pública de archivos.

El alcance no depende de nuevas funcionalidades E2 ni de integraciones directas E7, E9 o E10; E8 conserva compatibilidad SQL, sin asumir responsabilidad por sus indicadores. E1, E3 y E5 permanecen dentro de la integración requerida. La delimitación no elimina requisitos funcionales obligatorios ni implica autorización académica adicional.

## 7. Criterios de aceptación

| Área | Evidencia de aceptación prevista |
| --- | --- |
| RF-04.01 / 02 / 03 / 07 | Casos autorizados; alta, consulta, cambio, baja lógica y filtros; doce tipos, metadatos válidos, rechazo de datos inválidos y exclusión de _plantilla de búsqueda. |
| RF-04.04 / 05 | SHA-256, rechazo de tipo/tamaño, alteración/ausencia, descarga protegida, compensación, versión vigente y custodia ascendente; lectura sensible autorizada. |
| RF-04.06 / 08 | Relaciones, etiquetas, grafo, unicidad invertida y baja histórica; plantillas E5 compatibles, vigentes e históricas, selección y errores, preservación y respaldo local permitido. |
| Seguridad y estados | JWT ausente/inválido rechazado 401; usuario activo, rol vigente, asignación y estatus; CONSULTOR directo denegado; clave con JWT válido y delegación apagada 403; JWT delegado sin clave rechazado. Sin fuga por listado, detalle o grafo. |
| Integración institucional | Arranque con E1, autenticación E2 existente, E3 casos/asignaciones/resumen, E5 vigente/histórico y catálogo local; SQL aprobado intacto. Build React y flujo en navegador. |
| Calidad y evidencia | Pruebas obligatorias reproducibles en entorno aislado, concurrencia PostgreSQL, rollback y comparación runtime/OpenAPI; documentar corte, entorno y resultados. No contabilizar trabajo futuro, pruebas omitidas o bloqueadas como aprobadas. |

Los criterios describen resultados esperados. Los resultados efectivos, defectos y condiciones de ejecución se documentan por separado en el reporte de pruebas; no constituyen una declaración de aceptación en este documento.

## 8. Referencias documentales y control de versión

- Asignación docente: Equipo_04_Capturista_Evidencia_COMPLETO.docx, secciones 2–4 y 7–8.
- Minuta de acuerdos de integración y matriz de adecuaciones E4 v0.4; minuta de dudas T02 v0.5.
- Catálogo de tipos de entidades v0.5; requerimientos e historias de usuario v0.5.
- Modelo de datos de evidencia y cadena de custodia v0.5; migración V202611250401__eq04_capturista_evidencias.sql.
- Contrato objetivo OpenAPI E4 v1.4.0; plan de pruebas v0.5 (112 escenarios de diseño); notas técnicas T24 v0.11.

| Versión | Descripción |
| --- | --- |
| 0.5 | Delimitación técnica de funcionalidades, dependencias, restricciones y criterios de aceptación. |
| 0.6 | Reorganización institucional, actualización de referencias y precisión de interfaces, sin reducción de requisitos ni modificación del esquema físico. |
