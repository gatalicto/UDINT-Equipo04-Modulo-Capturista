import { useCallback, useEffect, useState } from 'react'
import { ProveedorAvisos } from './components/ui.jsx'
import SesionDesarrollo from './components/SesionDesarrollo.jsx'
import CasosAsignados from './pages/CasosAsignados.jsx'
import DetalleCaso from './pages/DetalleCaso.jsx'

// Módulo Capturista (Equipo 4). Montado en la ruta /capturista del frontend
// unificado. La navegación interna usa el hash (#/casos y #/casos/:id) para
// no interferir con el router común.
function leerRuta() {
  const coincide = window.location.hash.match(/^#\/casos\/(\d+)/)
  return coincide ? { vista: 'caso', idCaso: Number(coincide[1]) } : { vista: 'casos' }
}

export default function CapturistaPage() {
  const [ruta, setRuta] = useState(leerRuta)
  const [version, setVersion] = useState(0)

  useEffect(() => {
    const alCambiar = () => setRuta(leerRuta())
    window.addEventListener('hashchange', alCambiar)
    return () => window.removeEventListener('hashchange', alCambiar)
  }, [])

  const ir = useCallback((hash) => {
    window.location.hash = hash
    window.scrollTo(0, 0)
  }, [])

  return (
    <ProveedorAvisos>
      <div className="font-sans text-slate-100">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8">
          <div className="mb-6 flex justify-end">
            <SesionDesarrollo onCambio={() => setVersion((v) => v + 1)} />
          </div>
          {ruta.vista === 'caso' ? (
            <DetalleCaso key={`${ruta.idCaso}-${version}`} idCaso={ruta.idCaso} version={version} onVolver={() => ir('#/casos')} />
          ) : (
            <CasosAsignados version={version} onAbrir={(id) => ir(`#/casos/${id}`)} />
          )}
        </div>
      </div>
    </ProveedorAvisos>
  )
}
