# 01. Alcance y delimitación final del Módulo 4

**Módulo Capturista: casos asignados y evidencia · UDINT**  
**Universidad Politécnica de San Luis Potosí · Ingeniería de Software II**  
**Docente:** Mtro. Rafael Llamas C.  
**Versión:** 0.5 — propuesta de cierre documental, corte de evidencia del 7 de diciembre de 2026.

Versión 0.5 · Borrador documental para revisión  |  7 de diciembre de 2026

Integrantes: Juan Francisco Ortega Jiménez, Héctor Josué Gómez Salazar, Luis Arturo Rocha Zarazúa y Moisés Medina Ávila.

## 1. Propósito y alcance propio

Definir las funcionalidades, responsabilidades, límites e interfaces del Equipo 4 dentro de la Plataforma de Inteligencia UDINT. El módulo permitirá consultar casos autorizados y registrar, organizar y conservar evidencia estructurada y trazable. Este documento complementa la asignación docente y actualiza la delimitación intermodular aprobada por los cuatro integrantes; no sustituye los requerimientos, el contrato OpenAPI ni el reporte de pruebas.

Se mantienen los ocho requisitos funcionales y los siete requisitos no funcionales de la línea base. La delimitación de interfaces externas se documenta para coordinación con E1 y, cuando corresponda, confirmación académica; no acredita aprobación docente ni elimina requisitos obligatorios. Según la comunicación de Juan Francisco, E1 cerró la recepción de PR de código para todos los equipos y admite únicamente documentación en `docs/`. El código E4 se conserva en el [repositorio exclusivo, rama consolidacion-equipo4](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/consolidacion-equipo4), cuyo acceso de revisión debe gestionarse para el docente. El PR documental previsto se limita a `docs/Equipo04/`. La migración SQL ya integrada por PR #13 no se modifica. La ejecución integrada local no equivale a una fusión de código en main central.

### 1.1 Requisitos funcionales incluidos

| ID / prioridad | Funcionalidad comprometida |
| --- | --- |
| RF-04.01 · M | Casos asignados del capturista, estatus y última actualización. |
| RF-04.02 · M | Alta y consulta de evidencias de los doce tipos de entidad; modificación y baja lógica. |
| RF-04.03 · M | Fuente, herramienta, fecha de obtención y capturista responsable. |
| RF-04.04 · M | Adjuntos, SHA-256, verificación de integridad y descarga protegida. |
| RF-04.05 · M | Historial de altas y cambios, sin borrado físico; cadena de custodia. |
| RF-04.06 · S | Relaciones, etiquetas y grafo de entidades. Se conserva dentro del alcance. |
| RF-04.07 · M | Búsqueda y filtros de evidencia dentro de un caso. |
| RF-04.08 · S | Formularios dinámicos basados en plantillas E5, con catálogo local de respaldo. Se conserva la integración completa. |

M = Debe (obligatorio); S = Debería (adoptado por E4). Fuente: asignación del Equipo 4, sección 3.1.

## 2. Datos, restricciones y seguridad

### 2.1 Catálogo y conservación de evidencia

Se conservan PERSONA, ALIAS, CORREO, TELEFONO, DOMINIO, IP, PERFIL_RED_SOCIAL, UBICACION, ORGANIZACION, VEHICULO, IMAGEN y DOCUMENTO. Validación por tipo; valor principal, fuente, herramienta, fecha, responsable, versión y estado. IMAGEN y DOCUMENTO requieren archivo; ALIAS admite usuario sin plataforma. El backend administra _plantilla en evidencias.atributos (JSONB), con origen, ID y versión de plantilla independientes de la versión de evidencia. SIN_REFERENCIA identifica únicamente históricos sin esa clave; no se asigna en alta ni sustituye referencias corruptas.

Se preservan las siete tablas: cap_tipos_entidad, evidencias, cap_archivos_evidencia, cap_cadena_custodia, cap_relaciones_evidencia, cap_etiquetas y cap_evidencias_etiquetas. No se altera el SQL aprobado. Prohibidas autorrelaciones, relaciones entre casos y duplicados activos invertidos del mismo tipo. La baja de una relación activa con extremos inactivos se permite a usuarios con escritura en el expediente editable (H24-05); el grafo muestra solo nodos y aristas activos. La visibilidad restringida de etiquetas (H24-06.2) se implementó en el commit `56cbad7` y cuenta con siete pruebas satisfactorias en el reporte de Juanfra. El administrador ve el catálogo global; el capturista autorizado solo ve etiquetas asociadas a evidencias activas de sus casos asignados. La política completa de reutilización concurrente, color global y riesgo residual de inferencia (H24-06) no se considera aprobada por este avance parcial.

