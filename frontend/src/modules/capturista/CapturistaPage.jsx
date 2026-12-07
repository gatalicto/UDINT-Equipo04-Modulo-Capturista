import { useEffect, useMemo, useState } from 'react';
import GrafoRelaciones from '../../components/GrafoRelaciones';
import {
  getDevAuthConfig,
  setDevAuthConfig,
  listarCasosAsignados,
  listarTiposEntidad,
  listarEtiquetas,
  listarTiposRelacion,
  buscarEvidencias,
  obtenerResumenCaso,
  obtenerGrafoCaso,
  obtenerEstadisticas,
} from './services/capturistaApi';
import FormularioEntidadDinamico from './components/FormularioEntidadDinamico';
import DetalleEvidenciaPanel from './components/DetalleEvidenciaPanel';

const ESTATUS_LECTURA = new Set(['EN PAUSA', 'CERRADO']);

export default function CapturistaPage() {
  // Configuración provisional Equipo 1 (JWT_AUTH_ENABLED=false)
  const [devAuth, setDevAuth] = useState(() => getDevAuthConfig());

  // Vista superior: 'operacion' | 'estadisticas'
  const [vistaGlobal, setVistaGlobal] = useState('operacion');

  // Catálogos y casos
  const [casos, setCasos] = useState([]);
  const [filtroCasoQ, setFiltroCasoQ] = useState('');
  const [filtroCasoEstatus, setFiltroCasoEstatus] = useState('');
  const [casoActivoId, setCasoActivoId] = useState(null);

  const [tiposEntidad, setTiposEntidad] = useState([]);
  const [catalogoEtiquetas, setCatalogoEtiquetas] = useState([]);
  const [tiposRelacion, setTiposRelacion] = useState([]);

  // Datos del caso seleccionado
  const [resumenCaso, setResumenCaso] = useState(null);
  const [evidenciasData, setEvidenciasData] = useState({
    total: 0,
    page: 1,
    limit: 20,
    items: [],
  });
  const [grafoCaso, setGrafoCaso] = useState({ nodos: [], aristas: [] });

  // Filtros de evidencias (fecha_obtencion)
  const [filtrosEv, setFiltrosEv] = useState({
    q: '',
    tipo: '',
    etiqueta: '',
    desde: '',
    hasta: '',
    con_archivo: '',
    incluir_bajas: false,
    page: 1,
    limit: 20,
  });

  // Sub-vista del caso: 'lista' | 'grafo'
  const [subVistaCaso, setSubVistaCaso] = useState('lista');
  const [mostrarFormNueva, setMostrarFormNueva] = useState(false);
  const [evidenciaSeleccionadaId, setEvidenciaSeleccionadaId] = useState(null);

  // Estadísticas (solo ADMINISTRADOR)
  const [stats, setStats] = useState(null);
  const [statsFiltros, setStatsFiltros] = useState({ id_caso: '', desde: '', hasta: '' });

  const [cargando, setCargando] = useState(false);
  const [errorGlobal, setErrorGlobal] = useState('');

  const esAdmin = devAuth.rol === 'ADMINISTRADOR';

  const casoActivo = useMemo(
    () => casos.find((c) => c.id_caso === casoActivoId) || null,
    [casos, casoActivoId]
  );

  // Reglas de autorización:
  // - EN PAUSA / CERRADO => solo lectura incluso para ADMINISTRADOR
  // - ADMINISTRADOR => escribe en ABIERTO / EN INVESTIGACION
  // - CAPTURISTA => escribe solo si tiene asignación activa como CAPTURISTA
  const esCasoSoloLectura = casoActivo ? ESTATUS_LECTURA.has(casoActivo.estatus) : true;
  const tieneRolCapturistaEnCaso = Boolean(
    casoActivo?.roles_en_caso?.includes('CAPTURISTA')
  );
  const puedeEscribir = Boolean(
    casoActivo && !esCasoSoloLectura && (esAdmin || tieneRolCapturistaEnCaso)
  );
  const puedeVerSensible = Boolean(esAdmin || tieneRolCapturistaEnCaso);

  const actualizarDevAuth = (parcial) => {
    const nuevo = { ...devAuth, ...parcial };
    setDevAuth(nuevo);
    setDevAuthConfig(nuevo);
    if (nuevo.rol !== 'ADMINISTRADOR' && vistaGlobal === 'estadisticas') {
      setVistaGlobal('operacion');
    }
  };

  // Cargar catálogos y casos asignados
  const cargarInicial = async () => {
    setCargando(true);
    setErrorGlobal('');
    try {
      const listaCasos = await listarCasosAsignados({
        q: filtroCasoQ,
        estatus: filtroCasoEstatus,
      });
      setCasos(Array.isArray(listaCasos) ? listaCasos : []);

      if (listaCasos?.length > 0) {
        const sigueExistiendo = listaCasos.some((c) => c.id_caso === casoActivoId);
        if (!sigueExistiendo) {
          setCasoActivoId(listaCasos[0].id_caso);
        }
      } else {
        setCasoActivoId(null);
      }

      const [tipos, etiqs, rels] = await Promise.all([
        listarTiposEntidad().catch(() => []),
        listarEtiquetas().catch(() => []),
        listarTiposRelacion().catch(() => []),
      ]);
      setTiposEntidad(Array.isArray(tipos) ? tipos : []);
      setCatalogoEtiquetas(Array.isArray(etiqs) ? etiqs : []);
      setTiposRelacion(Array.isArray(rels) ? rels : []);
    } catch (err) {
      setErrorGlobal(err.message || 'Acceso denegado o error al consultar casos.');
      setCasos([]);
      setCasoActivoId(null);
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarInicial();
  }, [devAuth.rol, devAuth.userId, devAuth.enabled, filtroCasoEstatus]);

  // Cargar evidencias, resumen y grafo del caso seleccionado
  const cargarDatosCaso = async () => {
    if (!casoActivoId) return;
    setErrorGlobal('');
    try {
      const [evRes, resRes, grafoRes] = await Promise.all([
        buscarEvidencias(casoActivoId, filtrosEv),
        obtenerResumenCaso(casoActivoId).catch(() => null),
        obtenerGrafoCaso(casoActivoId).catch(() => ({ nodos: [], aristas: [] })),
      ]);
      setEvidenciasData(
        evRes || { total: 0, page: 1, limit: filtrosEv.limit, items: [] }
      );
      setResumenCaso(resRes);
      setGrafoCaso(grafoRes || { nodos: [], aristas: [] });
    } catch (err) {
      setErrorGlobal(err.message || 'No se pudieron cargar las evidencias del caso.');
    }
  };

  useEffect(() => {
    setMostrarFormNueva(false);
    setEvidenciaSeleccionadaId(null);
    cargarDatosCaso();
  }, [casoActivoId, filtrosEv, devAuth.rol, devAuth.userId]);

  // Cargar estadísticas solo si ADMINISTRADOR
  const cargarEstadisticas = async () => {
    if (!esAdmin) return;
    setErrorGlobal('');
    try {
      const data = await obtenerEstadisticas(statsFiltros);
      setStats(data);
    } catch (err) {
      setErrorGlobal(err.message || 'No se pudieron obtener las estadísticas.');
    }
  };

  useEffect(() => {
    if (vistaGlobal === 'estadisticas' && esAdmin) {
      cargarEstadisticas();
    }
  }, [vistaGlobal, esAdmin]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-5">
      {/* Barra superior: Título + Selector Provisional de Rol (Equipo 1) */}
      <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-slate-100">
            Módulo Capturista de Evidencias
          </h1>
          <p className="text-xs text-slate-400">
            Gestión de entidades OSINT, archivos SHA-256, relaciones y cadena de custodia
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 bg-slate-950 border border-slate-800 rounded px-2.5 py-1.5">
            <span className="text-slate-400 font-mono">Dev Auth E1:</span>
            <input
              type="number"
              min={1}
              value={devAuth.userId}
              onChange={(e) => actualizarDevAuth({ userId: e.target.value })}
              className="w-14 bg-slate-900 border border-slate-700 rounded px-1.5 py-0.5 text-slate-100 font-mono"
              title="X-Dev-User-Id"
            />
            <select
              value={devAuth.rol}
              onChange={(e) => actualizarDevAuth({ rol: e.target.value })}
              className="bg-slate-900 border border-slate-700 rounded px-2 py-0.5 text-cyan-300 font-semibold"
              title="X-Dev-Rol"
            >
              <option value="ADMINISTRADOR">ADMINISTRADOR</option>
              <option value="CAPTURISTA">CAPTURISTA</option>
              <option value="INVESTIGADOR">INVESTIGADOR</option>
              <option value="CONSULTOR">CONSULTOR</option>
            </select>
          </div>

          {esAdmin && (
            <div className="flex rounded overflow-hidden border border-slate-700">
              <button
                type="button"
                onClick={() => setVistaGlobal('operacion')}
                className={`px-3 py-1.5 font-semibold ${
                  vistaGlobal === 'operacion'
                    ? 'bg-cyan-600 text-white'
                    : 'bg-slate-950 text-slate-400'
                }`}
              >
                Casos y Evidencias
              </button>
              <button
                type="button"
                onClick={() => setVistaGlobal('estadisticas')}
                className={`px-3 py-1.5 font-semibold ${
                  vistaGlobal === 'estadisticas'
                    ? 'bg-cyan-600 text-white'
                    : 'bg-slate-950 text-slate-400'
                }`}
              >
                Estadísticas Globales
              </button>
            </div>
          )}
        </div>
      </div>

      {errorGlobal && (
        <div className="p-3.5 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-200 text-xs">
          {errorGlobal}
        </div>
      )}

      {/* VISTA ESTADÍSTICAS (EXCLUSIVA ADMINISTRADOR) */}
      {vistaGlobal === 'estadisticas' && esAdmin ? (
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 space-y-4">
          <div className="flex flex-wrap items-end justify-between gap-3 border-b border-slate-800 pb-3">
            <div>
              <h2 className="text-base font-semibold text-cyan-400">
                Estadísticas Administrativas de Captura
              </h2>
              <p className="text-xs text-slate-400">
                Acceso restringido al rol ADMINISTRADOR (basado en fecha de registro)
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <input
                type="date"
                value={statsFiltros.desde}
                onChange={(e) =>
                  setStatsFiltros((p) => ({ ...p, desde: e.target.value }))
                }
                className="bg-slate-950 border border-slate-700 rounded px-2.5 py-1 text-slate-100"
              />
              <input
                type="date"
                value={statsFiltros.hasta}
                onChange={(e) =>
                  setStatsFiltros((p) => ({ ...p, hasta: e.target.value }))
                }
                className="bg-slate-950 border border-slate-700 rounded px-2.5 py-1 text-slate-100"
              />
              <button
                type="button"
                onClick={cargarEstadisticas}
                className="px-3 py-1 rounded bg-cyan-600 hover:bg-cyan-500 text-white font-semibold"
              >
                Filtrar
              </button>
            </div>
          </div>

          {stats && (
            <div className="space-y-4 text-xs">
              <div className="p-4 rounded bg-slate-950 border border-slate-800 inline-block">
                <span className="text-slate-400 block">Total de evidencias activas</span>
                <span className="text-2xl font-bold text-cyan-400">
                  {stats.total_evidencias}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-slate-950/60 border border-slate-800 rounded p-4">
                  <h3 className="font-semibold text-slate-300 mb-2">Por tipo de entidad</h3>
                  <ul className="space-y-1.5">
                    {(stats.por_tipo_entidad || []).map((item) => (
                      <li
                        key={item.tipo}
                        className="flex justify-between border-b border-slate-800/70 pb-1"
                      >
                        <span className="text-slate-300">{item.tipo}</span>
                        <span className="font-mono text-cyan-400">{item.cantidad}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="bg-slate-950/60 border border-slate-800 rounded p-4">
                  <h3 className="font-semibold text-slate-300 mb-2">Por capturista</h3>
                  <ul className="space-y-1.5">
                    {(stats.por_capturista || []).map((cap) => (
                      <li
                        key={cap.id_capturista}
                        className="flex justify-between border-b border-slate-800/70 pb-1"
                      >
                        <span className="text-slate-300">{cap.nombre}</span>
                        <span className="font-mono text-slate-200">
                          {cap.capturas} capturas • {cap.archivos_sha256} SHA-256
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      ) : (
        /* VISTA OPERATIVA: CASOS ASIGNADOS + EVIDENCIAS + GRAFO */
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          {/* Columna izquierda: Casos asignados */}
          <aside className="lg:col-span-4 space-y-3">
            <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
              <h2 className="text-sm font-semibold text-cyan-400">
                {esAdmin ? 'Todos los Casos (Admin)' : 'Mis Casos Asignados'}
              </h2>

              <div className="flex gap-2">
                <input
                  type="text"
                  value={filtroCasoQ}
                  onChange={(e) => setFiltroCasoQ(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && cargarInicial()}
                  placeholder="Folio o título..."
                  className="w-full bg-slate-950 border border-slate-700 rounded px-2.5 py-1.5 text-xs text-slate-100"
                />
                <select
                  value={filtroCasoEstatus}
                  onChange={(e) => setFiltroCasoEstatus(e.target.value)}
                  className="bg-slate-950 border border-slate-700 rounded px-2 py-1.5 text-xs text-slate-100"
                >
                  <option value="">Todos</option>
                  <option value="ABIERTO">ABIERTO</option>
                  <option value="EN INVESTIGACION">EN INVESTIGACION</option>
                  <option value="EN PAUSA">EN PAUSA</option>
                  <option value="CERRADO">CERRADO</option>
                </select>
              </div>

              {cargando ? (
                <p className="text-xs text-slate-400 py-4">Cargando casos...</p>
              ) : casos.length === 0 ? (
                <p className="text-xs text-slate-400 py-4">
                  No hay casos disponibles para este rol o filtro.
                </p>
              ) : (
                <div className="space-y-2 max-h-[65vh] overflow-y-auto pr-1">
                  {casos.map((c) => {
                    const activo = c.id_caso === casoActivoId;
                    const bloqueado = ESTATUS_LECTURA.has(c.estatus);
                    return (
                      <button
                        key={c.id_caso}
                        type="button"
                        onClick={() => setCasoActivoId(c.id_caso)}
                        className={`w-full text-left p-3 rounded-md border transition ${
                          activo
                            ? 'bg-cyan-950/40 border-cyan-500'
                            : 'bg-slate-950/70 border-slate-800 hover:border-slate-700'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2 text-[11px] font-mono">
                          <span className="text-cyan-400 font-semibold">{c.numero_caso}</span>
                          <span
                            className={`px-1.5 py-0.5 rounded ${
                              bloqueado
                                ? 'bg-amber-950 text-amber-300 border border-amber-800'
                                : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                            }`}
                          >
                            {c.estatus}
                          </span>
                        </div>
                        <p className="text-xs font-medium text-slate-100 mt-1 line-clamp-2">
                          {c.titulo}
                        </p>
                        <div className="flex items-center justify-between text-[11px] text-slate-400 mt-2">
                          <span>
                            Roles:{' '}
                            {c.roles_en_caso?.length
                              ? c.roles_en_caso.join(', ')
                              : esAdmin
                              ? 'Global Admin'
                              : 'Sin rol'}
                          </span>
                          <span>{c.total_evidencias} evidencias</span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </aside>

          {/* Columna derecha: Espacio de trabajo del caso */}
          <section className="lg:col-span-8 space-y-4">
            {!casoActivo ? (
              <div className="bg-slate-900 border border-slate-800 rounded-lg p-8 text-center text-sm text-slate-400">
                Selecciona un caso autorizado para consultar o capturar evidencias.
              </div>
            ) : (
              <>
                {/* Banner de estatus y permisos */}
                <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <span className="text-xs font-mono text-cyan-400">
                        {casoActivo.numero_caso} • {casoActivo.categoria_delito}
                      </span>
                      <h2 className="text-base font-semibold text-slate-100">
                        {casoActivo.titulo}
                      </h2>
                    </div>

                    {puedeEscribir && (
                      <button
                        type="button"
                        onClick={() => {
                          setEvidenciaSeleccionadaId(null);
                          setMostrarFormNueva((v) => !v);
                        }}
                        className="px-3.5 py-1.5 rounded text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white"
                      >
                        {mostrarFormNueva ? 'Cerrar formulario' : '+ Nueva Evidencia'}
                      </button>
                    )}
                  </div>

                  {!puedeEscribir && (
                    <div className="p-2.5 rounded bg-amber-950/50 border border-amber-800 text-amber-200 text-xs">
                      {esCasoSoloLectura
                        ? `Modo solo lectura: el expediente se encuentra en estatus ${casoActivo.estatus} (ni los administradores pueden modificarlo).`
                        : 'Modo solo lectura: no cuentas con asignación activa como CAPTURISTA en este expediente.'}
                    </div>
                  )}

                  {resumenCaso && (
                    <div className="grid grid-cols-3 gap-2 pt-1 text-xs">
                      <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
                        <span className="text-slate-400 block">Evidencias activas</span>
                        <span className="text-base font-bold text-slate-100">
                          {resumenCaso.total_evidencias}
                        </span>
                      </div>
                      <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
                        <span className="text-slate-400 block">Archivos SHA-256</span>
                        <span className="text-base font-bold text-slate-100">
                          {resumenCaso.total_archivos}
                        </span>
                      </div>
                      <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
                        <span className="text-slate-400 block">Relaciones</span>
                        <span className="text-base font-bold text-slate-100">
                          {resumenCaso.total_relaciones}
                        </span>
                      </div>
                    </div>
                  )}
                </div>

                {/* Formulario de alta dinámica */}
                {mostrarFormNueva && puedeEscribir && (
                  <FormularioEntidadDinamico
                    idCaso={casoActivo.id_caso}
                    tiposEntidad={tiposEntidad}
                    onGuardado={(nueva) => {
                      setMostrarFormNueva(false);
                      cargarDatosCaso();
                      if (nueva?.id_evidencia) {
                        setEvidenciaSeleccionadaId(nueva.id_evidencia);
                      }
                    }}
                    onCancelar={() => setMostrarFormNueva(false)}
                  />
                )}

                {/* Panel de detalle de evidencia */}
                {evidenciaSeleccionadaId && (
                  <DetalleEvidenciaPanel
                    idEvidencia={evidenciaSeleccionadaId}
                    idCaso={casoActivo.id_caso}
                    puedeEscribir={puedeEscribir}
                    puedeVerSensible={puedeVerSensible}
                    tiposEntidad={tiposEntidad}
                    evidenciasCaso={evidenciasData.items || []}
                    catalogoEtiquetas={catalogoEtiquetas}
                    tiposRelacion={tiposRelacion}
                    onCerrar={() => setEvidenciaSeleccionadaId(null)}
                    onActualizado={cargarDatosCaso}
                    onSeleccionarOtraEvidencia={(nuevoId) =>
                      setEvidenciaSeleccionadaId(nuevoId)
                    }
                  />
                )}

                {/* Selector Lista vs Grafo de Relaciones */}
                <div className="flex items-center justify-between">
                  <div className="flex gap-1.5">
                    <button
                      type="button"
                      onClick={() => setSubVistaCaso('lista')}
                      className={`px-3 py-1.5 rounded text-xs font-semibold ${
                        subVistaCaso === 'lista'
                          ? 'bg-cyan-600 text-white'
                          : 'bg-slate-900 text-slate-400 border border-slate-800'
                      }`}
                    >
                      Evidencias ({evidenciasData.total})
                    </button>
                    <button
                      type="button"
                      onClick={() => setSubVistaCaso('grafo')}
                      className={`px-3 py-1.5 rounded text-xs font-semibold ${
                        subVistaCaso === 'grafo'
                          ? 'bg-cyan-600 text-white'
                          : 'bg-slate-900 text-slate-400 border border-slate-800'
                      }`}
                    >
                      Grafo de Relaciones ({grafoCaso.nodos?.length || 0})
                    </button>
                  </div>
                </div>

                {subVistaCaso === 'grafo' ? (
                  <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
                    <p className="text-xs text-slate-400 mb-2">
                      Haz clic en cualquier nodo del grafo para abrir su detalle, archivos y custodia.
                    </p>
                    <GrafoRelaciones
                      grafo={grafoCaso}
                      onAbrir={(idEv) => setEvidenciaSeleccionadaId(idEv)}
                    />
                  </div>
                ) : (
                  <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
                    {/* Filtros de búsqueda (fecha_obtencion, tipo, etiqueta, texto) */}
                    <div className="grid grid-cols-1 sm:grid-cols-3 md:grid-cols-6 gap-2 text-xs">
                      <input
                        type="text"
                        value={filtrosEv.q}
                        onChange={(e) =>
                          setFiltrosEv((p) => ({ ...p, q: e.target.value, page: 1 }))
                        }
                        placeholder="Buscar valor/fuente..."
                        className="sm:col-span-2 bg-slate-950 border border-slate-700 rounded px-2.5 py-1.5 text-slate-100"
                      />
                      <select
                        value={filtrosEv.tipo}
                        onChange={(e) =>
                          setFiltrosEv((p) => ({ ...p, tipo: e.target.value, page: 1 }))
                        }
                        className="bg-slate-950 border border-slate-700 rounded px-2 py-1.5 text-slate-100"
                      >
                        <option value="">Todos los tipos</option>
                        {tiposEntidad.map((t) => (
                          <option key={t.clave} value={t.clave}>
                            {t.nombre}
                          </option>
                        ))}
                      </select>
                      <input
                        type="date"
                        value={filtrosEv.desde}
                        onChange={(e) =>
                          setFiltrosEv((p) => ({ ...p, desde: e.target.value, page: 1 }))
                        }
                        title="Fecha obtención desde"
                        className="bg-slate-950 border border-slate-700 rounded px-2 py-1.5 text-slate-100"
                      />
                      <input
                        type="date"
                        value={filtrosEv.hasta}
                        onChange={(e) =>
                          setFiltrosEv((p) => ({ ...p, hasta: e.target.value, page: 1 }))
                        }
                        title="Fecha obtención hasta"
                        className="bg-slate-950 border border-slate-700 rounded px-2 py-1.5 text-slate-100"
                      />
                      <label className="flex items-center gap-1.5 text-slate-300 px-1">
                        <input
                          type="checkbox"
                          checked={filtrosEv.incluir_bajas}
                          onChange={(e) =>
                            setFiltrosEv((p) => ({
                              ...p,
                              incluir_bajas: e.target.checked,
                              page: 1,
                            }))
                          }
                        />
                        Ver bajas
                      </label>
                    </div>

                    {/* Lista paginada */}
                    <div className="space-y-2">
                      {(evidenciasData.items || []).length === 0 ? (
                        <p className="text-xs text-slate-400 py-6 text-center">
                          No hay evidencias que coincidan con los filtros actuales.
                        </p>
                      ) : (
                        evidenciasData.items.map((ev) => (
                          <div
                            key={ev.id_evidencia}
                            onClick={() => setEvidenciaSeleccionadaId(ev.id_evidencia)}
                            className={`p-3 rounded border cursor-pointer transition flex flex-wrap items-center justify-between gap-2 ${
                              evidenciaSeleccionadaId === ev.id_evidencia
                                ? 'bg-cyan-950/30 border-cyan-500'
                                : 'bg-slate-950/60 border-slate-800 hover:border-slate-700'
                            } ${!ev.activo ? 'opacity-60' : ''}`}
                          >
                            <div className="space-y-1">
                              <div className="flex flex-wrap items-center gap-2 text-[11px]">
                                <span className="font-mono px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300">
                                  {ev.tipo?.clave}
                                </span>
                                <span className="font-mono text-slate-400">
                                  #{ev.id_evidencia} • v{ev.version}
                                </span>
                                {ev.total_archivos > 0 && (
                                  <span className="text-emerald-400">
                                    📎 {ev.total_archivos} archivo(s)
                                  </span>
                                )}
                                {ev.pendiente_archivo && ev.activo && (
                                  <span className="text-amber-400">⚠ Falta archivo</span>
                                )}
                              </div>
                              <p className="text-sm font-medium text-slate-100 break-all">
                                {ev.valor_principal}
                              </p>
                              <p className="text-[11px] text-slate-400">
                                Fuente: {ev.fuente} • Herramienta: {ev.herramienta}
                              </p>
                            </div>

                            <div className="text-right text-[11px] text-slate-400 font-mono">
                              <div>Obtención: {new Date(ev.fecha_obtencion).toLocaleDateString()}</div>
                              <div className="text-cyan-400 mt-1">Abrir detalle →</div>
                            </div>
                          </div>
                        ))
                      )}
                    </div>

                    {/* Paginación */}
                    {evidenciasData.total > evidenciasData.limit && (
                      <div className="flex items-center justify-between pt-2 border-t border-slate-800 text-xs text-slate-400">
                        <span>
                          Página {evidenciasData.page} de{' '}
                          {Math.ceil(evidenciasData.total / evidenciasData.limit)}
                        </span>
                        <div className="flex gap-2">
                          <button
                            type="button"
                            disabled={evidenciasData.page <= 1}
                            onClick={() =>
                              setFiltrosEv((p) => ({ ...p, page: Math.max(1, p.page - 1) }))
                            }
                            className="px-2.5 py-1 rounded bg-slate-800 text-slate-200 disabled:opacity-40"
                          >
                            Anterior
                          </button>
                          <button
                            type="button"
                            disabled={
                              evidenciasData.page >=
                              Math.ceil(evidenciasData.total / evidenciasData.limit)
                            }
                            onClick={() => setFiltrosEv((p) => ({ ...p, page: p.page + 1 }))}
                            className="px-2.5 py-1 rounded bg-slate-800 text-slate-200 disabled:opacity-40"
                          >
                            Siguiente
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
