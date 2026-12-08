# Inventario de limpieza y checklist de integración E4

Versión 0.1 — 07/12/2026. Corte inspeccionado: 703db527ae21aee56a374962a0804f400382d316. Rama consolidacion-equipo4. T24 v0.6. Documento de trabajo, no certificación de aceptación.

## 1. Inventario T24

| Conservar | Copia candidata a retiro | Condición |
|---|---|---|
| frontend/src/modules/capturista/components/GrafoRelaciones.jsx y lib/geometriaGrafo.mjs | frontend/src/components/GrafoRelaciones.jsx | Sin importaciones detectadas en los archivos frontend del corte; comprobar central y build |
| backend/tests/capturista/test_relaciones.py | tests/test_relaciones.py | Conservar cobertura, ejecutar suite definitiva |
| backend/tests/capturista/test_relaciones.py | backend/test/capturista/test_relaciones.py | Las cinco funciones antiguas tienen correspondencia nominal; comparar aserciones y ejecutar |
| backend/app/routers/relaciones.py | backend/app/capturista/routers/relaciones.py | No retirar mientras main monte app.capturista; homologar seguridad, servicios y montaje |
| frontend/tests/geometriaGrafo.test.mjs | — | Conservar y ejecutar node --test |
| docs/04_integracion/NOTAS_TAREA24_RF0406.md | — | Conservar trazabilidad |

## 2. Inventario compartido (requiere validación de responsables)

- Juan: app/capturista/database.py, models.py, seguridad.py, config.py, respuestas.py y app/seguridad.py: homologar infraestructura central y servicios acordados. No eliminar el paquete activo. Verificar catálogo y semilla utilizados por fixtures.
- Arturo: app/capturista/schemas.py, routers/evidencias.py y archivos.py, services/almacenamiento.py, custodia.py, plantillas.py, serializacion.py, validacion.py; comparar con candidatos externos y servicios prefijados definitivos. No asumir equivalencia por nombre.
- Juan y Arturo: routers/casos_asignados.py e integracion.py del paquete antiguo deben tener sustitutos funcionales antes de retiro. Confirmar ubicación de config/respuestas.
- Equipo: backend/test/ y tests/ contienen suites y auxiliares anteriores, incluidos tests de Arturo que no se han trasladado. No borrar en bloque. Comparar funciones y aserciones, fixtures, datos y cobertura del plan v0.4. Evitar recolección duplicada.
- Moi: DetalleEvidenciaPanel.jsx importa FormularioEntidadDinamico.jsx y capturistaApi.js; estos últimos usan cliente vigente directamente o indirectamente. No hay importación detectada del panel anterior en otros archivos frontend inspeccionados. Verificar equivalencias y referencias externas antes de retirar los tres. Conservar api/cliente.js.
- OpenAPI oficial: docs/04_integracion/openapi_eq04.json. Comparar copia app/capturista/openapi_eq04.json y referencias antes de retiro.
- Observaciones del corte: CapturistaPage.jsx importa pages/ListaCasos.jsx, ausente del árbol; existe pages/CasosAsignados.jsx. No hay package.json en el árbol exclusivo inspeccionado. Comunicar a Moi; verificar build sobre infraestructura central.
- No se han borrado archivos. Inventario basado en árbol completo e imports frontend y montaje principal; no constituye análisis exhaustivo de referencias dinámicas, documentación, scripts ni repositorio central.

## 3. Checklist de integración (todos pendientes salvo evidencia indicada)

### G1. Arquitectura y dependencias — Juan, Arturo, Moi, Héctor
- [x] Rama consolidacion-equipo4 creada y T24 trasladada.
- [ ] Un solo montaje de cinco routers E4, prefijo /api/v1/capturista; E5 conserva sus rutas; frontend /evidencias.
- [ ] Base/get_db, modelos institucionales, JWT E2 y seguridad compartidos; ningún modelo/tabla duplicado.
- [ ] Servicios evidencias_seguridad/custodia/validacion/plantillas/serializacion importables; ubicación config/respuestas acordada.
- [ ] Fixtures definitivos aislados, catálogo local explícito y sin recolección duplicada.

### G2. Contrato y seguridad — equipo
- [ ] Validar OpenAPI v1.3.0 contra rutas montadas, esquemas, errores y envoltorios, CORS X-Hash-SHA256.
- [ ] Sincronizar acuerdo H24-05 de baja de relación con extremo inactivo, detalle humano y grafo activo; no cambiar unilateralmente SQL ni contrato.
- [ ] E2 identidad vigente, roles contextuales, casos cerrados/en pausa, 401/403/409, revocación y alcance E9; E10 no habilitado.
- [ ] Resolver hallazgos A/MO/AT24 vigentes con evidencia; homologar E5 histórico exacto, sin respaldo silencioso ni metadatos inventados.
- [ ] Confirmar política etiquetas globales y serialización posterior al commit.

### G3. Backend y PostgreSQL — equipo
- [ ] Entorno desechable, migraciones aprobadas, conexiones independientes, lock_timeout y statement_timeout; nunca BD grupal/productiva.
- [ ] Ejecutar suite consolidada, incluidas 27 funciones/34 casos previstos T24; registrar resultados reales, skips y fallos.
- [ ] Probar concurrencia determinista, unicidad, caso/asignación/evidencia, rollback, custodia/bitácora y persistencia IP INET.
- [ ] Adjuntos, tamaño, firmas, SHA-256, compensación de disco, permisos y descargas.
- [ ] Grafo SQL de snapshot único, nodos aislados y exclusión de aristas históricas; revisar plan de consulta.

### G4. Frontend — Moi y Héctor
- [x] Siete comprobaciones de geometría lógica ejecutadas en aislado JS con aserciones equivalentes; no equivale a node --test ni build.
- [ ] Ejecutar node --test tests/geometriaGrafo.test.mjs desde frontend.
- [ ] Build en infraestructura válida; verificar imports, cliente, sesión, montaje /evidencias y rutas.
- [ ] Pruebas de navegador y aceptación: altas/ediciones, archivos, búsqueda, etiquetas, grafo vacío/aislado/múltiple, retirada histórica, accesibilidad y permisos.

### G5. Limpieza — equipo
- [ ] Inventario aprobado por responsables; comprobar referencias estáticas y dinámicas, cobertura y central.
- [ ] Conservar historial Git; retirar únicamente copias verificadas en commits separados.
- [ ] Repetir colección de pruebas, backend, build y aceptación tras limpieza.

### G6. Entrega — Juan y equipo
- [ ] Evidencias de pruebas: ID, variante, commit, fecha, entorno, comando, datos ficticios, esperado/obtenido, resultado y defecto.
- [ ] Actualizar notas, matriz, minuta, manuales y memoria de continuidad según implementación verificada.
- [ ] Comparar con rama central actualizada, revisar conflictos y alcance; conservar migración aprobada.
- [ ] Aprobar PR por equipo; sin merge/force push ni cambios al central antes de autorización.

## 4. Criterio de salida

No aprobar PR definitivo si existen bloqueos de compilación, montaje, seguridad, integridad, custodia, contrato o pruebas críticas sin resolver. Un skip no es una prueba superada. Registrar explícitamente excepciones aceptadas por el equipo. No se ha ejecutado pytest, PostgreSQL ni build en este inventario.