La versión de evidencia aumenta por modificación de datos o baja lógica; archivos, relaciones y etiquetas registran la versión vigente. Custodia de solo inserción, orden ascendente por id_movimiento en API (la UI puede invertirlo), misma transacción para mutación, custodia y bitácora; compensación de almacenamiento si falla la BD. Estos son criterios de diseño: permanecen pendientes A24 (versión al cargar), A25 (compensación), A26 (bloqueo en carga) y A31 (bloqueo en modificación/baja).

### 2.2 Autorización por rol, asignación y estatus

| Identidad / condición | Alcance de acceso |
| --- | --- |
| ADMINISTRADOR | Acceso global sin asignación. Escritura en estatus permitidos; actor real en auditoría y custodia. |
| CAPTURISTA general + CAPTURISTA en caso | Consulta y escritura con asignación activa y estatus permitido. |
| INVESTIGADOR contextual | CAPTURISTA general con asignación INVESTIGADOR activa: lectura y análisis, incluida custodia, verificación SHA-256 y descarga protegida. Sin escritura por ese rol. |
| CONSULTOR | Sin acceso directo E4, aun con asignación contextual. E7 conserva sus mecanismos propios, fuera de la integración directa de E4. |
| Servicios E9 y E10 | Sin acceso delegado en la entrega oficial. No se amplían roles ni permisos ni se habilitan credenciales de servicio para estos consumidores. |

Escritura solo en ABIERTO o EN INVESTIGACION. EN PAUSA y CERRADO: solo lectura incluso para administrador. Consultas autorizadas pueden generar auditoría o custodia sin mutar evidencia. No se permite borrado físico.

### 2.3 Requisitos no funcionales

| ID | Compromiso conservado |
| --- | --- |
| RNF-04.01 | Autenticación y autorización institucional: JWT válido, sesión, usuario activo, rol vigente, asignación y estatus en backend; rechazar delegación fuera de entrega. |
| RNF-04.02 | Seguridad de entradas y archivos: SQLi, XSS, traversal, extensión/MIME/contenido y tamaño configurable (20 MB por defecto); almacenamiento privado, SHA-256, sin URL pública ni truncamiento silencioso. |
| RNF-04.03 | Auditoría institucional: actor real, caso y operación; custodia inmutable, transacción y compensación coherentes. |
| RNF-04.04 | Formato de respuestas: éxitos {ok, data, mensaje}, errores detail, descarga binaria sin envoltorio y X-Hash-SHA256. |
| RNF-04.05 | Privacidad: datos ficticios, sin secretos ni información de personas reales; no constituye certificación legal. |
| RNF-04.06 | Usabilidad en español, responsiva, permisos de UI coherentes con backend y errores diferenciados. |
| RNF-04.07 | OpenAPI 3.1 verificable, documentación y pruebas reproducibles; cobertura objetivo ≥80%, no resultado acreditado. |

Estadísticas propias solo ADMINISTRADOR; búsqueda por fecha de obtención y estadísticas por fecha de registro/carga. Homologar zona horaria institucional y filtros.

## 3. Alcance intermodular: dependencias directas

Delimitación aprobada internamente por los cuatro integrantes. Se distinguen acuerdos, implementación candidata, revisión estática, resultados reportados y pruebas reproducidas. La aprobación de alcance no acredita funcionamiento integrado.

### Equipo 1 · Arquitectura, BD e integración — dependencia esencial

E1 aporta PostgreSQL, FastAPI, React, Docker, modelos y dependencias comunes (get_db, bitácora, almacenamiento EVIDENCIAS_DIR=/data/evidencias). E4 conserva la migración V202611250401__eq04_capturista_evidencias.sql, integrada mediante PR #13, y su API /api/v1/capturista. E5 conserva capturista.py y /capturista; frontend E4 /evidencias/*. El montaje de cinco routers, CORS X-Hash-SHA256 y recursos de catálogo/contrato en Docker (J15) forman parte de la arquitectura objetivo y de la validación local. Dada la restricción de E1, no se plantea un PR de código adicional en esta entrega; una futura integración requerirá coordinación y autorización institucional, sin sobrescribir otros módulos ni duplicar tablas o migraciones.

### Equipo 2 · Autenticación y usuarios — reutilización institucional

