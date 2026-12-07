import { UserCog } from 'lucide-react'
import { guardarSesionDev, sesionDev, tokenSesion } from '../lib/sesion.js'

const PERFILES = [
  { idUsuario: '1', rol: 'ADMINISTRADOR', nombre: 'Administrador #1' },
  { idUsuario: '2', rol: 'CAPTURISTA', nombre: 'Capturista #2' },
  { idUsuario: '3', rol: 'CAPTURISTA', nombre: 'Capturista #3' },
  { idUsuario: '4', rol: 'CAPTURISTA', nombre: 'Usuario #4 (Investigador en caso)' },
  { idUsuario: '5', rol: 'CONSULTOR', nombre: 'Consultor #5 (sin acceso)' },
]

// Solo visible mientras el Equipo 2 no entrega el inicio de sesión (sin JWT).
export default function SesionDesarrollo({ onCambio }) {
  if (tokenSesion()) return null
  const actual = sesionDev()
  const valor = `${actual.idUsuario}|${actual.rol}`
  return (
    <label className="flex items-center gap-2 rounded-md border border-dashed border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs text-slate-400">
      <UserCog className="h-4 w-4 text-amber-400" />
      <span className="hidden sm:inline">Sesión de desarrollo:</span>
      <select
        className="rounded bg-slate-950 px-1.5 py-0.5 text-slate-200 focus:outline-none"
        value={valor}
        onChange={(e) => {
          const [idUsuario, rol] = e.target.value.split('|')
          guardarSesionDev({ idUsuario, rol })
          onCambio?.()
        }}
      >
        {PERFILES.map((p) => (
          <option key={p.idUsuario} value={`${p.idUsuario}|${p.rol}`}>
            {p.nombre}
          </option>
        ))}
      </select>
    </label>
  )
}
