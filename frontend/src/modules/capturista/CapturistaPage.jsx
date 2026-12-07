import { useCallback, useEffect, useState } from 'react'
import { ProveedorAvisos } from './components/ui.jsx'
import SesionDesarrollo from './components/SesionDesarrollo.jsx'
import CasosAsignados from './pages/CasosAsignados.jsx'
import DetalleCaso from './pages/DetalleCaso.jsx'
import {
  limpiarCacheSesion,
  tokenSesion,
  usuarioActual,
} from './lib/sesion.js'
import { obtenerPerfilInstitucional } from './services/capturistaApi.js'

// Módulo Capturista / Evidencias (Equipo 4). Montado en /evidencias del frontend
// unificado. La navegación interna usa hash (#/casos y #/casos/:id) para ser
// completamente independiente de la ruta base del navegador.
function leerRuta() {
  const coincide = window.location.hash.match(/^#\/casos\/(\d+)/)
  return coincide ? { vista: 'caso', idCaso: Number(coincide[1]) } : { vista: 'casos' }
}

export default function CapturistaPage() {
  const [ruta, setRuta] = useState(leerRuta)
  const [version, setVersion] = useState(0)
  const [perfil, setPerfil] = useState(() => (tokenSesion() ? usuarioActual() : null))
  const [avisoSesion, setAvisoSesion] = useState('')

  const ir = useCallback((hash) => {
    window.location.hash = hash
    window.scrollTo(0, 0)
  }, [])

  // Limpia estados sensibles y vuelve a la vista inicial ante logout, cambio de usuario o 401/403
  const reiniciarEstadoSensible = useCallback((mensaje = '') => {
    limpiarCacheSesion()
    setPerfil(tokenSesion() ? usuarioActual() : null)
    if (window.location.hash && window.location.hash !== '#/casos') {
      window.location.hash = '#/casos'
    }
    setRuta({ vista: 'casos' })
    setAvisoSesion(mensaje)
    setVersion((v) => v + 1)
  }, [])

  useEffect(() => {
    const alCambiarHash = () => setRuta(leerRuta())
    window.addEventListener('hashchange', alCambiarHash)
    return () => window.removeEventListener('hashchange', alCambiarHash)
  }, [])

  // Detectar cierre de sesión o cambio de usuario en storage y respuestas HTTP 401/403
  useEffect(() => {
    const alCambiarStorage = (e) => {
      if (!e.key || e.key === 'token' || e.key === 'usuario_actual') {
        const hayToken = Boolean(tokenSesion())
        reiniciarEstadoSensible(
          hayToken ? '' : 'Sesión cerrada. Inicia sesión para consultar tus expedientes.'
        )
      }
    }

    const alErrorAuth = (e) => {
      const { status, message } = e.detail || {}
      reiniciarEstadoSensible(
        message ||
          (status === 401
            ? 'Tu sesión expiró o no es válida (HTTP 401).'
            : 'No cuentas con permisos para acceder a este recurso (HTTP 403).')
      )
    }

    window.addEventListener('storage', alCambiarStorage)
    window.addEventListener('udint:auth-error', alErrorAuth)
    return () => {
      window.removeEventListener('storage', alCambiarStorage)
      window.removeEventListener('udint:auth-error', alErrorAuth)
    }
  }, [reiniciarEstadoSensible])

  // Validar identidad y rol general vigente contra GET /api/v1/auth/perfil cuando existe JWT
  useEffect(() => {
    if (!tokenSesion()) {
      setPerfil(null)
      return
    }

    const controller = new AbortController()
    obtenerPerfilInstitucional({ signal: controller.signal })
      .then((datos) => {
        if (!controller.signal.aborted && datos) {
          setPerfil(datos)
          setAvisoSesion('')
          setVersion((v) => v + 1)
        }
      })
      .catch((err) => {
        if (err?.aborted) return
        if (err?.status === 401 || err?.status === 403) {
          reiniciarEstadoSensible(err.message)
        }
      })

    return () => controller.abort()
  }, [reiniciarEstadoSensible])

  return (
    <ProveedorAvisos>
      <div className="font-sans text-slate-100">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8">
          <div className="mb-6 flex justify-end">
            <SesionDesarrollo
              perfilInstitucional={perfil}
              onCambio={() => reiniciarEstadoSensible('')}
            />
          </div>

          {avisoSesion && (
            <div className="mb-4 rounded-lg border border-amber-800 bg-amber-950/60 p-3 text-xs text-amber-200">
              {avisoSesion}
            </div>
          )}

          {ruta.vista === 'caso' ? (
            <DetalleCaso
              key={`${ruta.idCaso}-${version}`}
              idCaso={ruta.idCaso}
              version={version}
              onVolver={() => ir('#/casos')}
            />
          ) : (
            <CasosAsignados
              key={version}
              version={version}
              onAbrir={(id) => ir(`#/casos/${id}`)}
            />
          )}
        </div>
      </div>
    </ProveedorAvisos>
  )
}
