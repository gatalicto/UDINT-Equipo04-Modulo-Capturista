import { useCallback, useEffect, useRef, useState } from 'react'
import { BarChart3, FolderKanban, Lock, ShieldAlert } from 'lucide-react'
import { api } from './api/cliente.js'
import {
  limpiarCacheSesion,
  modoDesarrolloHabilitado,
  rolActual,
  suscribirCambiosSesion,
  tokenSesion,
} from './lib/sesion.js'
import SesionDesarrollo from './components/SesionDesarrollo.jsx'
import { Boton, Cargando, MensajeError, ProveedorAvisos, claseInput } from './components/ui.jsx'
import CasosAsignados from './pages/CasosAsignados.jsx'
import DetalleCaso from './pages/DetalleCaso.jsx'

function leerRuta() {
  const coincide = window.location.hash.match(/^#\/casos\/(\d+)/)
  return coincide ? { vista: 'caso', idCaso: Number(coincide[1]) } : { vista: 'casos' }
}

function PanelEstadisticasAdmin({ version }) {
  const [datos, setDatos] = useState(null)
  const [filtros, setFiltros] = useState({ id_caso: '', desde: '', hasta: '' })
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const reqIdRef = useRef(0)

  const consultar = useCallback(
    (signal) => {
      const reqId = ++reqIdRef.current
      setCargando(true)
      setError('')
      api
        .estadisticas(filtros, { signal })
        .then((res) => {
          if (reqId === reqIdRef.current && !signal?.aborted) {
            setDatos(res)
          }
        })
        .catch((err) => {
          if (err?.aborted || reqId !== reqIdRef.current) return
          setDatos(null)
          setError(err.message)
        })
        .finally(() => {
          if (reqId === reqIdRef.current && !signal?.aborted) {
            setCargando(false)
          }
        })
    },
    [filtros],
  )

  useEffect(() => {
    const controller = new AbortController()
    consultar(controller.signal)
    return () => controller.abort()
  }, [consultar, version])

  return (
    <section className="space-y-5 rounded-lg border border-slate-800 bg-slate-900 p-5">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-cyan-400">
            Administración
          </p>
          <h1 className="mt-1 text-xl font-semibold text-slate-100">
            Estadísticas Globales de Captura
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <input
            type="number"
            min={1}
            placeholder="ID Caso (opcional)"
            className={`${claseInput} w-40`}
            value={filtros.id_caso}
            onChange={(e) => setFiltros((f) => ({ ...f, id_caso: e.target.value }))}
          />
          <input
            type="date"
            aria-label="Desde"
            className={claseInput}
            value={filtros.desde}
            onChange={(e) => setFiltros((f) => ({ ...f, desde: e.target.value }))}
          />
          <input
            type="date"
            aria-label="Hasta"
            className={claseInput}
            value={filtros.hasta}
            onChange={(e) => setFiltros((f) => ({ ...f, hasta: e.target.value }))}
          />
          <Boton type="button" onClick={() => consultar()}>
            Filtrar
          </Boton>
        </div>
      </div>

      <MensajeError>{error}</MensajeError>

      {cargando && !datos ? (
        <Cargando texto="Cargando estadísticas…" />
      ) : (
        datos && (
          <div className="space-y-5">
            <div className="inline-block rounded-lg border border-slate-800 bg-slate-950 px-5 py-3">
              <p className="text-xs text-slate-400">Total de evidencias activas</p>
              <p className="mt-1 text-2xl font-semibold tabular-nums text-cyan-400">
                {datos.total_evidencias}
              </p>
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
                <h2 className="mb-3 text-xs font-medium uppercase tracking-wider text-slate-400">
                  Por tipo de entidad
                </h2>
                <ul className="space-y-2 text-sm">
                  {(datos.por_tipo_entidad ?? []).map((item) => (
                    <li
                      key={item.tipo}
                      className="flex justify-between border-b border-slate-800/70 pb-1.5"
                    >
                      <span className="text-slate-300">{item.tipo}</span>
                      <span className="font-mono text-cyan-400">{item.cantidad}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
                <h2 className="mb-3 text-xs font-medium uppercase tracking-wider text-slate-400">
                  Por capturista
                </h2>
                <ul className="space-y-2 text-sm">
                  {(datos.por_capturista ?? []).map((cap) => (
                    <li
                      key={cap.id_capturista}
                      className="flex justify-between border-b border-slate-800/70 pb-1.5"
                    >
                      <span className="text-slate-300">{cap.nombre}</span>
                      <span className="font-mono text-slate-200">
                        {cap.capturas} capturas · {cap.archivos_sha256} SHA-256
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )
      )}
    </section>
  )
}

export default function CapturistaPage() {
  const [ruta, setRuta] = useState(leerRuta)
  const [seccion, setSeccion] = useState('operacion')
  const [version, setVersion] = useState(0)
  const [tokenActual, setTokenActual] = useState(() => tokenSesion())
  const [perfil, setPerfil] = useState(null)
  const [estadoSesion, setEstadoSesion] = useState(() => {
    if (tokenSesion()) return 'verificando'
    return modoDesarrolloHabilitado() ? 'autenticado' : 'sin_sesion'
  })
  const [mensajeBloqueo, setMensajeBloqueo] = useState('')
  const perfilReqRef = useRef(0)

  const ir = useCallback((hash) => {
    window.location.hash = hash
    window.scrollTo(0, 0)
  }, [])

  const limpiarVistaSensible = useCallback(() => {
    setPerfil(null)
    setSeccion('operacion')
    if (window.location.hash && window.location.hash !== '#/casos') {
      window.location.hash = '#/casos'
    }
    setRuta({ vista: 'casos' })
  }, [])

  useEffect(() => {
    const alCambiarHash = () => setRuta(leerRuta())
    window.addEventListener('hashchange', alCambiarHash)
    return () => window.removeEventListener('hashchange', alCambiarHash)
  }, [])

  // Sincronizar cambios de token/usuario en la misma pestaña y en otras pestañas
  useEffect(() => {
    return suscribirCambiosSesion((clave) => {
      const nuevoToken = tokenSesion()
      if (clave === 'token' || clave === '' || nuevoToken !== tokenActual) {
        limpiarCacheSesion()
        limpiarVistaSensible()
        setTokenActual(nuevoToken)
        if (nuevoToken) {
          setMensajeBloqueo('')
          setEstadoSesion('verificando')
        } else if (modoDesarrolloHabilitado()) {
          setMensajeBloqueo('')
          setEstadoSesion('autenticado')
          setVersion((v) => v + 1)
        } else {
          setMensajeBloqueo('No hay una sesión institucional activa. Inicia sesión para continuar.')
          setEstadoSesion('sin_sesion')
        }
      } else if (clave === 'udint_sesion_dev' && !nuevoToken && modoDesarrolloHabilitado()) {
        limpiarVistaSensible()
        setMensajeBloqueo('')
        setEstadoSesion('autenticado')
        setVersion((v) => v + 1)
      }
    })
  }, [tokenActual, limpiarVistaSensible])

  // Manejo centralizado de 401 (invalidar sesión) y 403 (bloquear recurso sin ciclo de remount)
  useEffect(() => {
    const alErrorAuth = (e) => {
      const { status, message } = e.detail || {}
      limpiarVistaSensible()
      if (status === 401) {
        setTokenActual('')
        setEstadoSesion('sin_sesion')
        setMensajeBloqueo(
          message || 'Tu sesión institucional expiró o no es válida. Inicia sesión nuevamente.',
        )
      } else if (status === 403) {
        setEstadoSesion('acceso_denegado')
        setMensajeBloqueo(
          message || 'No cuentas con autorización para acceder a este módulo o recurso.',
        )
      }
    }

    window.addEventListener('udint:auth-error', alErrorAuth)
    return () => window.removeEventListener('udint:auth-error', alErrorAuth)
  }, [limpiarVistaSensible])

  // Confirmar identidad vigente contra GET /api/v1/auth/perfil antes de mostrar datos sensibles
  useEffect(() => {
    if (!tokenActual) {
      setPerfil(null)
      if (!modoDesarrolloHabilitado()) {
        setEstadoSesion('sin_sesion')
      }
      return
    }

    const reqId = ++perfilReqRef.current
    const controller = new AbortController()
    setEstadoSesion('verificando')
    setMensajeBloqueo('')

    api
      .perfilInstitucional({ signal: controller.signal })
      .then((datos) => {
        if (reqId !== perfilReqRef.current || controller.signal.aborted) return
        setPerfil(datos)
        setEstadoSesion('autenticado')
        setVersion((v) => v + 1)
      })
      .catch((err) => {
        if (err?.aborted || reqId !== perfilReqRef.current) return
        limpiarVistaSensible()
        if (err?.status === 401) {
          setTokenActual('')
          setEstadoSesion('sin_sesion')
          setMensajeBloqueo(
            err.message || 'No se pudo validar tu sesión institucional. Inicia sesión nuevamente.',
          )
        } else {
          setEstadoSesion('acceso_denegado')
          setMensajeBloqueo(
            err.message || 'No fue posible confirmar los permisos de tu cuenta institucional.',
          )
        }
      })

    return () => controller.abort()
  }, [tokenActual, limpiarVistaSensible])

  const esAdmin = estadoSesion === 'autenticado' && rolActual(perfil) === 'ADMINISTRADOR'

  useEffect(() => {
    if (!esAdmin && seccion === 'estadisticas') {
      setSeccion('operacion')
    }
  }, [esAdmin, seccion])

  return (
    <ProveedorAvisos>
      <div className="font-sans text-slate-100">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8">
          <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
            {esAdmin ? (
              <div className="flex gap-1.5">
                <button
                  type="button"
                  onClick={() => setSeccion('operacion')}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                    seccion === 'operacion'
                      ? 'bg-cyan-600 text-white'
                      : 'border border-slate-800 bg-slate-900 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <FolderKanban className="h-3.5 w-3.5" /> Casos y Evidencias
                </button>
                <button
                  type="button"
                  onClick={() => setSeccion('estadisticas')}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                    seccion === 'estadisticas'
                      ? 'bg-cyan-600 text-white'
                      : 'border border-slate-800 bg-slate-900 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <BarChart3 className="h-3.5 w-3.5" /> Estadísticas Globales
                </button>
              </div>
            ) : (
              <div />
            )}

            <SesionDesarrollo perfilInstitucional={perfil} />
          </div>

          {estadoSesion === 'verificando' && (
            <div className="rounded-lg border border-slate-800 bg-slate-900 p-8">
              <Cargando texto="Verificando sesión institucional…" />
            </div>
          )}

          {estadoSesion === 'sin_sesion' && (
            <div className="mx-auto max-w-lg rounded-lg border border-slate-800 bg-slate-900 p-8 text-center">
              <Lock className="mx-auto h-10 w-10 text-amber-400" />
              <h2 className="mt-3 text-lg font-semibold text-slate-100">
                Autenticación institucional requerida
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                {mensajeBloqueo ||
                  'Para acceder al módulo de evidencias debes iniciar sesión con tu cuenta institucional.'}
              </p>
              <a
                href="/login"
                className="mt-5 inline-flex items-center justify-center rounded-md bg-cyan-600 px-4 py-2 text-sm font-medium text-white hover:bg-cyan-500"
              >
                Ir al inicio de sesión
              </a>
            </div>
          )}

          {estadoSesion === 'acceso_denegado' && (
            <div className="mx-auto max-w-lg rounded-lg border border-rose-900/70 bg-slate-900 p-8 text-center">
              <ShieldAlert className="mx-auto h-10 w-10 text-rose-400" />
              <h2 className="mt-3 text-lg font-semibold text-slate-100">
                Acceso denegado al módulo
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                {mensajeBloqueo ||
                  'Tu perfil actual no tiene permisos para consultar expedientes o evidencias.'}
              </p>
            </div>
          )}

          {estadoSesion === 'autenticado' &&
            (seccion === 'estadisticas' && esAdmin ? (
              <PanelEstadisticasAdmin version={version} />
            ) : ruta.vista === 'caso' ? (
              <DetalleCaso
                key={`${ruta.idCaso}-${version}`}
                idCaso={ruta.idCaso}
                perfilInstitucional={perfil}
                version={version}
                onVolver={() => ir('#/casos')}
              />
            ) : (
              <CasosAsignados
                key={version}
                version={version}
                onAbrir={(id) => ir(`#/casos/${id}`)}
              />
            ))}
        </div>
      </div>
    </ProveedorAvisos>
  )
}
