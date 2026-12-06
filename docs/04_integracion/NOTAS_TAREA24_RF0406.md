# Tarea 24 — Candidato RF-04.06 v0.2

**Estado:** código candidato publicado para revisión e integración, NO desplegado. 6 de diciembre de 2026.

Base: router individual `f045e19c073dcb04cf7281df7503f6055bf5ff54`, pruebas `c1667f34ba4ed34d6cdb9b2b5cf1673292e8f0d3`, grafo `d3ca38de61f966276caccbd8595b1017cfef43bc` de la rama integracion-equipo4. Se preservan las seis operaciones propias: tipos-relacion, alta/baja de relación, grafo, asignación/retirada de etiqueta; GET /etiquetas pertenece al router compartido de evidencias y queda pendiente de política de visibilidad.

## Cambios
- Verificar autorización compartida antes de mutar; bloquear evidencias de forma ordenada y volver a comprobar estado y permisos. Rechazar escritura de etiquetas sobre evidencias inactivas.
- Conservar índice SQL aprobado; traducir conflictos de unicidad conocidos a 409, no ocultar otros fallos SQL. Una colisión concurrente en creación del nombre de etiqueta puede exigir reintento.
- Guardar mutaciones, custodia y auditoría en una transacción; revertir ante fallo. Alta y baja de relación registran ambos extremos; baja conserva antes/después y motivo limpio. Se permite limpiar una relación existente si un extremo fue dado de baja, siempre que el caso admita escritura (propuesta técnica a revisar).
- Grafo filtra ambos extremos activos del caso, orden estable, auditoría de lectura sin copiar atributos sensibles. UI descarta aristas huérfanas, maneja vacío y nodo único, mantiene navegación, permite Enter/Espacio y usa marcador SVG único.
- Se conserva versión de evidencia en operaciones de relaciones/etiquetas; no modifica la decisión pendiente de carga de archivos.
- Conserva formato ok/data/mensaje y rutas del OpenAPI. La normalización/validación de campos compartida continúa en los servicios de Arturo.

## Dependencias obligatorias antes de integrar

1. Juan: adaptar app.seguridad (UsuarioActual, obtener_usuario_actual, verificar_lectura, verificar_escritura) a auth_jwt de E1/E2; lectura ADMINISTRADOR global o CAPTURISTA asignado activo, escritura ADMINISTRADOR global o CAPTURISTA con rol contextual CAPTURISTA, solo ABIERTO/EN INVESTIGACION. El router excluye CONSULTOR/SERVICIO/INVESTIGADOR como roles generales, pero NO sustituye la comprobación de asignación/estatus compartida. **No conectar al backend con la antigua seguridad:** no aplica completamente los acuerdos. Coordinar bloqueo/revalidación de casos/asignaciones con las demás mutaciones para evitar carreras de autorización. No habilitar acceso delegado a estas rutas.
2. Arturo: homologar modelos, schemas, helper obtener_evidencia, ok, registrar_movimiento/registrar_bitacora, relacion_a_dict y validacion con backend central. El router independiente conserva esas interfaces de trabajo; adaptar imports y montaje según E1, no duplicar modelos o servicios.
3. Moisés: conservar estiloTipo y contrato grafo/onAbrir del componente. Incorporar en la estructura central frontend/src/modules. No sustituye los controles de permiso de la UI.
4. Pendiente E7: consultas directas y máscaras. No otorgar acceso a CONSULTOR. Catálogo global GET /etiquetas y no inferencia por nombres pendientes. Pendiente E3: lecturas sensibles específicas; no modificar aquí.
5. Validar PostgreSQL real con índice uk_rel_activa aprobado, concurrencia (PI-08), atomicidad (PI-10), autorización (PU-31/32/33), grafo (PU-40/PA-15). Las pruebas publicadas reutilizan fixtures históricos cliente, crear, sesion_bd; Juan deberá adaptar identidad y semilla a E2, sin usar encabezados antiguos en producción.

## Verificación
Se conservan casos originales y se añaden siete escenarios de regresión (ambos extremos/realta, motivo limpio, bajas, caso ajeno, auditoría, rollback de relación y etiqueta). Los casos nuevos no certifican ejecución. La prueba PostgreSQL concurrente y la UI integrada siguen pendientes; no reemplazar el plan de pruebas por resultados supuestos.

Archivos candidatos: backend/app/routers/relaciones.py, frontend/src/components/GrafoRelaciones.jsx, tests/test_relaciones.py. No son una aplicación autónoma. No se modifican repositorios de integración, SQL, seguridad de Juan ni servicios de Arturo.