E4 reutiliza app.auth_jwt, usuarios y roles existentes; no crea autenticación paralela ni condiciona la entrega a nuevos desarrollos de E2. La revisión del PR #34 confirmó controles de usuario activo, rol vigente y revocación de jti en la versión central consultada. Juanfra reportó una ejecución con central 0e37578, no reproducida en esta revisión. Exigir autenticación real en aceptación, sin administrador predeterminado de desarrollo. No compartir secreto JWT ni habilitar emisión o consumo de tokens delegados.

La implementación candidata desactiva la consulta delegada mediante EVIDENCIAS_DELEGACION_HABILITADA=false por defecto. Primero se autentica: sin JWT o con JWT inválido, 401 incluso con clave; JWT válido con X-API-Key presente, 403 si delegación apagada. Rechazar también JWT delegado sin clave mediante controles confiables compatibles con auth común. Los archivos corregidos quedaron en sus rutas definitivas en `a84a75c`; el reporte del paquete registra 15 pruebas de desactivación satisfactorias en su corte local. Falta acreditar la suite sobre el SHA exacto publicado y los controles institucionales adicionales de sesión; activar el flag no acredita seguridad de integración futura.

### Equipo 3 · Administración de casos — integración completa

E3 administra casos y asignaciones. E4 valida id_caso, activo, rol_en_caso y estatus. GET /api/v1/capturista/casos/{id_caso}/resumen conserva id_caso, total_evidencias, total_archivos, total_relaciones, ultima_captura, capturistas y por_tipo_entidad; E3 lee data. Conteos de activos sin duplicados, caso vacío con ceros, listas vacías y última captura null. INVESTIGADOR contextual autorizado a lectura sensible auditada. PR #25 y #26 compatibles en revisión estática; consumo efectivo y concurrencia con cierre/revocación requieren pruebas.

### Equipo 5 · Plantillas OSINT — integración completa

Se mantienen íntegramente los acuerdos E5: GET /api/v1/plantillas (tipo_entidad, activa; {total, data}), GET /api/v1/plantillas/{id} y GET /api/v1/plantillas/{id}/versiones/{version}, con JWT. Historial inmutable, versión entera positiva; YAML definitivo y disponibilidad de API real por verificar. Siete plantillas cubren nueve tipos E4; los tres restantes son locales. Respaldo local bajo condiciones acordadas, nunca para ocultar 401/403 ni sustituir silenciosamente una referencia externa elegida. E5 referencia id_evidencia; no se duplican originales, custodia, relaciones ni archivos.

Esta integración no se reduce a un catálogo local. La recuperación y homologación del adaptador avanzado E5, esquemas y serialización humana (A01–A07, A28–A30, A32) continúan como pendientes técnicos del alcance comprometido. La ejecución local registra una falla contractual por ausencia de referencia_plantilla en GET /tipos-entidad. La prueba se detiene allí, por lo que no acredita la conformidad de las respuestas posteriores. RF-04.08 es parcial; no se reclasifica E5 como excluido. La existencia de las rutas acordadas en el contrato no acredita que estén disponibles en central.

### 3.1 Contrato interno de plantillas (RF-04.08)

Alta mediante referencia_plantilla {origen: EQUIPO_5, id, version} o {origen: CATALOGO_LOCAL}; catálogo expone referencia seleccionable. ID externo real y versión positiva, sin ID/version locales ficticios. SIN_REFERENCIA solo en consulta de históricos sin metadatos; referencias dañadas bloquean edición sin fallback. Forma exacta de representación de corrupción por homologar.

GET detalle: referencia_plantilla, definicion_plantilla {origen, id, version, clave_tipo, campos}, edicion_habilitada y error_plantilla_historica (texto o null). Edición exige coincidencia explícita de ID, versión, tipo y definición histórica exacta; si falta, bloquear PUT sin impedir otras operaciones autorizadas. No convertir históricos a catálogo local ni reemplazar versiones.

Errores: detail.codigo, detail.mensaje y, cuando corresponda, detail.version_vigente. 409 PLANTILLA_VERSION_CONFLICTO (recargar vigente); 409 PLANTILLA_HISTORICA_NO_DISPONIBLE (no editar); 503 PLANTILLA_NO_DISPONIBLE (alta externa indisponible); 422 referencia o tipo incompatible. Propagar 401/403 de E5 y distinguir otros 409.

Normalizar tipo_dato, obligatorio, selección múltiple, opciones y opciones_detalle, equivalencias y principal semántico; conservar solo_lectura, oculto, ayuda, seccion, orden y validacion. Contexto institucional id_caso, numero_caso e id_capturista: comprobar contra fuente confiable y descartar copias coincidentes; rechazar discrepancias. PUT sin atributos conserva los valores; si cambia, preservar históricos y huérfanos intactos, rechazar nuevos desconocidos y modificaciones no autorizadas; _plantilla exclusiva del backend y excluida de búsqueda y atributos públicos.

