# Compatibilidad E5 — rama demo-equipo4

Capa propia de la demostración E4, no atribuida al router original E5. Se conservan los siete JSON originales y su licencia CC BY-SA 4.0 y atribución. La correspondencia V1 se establece al inicializar a partir del paquete disponible; no certifica su historial anterior.

## Inicialización explícita

Con respaldo previo y PostgreSQL udint_demo en el servicio db:

    docker compose exec -T backend python -m app.services.plantillas_compat_demo

La operación es transaccional, idempotente si el contenido coincide, no crea versiones y rechaza conflictos sin sobrescribir definiciones no vacías. En una instalación nueva se debe repetir después de las migraciones. No se ejecuta automáticamente al iniciar.

## Activación

El compose de demostración lee PLANTILLAS_URL del .env (vacío por defecto). Tras inicializar, configurar PLANTILLAS_URL=http://127.0.0.1:8000/api/v1/plantillas y recrear solo backend. No borrar volúmenes. Para pruebas automatizadas mantener PLANTILLAS_URL y EQUIPO5_API_URL vacíos salvo pruebas específicas.

Rutas GET /api/v1/plantillas, /{id}, /{id}/versiones/{version}. Identificador público: slug original. Versiones: numero_version. El detalle lee la versión mayor; si falta su definición, devuelve 404, no usa otra versión. El histórico recupera la versión exacta aunque la plantilla esté inactiva. Listado omite definiciones vigentes incompletas. Se usa autorización humana E4 (ADMINISTRADOR/CAPTURISTA), sin alterar el endpoint original E5.

La llamada HTTP interna al mismo backend es apropiada para esta demostración de baja concurrencia; requiere revisar capacidad y arquitectura antes de un despliegue institucional. La capa no administra versiones, ni garantiza inmutabilidad frente a cambios SQL externos. Pruebas de compatibilidad PostgreSQL aislado: tests/capturista/test_plantillas_compat_demo.py. El flujo E4 de demostración fue comprobado en Codespaces el 8 de diciembre de 2026: siete definiciones V1 inicializadas; alta de evidencia 12 con plantilla correo V1, edición a versión de evidencia 2, preservación de referencia y valores múltiples; ante indisponibilidad simulada, lectura conservada y edición rechazada con HTTP 409 PLANTILLA_HISTORICA_NO_DISPONIBLE, sin cambios de versión ni custodia. Regresión E4 PostgreSQL: 182 pruebas aprobadas, incluida la compatibilidad. Véase el [reporte final](../05_pruebas/04_Reporte_de_Pruebas.md). No acredita homologación con un servicio E5 externo independiente.
