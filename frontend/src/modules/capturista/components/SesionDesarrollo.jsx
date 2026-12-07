import { ShieldCheck, UserCog } from 'lucide-react'
import {
  guardarSesionDev,
  modoDesarrolloHabilitado,
  rolActual,
  sesionDev,
  tokenSesion,
  usuarioActual,
} from '../lib/sesion.js'

const PERFILES = [
  { idUsuario: '1', rol: 'ADMINISTRADOR', nombre: 'Administrador #1' },
  { idUsuario: '2', rol: 'CAPTURISTA', nombre: 'Capturista #2' },
  { idUsuario: '3', rol: 'CAPTURISTA', nombre: 'Capturista #3' },
  { idUsuario: '4', rol: 'CAPTURISTA', nombre: 'Usuario #4 (Investigador en caso)' },
  { idUsuario: '5', rol: 'CONSULTOR', nombre: 'Consultor #5 (sin acceso)' },
]

export default function SesionDesarrollo({ perfilInstitucional = null, onCambio }) {
  if (tokenSesion()) {
    const usuario = perfilInstitucional || usuarioActual()
    const rol = rolActual(perfilInstitucional)
    if (!usuario && !rol) return null
    const etiqueta =
      usuario?.nombre ||
      usuario?.correo ||
      (usuario?.id_usuario || usuario?.id
        ? `Usuario #${usuario.id_usuario || usuario.id}`
        : 'Sesión institucional')

    return (
      <div className="flex items-center gap-2 rounded-md border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs text-slate-300">
        <ShieldCheck className="h-4 w-4 text-emerald-400" />
        <span>{etiqueta}</span>
        {rol && (
          <span className="rounded border border-cyan-800 bg-cyan-950 px-1.5 py-0.5 font-mono text-[11px] text-cyan-300">
            {rol}
          </span>
        )}
      </div>
    )
  }

  if (!modoDesarrolloHabilitado()) return null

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