## 4. Alcance intermodular: consumidores y exclusiones

### Equipo 6 · Herramientas y referencias — sin dependencia directa

E6 conserva su catálogo OSINT. E4 registra herramienta como dato de procedencia; no exige FK ni API directa ni ejecuta herramientas automáticamente.

### Equipo 7 · Consultor — fuera de integración directa

E7 delimitó su alcance sin integración directa E4. Mantiene /api/v1/consultor/*, vistas, permisos, vigencia, máscaras y auditoría propios. E4 conserva SQL y deniega CONSULTOR directo; no crea rutas, vistas ni credenciales especiales. La protección de datos en sus consultas es responsabilidad de E7.

### Equipo 8 · Reportes — compatibilidad del modelo SQL

E8 consume directamente evidencias, cap_tipos_entidad y cap_archivos_evidencia. E4 conserva columnas, restricciones y significado de campos. Los reportes, filtros e indicadores de E8 son responsabilidad de ese equipo. Archivos con hash registrado no equivale a integridad verificada; autor de evidencia y usuario de carga son actores distintos. Estadísticas E4 propias se mantienen. No se requiere API exclusiva ni validación de reportes externos como condición de aceptación E4.

### Equipo 9 · IA / RAG — API delegada fuera de entrega

E9 decidió utilizar PostgreSQL directamente y no continuar adecuaciones, según comunicación de Héctor. Quedan fuera de aceptación obligatoria el consumo de la API E4 por E9, el alcance evidencias:leer, las proyecciones delegadas exclusivas y las pruebas positivas de integración. Se conserva código delegado deshabilitado por defecto como trabajo futuro, sujeto a homologación; no se ofrecen accesos activos. E9 es responsable de autorización, recuperación, tratamiento y protección de datos en sus consultas SQL. Los riesgos de acceso directo y exposición de _plantilla identificados en la auditoría central quedan documentados, no certificados como resueltos por E4.

### Equipo 10 · Chatbots — delegación fuera de entrega

Al no continuar la integración institucional de E10 con E2, no se acredita identidad delegada verificable. Quedan fuera de alcance el acceso delegado, evidencias:resumen para servicio, vinculación, emisión de JWT delegado y consumo real desde bots. Se conserva el endpoint de resumen para usuarios humanos autorizados y E3, sin añadir detalle, etiquetas ni binarios. No se modifica su formato para acomodar mocks de consumidores. Los antecedentes de simulación se conservan como trabajo futuro, no como integración aprobada.

### Equipo 11 · Skill de Alexa — sin dependencia directa

No se ha definido un servicio E4 específico para Alexa. E11 consulta casos y alertas mediante sus componentes responsables. No se implementará interfaz de voz propia.

## 5. Límites, criterios de aceptación y control

### 5.1 Exclusiones del alcance propio

No incluye generación de reportes en formato de plantillas OSINT (E5), ejecución automática de herramientas, administración de usuarios o casos, gestión de credenciales, reportes generales, motores RAG ni bots/voz. Se excluyen eliminación física y exposición pública de archivos.

La entrega no depende de nuevas funcionalidades E2 ni de integraciones directas E7, E9 o E10; E8 conserva compatibilidad SQL, sin asumir responsabilidad por sus indicadores. E1, E3 y E5 permanecen dentro de la integración requerida. La delimitación no elimina requisitos funcionales obligatorios ni implica autorización académica adicional.

### 5.2 Criterios de aceptación del Módulo 4

| Área | Evidencia de aceptación prevista |
| --- | --- |
| RF-04.01 / 02 / 03 / 07 | Casos autorizados; alta, consulta, cambio, baja lógica y filtros; doce tipos, metadatos válidos, rechazo de datos inválidos y exclusión de _plantilla de búsqueda. |
| RF-04.04 / 05 | SHA-256, rechazo de tipo/tamaño, alteración/ausencia, descarga protegida, compensación, versión vigente y custodia ascendente; lectura sensible autorizada. |

| Área | Evidencia de aceptación prevista |
| --- | --- |
| RF-04.06 / 08 | Relaciones, etiquetas, grafo, unicidad invertida y baja histórica; plantillas E5 compatibles, vigentes e históricas, selección y errores, preservación y respaldo local permitido. |
| Seguridad y estados | JWT ausente/inválido rechazado 401; usuario activo, rol vigente, asignación y estatus; CONSULTOR directo denegado; clave con JWT válido y delegación apagada 403; JWT delegado sin clave rechazado. Sin fuga por listado, detalle o grafo. |
| Integración institucional | Arranque con E1, autenticación E2 existente, E3 casos/asignaciones/resumen, E5 vigente/histórico y catálogo local; SQL aprobado intacto. Build React y flujo en navegador. |
| Calidad y evidencia | Pruebas obligatorias reproducibles en entorno aislado, concurrencia PostgreSQL, rollback y comparación runtime/OpenAPI; documentar corte, entorno y resultados. No contar trabajo futuro o skip como aprobado. |

### 5.3 Pendientes y control de cambios

Se conserva el código candidato y el historial de aportaciones en la rama de consolidación. Pendientes conocidos: A23 (búsqueda sin metadatos), A24 (versión durante carga), A25 (compensación de archivos), A26 (bloqueo durante carga), A28–A30 (plantillas, esquemas y serialización), A31 (bloqueos de modificación y baja), A32 (validaciones estrictas) y A33 (integridad y almacenamiento). A27 cuenta con compatibilidad de firma publicada en `f2cfd7f`; la prueba contractual corregida está en `6071ebe`. H24-05 se mantiene; H24-06 completo sigue por confirmar. No se eliminan pruebas ni se relaja el contrato para ocultar defectos.

Priorizar el alcance, requerimientos, OpenAPI, manuales, reporte de pruebas y limitaciones para el PR documental. Los restantes documentos de gestión conservan sus versiones y trazabilidad; la cuarta actualización completa no se declara terminada. El plan v0.4 contiene 112 escenarios diseñados, no resultados. Una futura integración de código requerirá validación reproducible sobre el corte exacto, autorización E1 y limpieza controlada de duplicados. No borrar volúmenes compartidos ni datos. La entrega documental no constituye una certificación de cumplimiento integral.

### 5.4 Estado de ejecución y entrega acreditable

Los registros originales del paquete de Juan Francisco corresponden a una copia local de central `0e37578` más un ZIP de E4 del 7 de diciembre a las 23:09 y correcciones posteriores. No se dispone del SHA exacto completo de E4 ejecutado; no atribuir los resultados al commit publicado sin repetir las pruebas.

| Verificación | Aprobadas | Fallidas | Omitidas |
| --- | ---: | ---: | ---: |
| E4 PostgreSQL 16 aislado | 162 | 1 | 0 |
| E4 SQLite | 150 | 1 | 12 |
| Backend completo | 207 | 1 | 24 |
| Geometría del grafo | 7 | 0 | 0 |

El reporte registra 13/13 migraciones y compilación del frontend completo mediante esbuild. La compilación no acredita por sí sola un build de producción Vite ni pruebas de navegador. En PostgreSQL las 38 pruebas T24 figuran satisfactorias en el reporte. Las suites se superponen y no se suman; las omitidas no son aprobadas. No se acredita cobertura porcentual de código. La única falla observada en las tres suites backend es `test_respuestas_coinciden_con_el_contrato`, por falta de `referencia_plantilla` en el catálogo. Los demás defectos conocidos permanecen abiertos aunque no generen fallos en las pruebas actuales.

### 5.5 Referencias y evidencia documental

Base: Alcance_Modulo4_UDINT_v0.3.docx, blob 1e0a6aff25bd6a933b6e7efd9065d2a94c9b0d93, recuperado de consolidacion-equipo4 en f2cfd7f9f079aec2899a3b70a83aadeec7978716. Asignación Equipo_04_Capturista_Evidencia_COMPLETO.docx, secciones 2–4 y 7–8; requerimientos v0.4; memoria de continuidad v1.3, secciones 0 y 24–28; confirmación de Héctor de aprobación de los cuatro integrantes. Minuta/matriz/catálogo/modelo/plan v0.4 y OpenAPI v1.3.1 como antecedentes.

Fuentes adicionales: paquete `Equipo04_Documentacion_Final.zip`, en particular [reporte de pruebas](04_Reporte_de_Pruebas.md), [limitaciones](05_Limitaciones_y_Trabajo_Futuro.md) y [salidas originales](evidencias/); mensajes de Juan Francisco sobre el cierre de PR y corrección de ubicaciones. Cortes consultados previamente: central `b65f840ecd48aae4a414d1a37a7d4cb45f50adfa`, E4 `a84a75cfc1b829139c96e7f216a59b9c189de0f5`. No se ejecutaron pruebas nuevas para redactar este documento ni se modificó GitHub o SQL.
