import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  Inbox,
  List,
  ListFilter,
  Paperclip,
  Plus,
  Search,
  Waypoints,
} from 'lucide-react'
import { api } from '../api/cliente.js'
import FormularioEvidencia from '../components/FormularioEvidencia.jsx'
import GrafoRelaciones from '../components/GrafoRelaciones.jsx'
import PanelEvidencia from '../components/PanelEvidencia.jsx'
import {
  BadgeEstatus,
  BadgePrioridad,
  Boton,
  Cargando,
  ChipEtiqueta,
  MensajeError,
  Vacio,
  claseInput,
} from '../components/ui.jsx'
import { fechaHora } from '../lib/formato.js'
import { rolActual } from '../lib/sesion.js'
import { TIPOS_MONO, estiloTipo } from '../lib/tipos.js'

const POR_PAGINA = 15
const FILTROS_VACIOS = { q: '', tipo: '', etiqueta: '', desde: '', hasta: '', incluir_bajas: false }

function usarDemora(valor, ms = 300) {
  const [demorado, setDemorado] = useState(valor)
  useEffect(() => {
    const t = setTimeout(() => setDemorado(valor), ms)
    return () => clearTimeout(t)
  }, [valor, ms])
  return demorado
}

export default function DetalleCaso({ idCaso, onVolver, version }) {
  const [caso, setCaso] = useState(null)
  const [tipos, setTipos] = useState([])
  const [etiquetas, setEtiquetas] = useState([])
  const [resumen, setResumen] = useState(null)
  const [pagina, setPagina] = useState(null)
  const [todas, setTodas] = useState([])
  const [grafo, setGrafo] = useState(null)
  const [vista, setVista] = useState('lista')
  const [filtros, setFiltros] = useState(FILTROS_VACIOS)
  const [numPagina, setNumPagina] = useState(1)
  const [seleccion, setSeleccion] = useState(null)
  const [nueva, setNueva] = useState(false)
  const [error, setError] = useState('')
  const [recarga, setRecarga] = useState(0)
  const q = usarDemora(filtros.q)

  const rolGeneral = rolActual()
  const esAdmin = rolGeneral === 'ADMINISTRADOR'
  const esCapturistaEnCaso = Boolean(caso?.roles_en_caso?.includes('CAPTURISTA'))
  const casoBloqueado = caso?.estatus === 'CERRADO' || caso?.estatus === 'EN PAUSA'
  const puedeEditar = Boolean(caso && !casoBloqueado && (esAdmin || esCapturistaEnCaso))

  useEffect(() => {
    setError('')
    Promise.all([api.casosAsignados(), api.tiposEntidad()])
      .then(([casos, listaTipos]) => {
        const encontrado = casos.find((c) => c.id_caso === idCaso)
        if (!encontrado) setError('No tienes asignado este caso.')
        setCaso(encontrado ?? null)
        setTipos(listaTipos)
      })
      .catch((e) => setError(e.message))
  }, [idCaso, version])

  useEffect(() => {
    if (!caso) return
    api.resumenCaso(idCaso).then(setResumen).catch(() => {})
    api.etiquetas().then(setEtiquetas).catch(() => {})
    api.evidencias(idCaso, { limit: 100 }).then((d) => setTodas(d.items)).catch(() => {})
    api.grafo(idCaso).then(setGrafo).catch(() => {})
  }, [caso, idCaso, recarga])

  useEffect(() => {
    if (!caso) return
    setPagina(null)
    api
      .evidencias(idCaso, { ...filtros, q, page: numPagina, limit: POR_PAGINA })
      .then(setPagina)
      .catch((e) => setError(e.message))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [caso, idCaso, q, filtros.tipo, filtros.etiqueta, filtros.desde, filtros.hasta, filtros.incluir_bajas, numPagina, recarga])

  const refrescar = useCallback(() => setRecarga((n) => n + 1), [])
  const cambiarFiltro = (campo, valor) => {
    setFiltros((f) => ({ ...f, [campo]: valor }))
    setNumPagina(1)
  }
  const hayFiltros = useMemo(
    () => Object.entries(filtros).some(([k, v]) => v !== FILTROS_VACIOS[k]),
    [filtros],
  )

  if (error && !caso) {
    return (
      <div className="space-y-4">
        <Boton variante="fantasma" onClick={onVolver}><ArrowLeft className="h-4 w-4" /> Casos asignados</Boton>
        <MensajeError>{error}</MensajeError>
      </div>
    )
  }
  if (!caso) return <Cargando texto="Cargando caso…" />

  const totalPaginas = pagina ? Math.max(1, Math.ceil(pagina.total / POR_PAGINA)) : 1

  return (
    <div className="space-y-6">
      <div>
        <button type="button" onClick={onVolver} className="mb-3 inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-cyan-400">
          <ArrowLeft className="h-4 w-4" /> Casos asignados
        </button>
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-sm text-cyan-400">{caso.numero_caso}</span>
              <BadgeEstatus estatus={caso.estatus} />
              <BadgePrioridad prioridad={caso.prioridad} />
            </div>
            <h1 className="mt-1.5 text-2xl font-semibold text-slate-100">{caso.titulo}</h1>
            <p className="mt-1 text-sm text-slate-400">
              {caso.categoria_delito} · Tu rol:{' '}
              {caso.roles_en_caso?.length
                ? caso.roles_en_caso.join(', ').toLowerCase()
                : esAdmin
                ? 'administrador global'
                : 'solo lectura'}
            </p>
          </div>
          {puedeEditar && (
            <Boton onClick={() => setNueva(true)}>
              <Plus className="h-4 w-4" /> Nueva evidencia
            </Boton>
          )}
        </div>
        {casoBloqueado && (
          <p className="mt-3 rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-400">
            El caso está {caso.estatus.toLowerCase()}: puedes consultar su evidencia, pero ya no admite cambios.
          </p>
        )}
        {!casoBloqueado && !puedeEditar && (
          <p className="mt-3 rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-400">
            Modo de solo lectura: necesitas asignación activa como Capturista en este caso para registrar o modificar evidencia.
          </p>
        )}
      </div>

      <dl className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {[
          ['Evidencias', resumen?.total_evidencias],
          ['Archivos con SHA-256', resumen?.total_archivos],
          ['Relaciones', resumen?.total_relaciones],
          ['Última captura', resumen ? fechaHora(resumen.ultima_captura) : undefined],
        ].map(([etiqueta, valor]) => (
          <div key={etiqueta} className="rounded-lg border border-slate-800 bg-slate-900 px-4 py-3">
            <dt className="text-xs text-slate-400">{etiqueta}</dt>
            <dd className="mt-1 truncate text-lg font-semibold tabular-nums text-slate-100">{valor ?? '—'}</dd>
          </div>
        ))}
      </dl>

      <div className="flex gap-1 border-b border-slate-800">
        {[
          ['lista', 'Evidencia', List],
          ['grafo', 'Relaciones', Waypoints],
        ].map(([clave, texto, Icono]) => (
          <button
            key={clave}
            type="button"
            onClick={() => setVista(clave)}
            className={`flex items-center gap-1.5 border-b-2 px-3 py-2.5 text-sm ${
              vista === clave ? 'border-cyan-500 text-slate-100' : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Icono className="h-4 w-4" /> {texto}
          </button>
        ))}
      </div>

      {vista === 'lista' && (
        <>
          <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-800 bg-slate-900 p-3">
            <div className="relative w-full">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
              <input className={`${claseInput} pl-9`} placeholder="Buscar en valores, atributos, fuente, herramienta y notas" value={filtros.q} onChange={(e) => cambiarFiltro('q', e.target.value)} aria-label="Buscar evidencia" />
            </div>
            <select className={`${claseInput} sm:w-48`} value={filtros.tipo} onChange={(e) => cambiarFiltro('tipo', e.target.value)} aria-label="Tipo de entidad">
              <option value="">Todos los tipos</option>
              {tipos.map((t) => <option key={t.clave} value={t.clave}>{t.nombre}</option>)}
            </select>
            <select className={`${claseInput} sm:w-48`} value={filtros.etiqueta} onChange={(e) => cambiarFiltro('etiqueta', e.target.value)} aria-label="Etiqueta">
              <option value="">Todas las etiquetas</option>
              {etiquetas.map((e) => <option key={e.id_etiqueta} value={e.nombre}>#{e.nombre}</option>)}
            </select>
            <div className="flex items-center gap-1.5">
              <span className="text-xs text-slate-500">Obtenida</span>
              <input type="date" className={claseInput} value={filtros.desde} onChange={(e) => cambiarFiltro('desde', e.target.value)} aria-label="Obtenida desde" />
              <span className="text-slate-600">–</span>
              <input type="date" className={claseInput} value={filtros.hasta} onChange={(e) => cambiarFiltro('hasta', e.target.value)} aria-label="Obtenida hasta" />
            </div>
            <label className="flex items-center gap-2 whitespace-nowrap px-1 text-sm text-slate-400">
              <input type="checkbox" className="accent-cyan-600" checked={filtros.incluir_bajas} onChange={(e) => cambiarFiltro('incluir_bajas', e.target.checked)} />
              Incluir bajas
            </label>
          </div>

          <MensajeError>{error}</MensajeError>

          <section className="overflow-hidden rounded-lg border border-slate-800 bg-slate-900">
            {pagina === null ? (
              <Cargando texto="Buscando evidencia…" />
            ) : pagina.items.length === 0 ? (
              <Vacio icono={hayFiltros ? ListFilter : Inbox} titulo={hayFiltros ? 'Sin resultados con estos filtros' : 'Este caso aún no tiene evidencia'}>
                {hayFiltros ? (
                  <button type="button" className="text-cyan-400 hover:underline" onClick={() => setFiltros(FILTROS_VACIOS)}>Limpiar filtros</button>
                ) : puedeEditar ? 'Usa «Nueva evidencia» para registrar el primer dato.' : null}
              </Vacio>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[760px] text-left text-sm">
                  <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="px-4 py-3 font-medium">Entidad</th>
                      <th className="px-4 py-3 font-medium">Fuente y herramienta</th>
                      <th className="px-4 py-3 font-medium">Obtenida</th>
                      <th className="px-4 py-3 font-medium">Etiquetas</th>
                      <th className="px-4 py-3 text-right font-medium">Archivos</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800">
                    {pagina.items.map((ev) => {
                      const { icono: Icono, color } = estiloTipo(ev.tipo.clave)
                      return (
                        <tr
                          key={ev.id_evidencia}
                          onClick={() => setSeleccion(ev.id_evidencia)}
                          className={`cursor-pointer hover:bg-slate-800/50 ${seleccion === ev.id_evidencia ? 'bg-slate-800/60' : ''} ${ev.activo ? '' : 'opacity-50'}`}
                        >
                          <td className="max-w-xs px-4 py-3">
                            <p className={`flex items-center gap-1.5 text-xs ${color}`}>
                              <Icono className="h-3.5 w-3.5" /> {ev.tipo.nombre}
                              <span className="text-slate-600">· v{ev.version}</span>
                              {!ev.activo && <span className="text-slate-400">· de baja</span>}
                            </p>
                            <p className={`mt-0.5 truncate text-slate-100 ${TIPOS_MONO.has(ev.tipo.clave) ? 'font-mono text-[13px]' : ''}`}>{ev.valor_principal}</p>
                          </td>
                          <td className="max-w-xs px-4 py-3">
                            <p className="truncate text-slate-300">{ev.fuente}</p>
                            <p className="truncate text-xs text-slate-500">{ev.herramienta}</p>
                          </td>
                          <td className="whitespace-nowrap px-4 py-3 text-slate-400">{fechaHora(ev.fecha_obtencion)}</td>
                          <td className="px-4 py-3">
                            <div className="flex flex-wrap gap-1">
                              {ev.etiquetas.map((et) => <ChipEtiqueta key={et.id_etiqueta} etiqueta={et} />)}
                            </div>
                          </td>
                          <td className="px-4 py-3 text-right">
                            {ev.pendiente_archivo ? (
                              <span className="rounded-md bg-amber-500/10 px-2 py-0.5 text-xs text-amber-400">Falta archivo</span>
                            ) : ev.total_archivos ? (
                              <span className="inline-flex items-center gap-1 text-slate-300"><Paperclip className="h-3.5 w-3.5" />{ev.total_archivos}</span>
                            ) : (
                              <span className="text-slate-600">—</span>
                            )}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            )}
            {pagina && pagina.total > POR_PAGINA && (
              <div className="flex items-center justify-between border-t border-slate-800 px-4 py-3 text-sm text-slate-400">
                <span>{pagina.total} evidencias · página {numPagina} de {totalPaginas}</span>
                <div className="flex gap-1">
                  <Boton variante="secundario" disabled={numPagina === 1} onClick={() => setNumPagina((n) => n - 1)} aria-label="Página anterior"><ChevronLeft className="h-4 w-4" /></Boton>
                  <Boton variante="secundario" disabled={numPagina >= totalPaginas} onClick={() => setNumPagina((n) => n + 1)} aria-label="Página siguiente"><ChevronRight className="h-4 w-4" /></Boton>
                </div>
              </div>
            )}
          </section>
        </>
      )}

      {vista === 'grafo' && (
        <section className="rounded-lg border border-slate-800 bg-slate-900 p-4">
          {!grafo ? (
            <Cargando />
          ) : grafo.nodos.length === 0 ? (
            <Vacio icono={Waypoints} titulo="Sin entidades para graficar" />
          ) : (
            <>
              <p className="mb-2 text-sm text-slate-400">
                {grafo.nodos.length} entidades y {grafo.aristas.length} relaciones. Haz clic en una entidad para ver su detalle.
              </p>
              <GrafoRelaciones grafo={grafo} onAbrir={setSeleccion} />
            </>
          )}
        </section>
      )}

      {nueva && (
        <FormularioEvidencia
          tipos={tipos}
          idCaso={idCaso}
          onCerrar={() => setNueva(false)}
          onGuardado={(ev) => {
            setNueva(false)
            refrescar()
            setSeleccion(ev.id_evidencia)
          }}
        />
      )}
      {seleccion && (
        <PanelEvidencia
          idEvidencia={seleccion}
          tipos={tipos}
          puedeEditar={puedeEditar}
          evidenciasCaso={todas}
          onCambio={refrescar}
          onCerrar={() => setSeleccion(null)}
          onAbrir={setSeleccion}
        />
      )}
    </div>
  )
}
