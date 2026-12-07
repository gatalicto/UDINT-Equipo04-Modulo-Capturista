import { useMemo, useState } from 'react'
import { ArrowLeft, Upload } from 'lucide-react'
import { api } from '../api/cliente.js'
import { isoDesdeLocal, localAhora, localDesdeIso } from '../lib/formato.js'
import { TIPOS_MONO, estiloTipo } from '../lib/tipos.js'
import { Boton, MensajeError, Modal, claseEtiquetaCampo, claseInput, useAviso } from './ui.jsx'

const INPUT_POR_TIPO = {
  correo: 'email',
  telefono: 'tel',
  url: 'url',
  fecha: 'date',
  numero: 'number',
}

function CampoDinamico({ campo, valor, onChange, mono }) {
  const id = `campo-${campo.nombre}`
  const etiqueta = (
    <label htmlFor={id} className={claseEtiquetaCampo}>
      {campo.etiqueta}
      {campo.requerido && <span className="text-rose-400"> *</span>}
    </label>
  )
  if (campo.tipo === 'booleano') {
    return (
      <label className="flex items-center gap-2 pt-5 text-sm text-slate-300">
        <input
          id={id}
          type="checkbox"
          className="h-4 w-4 rounded border-slate-700 bg-slate-950 accent-cyan-600"
          checked={valor === true}
          onChange={(e) => onChange(e.target.checked)}
        />
        {campo.etiqueta}
      </label>
    )
  }
  if (campo.tipo === 'seleccion') {
    return (
      <div>
        {etiqueta}
        <select id={id} className={claseInput} value={valor ?? ''} onChange={(e) => onChange(e.target.value)} required={campo.requerido}>
          <option value="">Selecciona…</option>
          {(campo.opciones ?? []).map((o) => (
            <option key={o} value={o}>
              {o}
            </option>
          ))}
        </select>
      </div>
    )
  }
  if (campo.tipo === 'texto_largo') {
    return (
      <div className="sm:col-span-2">
        {etiqueta}
        <textarea id={id} rows={3} className={claseInput} value={valor ?? ''} onChange={(e) => onChange(e.target.value)} />
      </div>
    )
  }
  return (
    <div className={campo.principal ? 'sm:col-span-2' : ''}>
      {etiqueta}
      <input
        id={id}
        type={INPUT_POR_TIPO[campo.tipo] ?? 'text'}
        step={campo.tipo === 'numero' ? 'any' : undefined}
        className={`${claseInput} ${mono || ['ip', 'dominio', 'correo', 'telefono'].includes(campo.tipo) ? 'font-mono' : ''}`}
        value={valor ?? ''}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido}
        placeholder={campo.tipo === 'telefono' ? '+52 444 123 4567' : campo.tipo === 'url' ? 'https://' : ''}
      />
    </div>
  )
}

export default function FormularioEvidencia({ tipos, idCaso, evidencia, onGuardado, onCerrar }) {
  const avisar = useAviso()
  const editando = Boolean(evidencia)
  const [clave, setClave] = useState(evidencia?.tipo.clave ?? null)
  const [valores, setValores] = useState(evidencia?.atributos ?? {})
  const [fuente, setFuente] = useState(evidencia?.fuente ?? '')
  const [herramienta, setHerramienta] = useState(evidencia?.herramienta ?? '')
  const [fecha, setFecha] = useState(evidencia ? localDesdeIso(evidencia.fecha_obtencion) : localAhora())
  const [notas, setNotas] = useState(evidencia?.notas ?? '')
  const [archivo, setArchivo] = useState(null)
  const [motivo, setMotivo] = useState('')
  const [error, setError] = useState('')
  const [guardando, setGuardando] = useState(false)

  const tipo = useMemo(() => tipos.find((t) => t.clave === clave), [tipos, clave])

  async function guardar(e) {
    e.preventDefault()
    setError('')
    setGuardando(true)
    const atributos = Object.fromEntries(
      Object.entries(valores).filter(([, v]) => v !== '' && v !== null && v !== undefined),
    )
    const cuerpo = {
      atributos,
      fuente,
      herramienta,
      fecha_obtencion: isoDesdeLocal(fecha),
      notas: notas || null,
    }
    try {
      let guardada
      if (editando) {
        guardada = await api.modificarEvidencia(evidencia.id_evidencia, { ...cuerpo, notas: notas ?? '', motivo })
        avisar(`Evidencia actualizada (versión ${guardada.version})`)
      } else {
        guardada = await api.crearEvidencia(idCaso, { ...cuerpo, clave_tipo: clave })
        if (archivo) {
          try {
            const subido = await api.subirArchivo(guardada.id_evidencia, archivo)
            avisar(`Evidencia registrada · SHA-256 ${subido.hash_sha256.slice(0, 12)}…`)
          } catch (errArchivo) {
            avisar(`Evidencia registrada, pero el archivo no se cargó: ${errArchivo.message}`, 'error')
          }
        } else {
          avisar('Evidencia registrada en la cadena de custodia')
        }
      }
      onGuardado(guardada)
    } catch (err) {
      setError(err.message)
    } finally {
      setGuardando(false)
    }
  }

  if (!tipo) {
    return (
      <Modal titulo="Nueva evidencia" subtitulo="¿Qué tipo de dato vas a registrar?" onCerrar={onCerrar} ancho="max-w-3xl">
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4">
          {tipos.map((t) => {
            const { icono: Icono, color } = estiloTipo(t.clave)
            return (
              <button
                key={t.clave}
                type="button"
                onClick={() => setClave(t.clave)}
                className="flex flex-col items-start gap-2 rounded-lg border border-slate-800 bg-slate-950 p-3 text-left hover:border-cyan-600/60 hover:bg-slate-800/60"
              >
                <Icono className={`h-5 w-5 ${color}`} />
                <span className="text-sm font-medium text-slate-100">{t.nombre}</span>
                <span className="text-xs text-slate-500">{t.requiere_archivo ? 'Requiere archivo' : `${t.campos.length} campos`}</span>
              </button>
            )
          })}
        </div>
      </Modal>
    )
  }

  const { icono: Icono, color } = estiloTipo(tipo.clave)
  return (
    <Modal
      titulo={editando ? `Editar evidencia #${evidencia.id_evidencia}` : `Nueva evidencia: ${tipo.nombre}`}
      subtitulo={
        editando
          ? 'El cambio genera una nueva versión y queda en la cadena de custodia.'
          : 'Registra el dato junto con su fuente, herramienta y fecha de obtención.'
      }
      onCerrar={onCerrar}
    >
      <form onSubmit={guardar} className="space-y-5">
        <fieldset>
          <legend className="mb-3 flex w-full items-center justify-between text-sm font-medium text-slate-200">
            <span className="flex items-center gap-2">
              <Icono className={`h-4 w-4 ${color}`} /> Datos de la entidad
            </span>
            {!editando && (
              <button type="button" onClick={() => (setClave(null), setValores({}))} className="flex items-center gap-1 text-xs text-slate-400 hover:text-cyan-400">
                <ArrowLeft className="h-3.5 w-3.5" /> Cambiar tipo
              </button>
            )}
          </legend>
          <div className="grid gap-3 sm:grid-cols-2">
            {tipo.campos.map((campo) => (
              <CampoDinamico
                key={campo.nombre}
                campo={campo}
                mono={TIPOS_MONO.has(tipo.clave) && campo.principal}
                valor={valores[campo.nombre]}
                onChange={(v) => setValores((actual) => ({ ...actual, [campo.nombre]: v }))}
              />
            ))}
          </div>
          {tipo.origen_plantilla === 'EQUIPO_5' && (
            <p className="mt-2 text-xs text-slate-500">Campos definidos por la plantilla del Equipo 5.</p>
          )}
        </fieldset>

        <fieldset className="border-t border-slate-800 pt-4">
          <legend className="mb-3 text-sm font-medium text-slate-200">Procedencia</legend>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label htmlFor="fuente" className={claseEtiquetaCampo}>
                Fuente <span className="text-rose-400">*</span>
              </label>
              <input id="fuente" className={claseInput} required minLength={3} value={fuente} onChange={(e) => setFuente(e.target.value)} placeholder="¿De dónde se obtuvo? p. ej. biografía del perfil, WHOIS, denuncia" />
            </div>
            <div>
              <label htmlFor="herramienta" className={claseEtiquetaCampo}>
                Herramienta utilizada <span className="text-rose-400">*</span>
              </label>
              <input id="herramienta" className={claseInput} required minLength={2} value={herramienta} onChange={(e) => setHerramienta(e.target.value)} placeholder="p. ej. Sherlock, whois, Holehe" />
            </div>
            <div>
              <label htmlFor="fecha" className={claseEtiquetaCampo}>
                Fecha de obtención <span className="text-rose-400">*</span>
              </label>
              <input id="fecha" type="datetime-local" className={claseInput} required value={fecha} max={localAhora()} onChange={(e) => setFecha(e.target.value)} />
            </div>
            <div className="sm:col-span-2">
              <label htmlFor="notas" className={claseEtiquetaCampo}>Notas</label>
              <textarea id="notas" rows={2} className={claseInput} value={notas ?? ''} onChange={(e) => setNotas(e.target.value)} />
            </div>
          </div>
          <p className="mt-2 text-xs text-slate-500">El capturista se registra automáticamente con tu sesión.</p>
        </fieldset>

        {!editando && tipo.requiere_archivo && (
          <fieldset className="border-t border-slate-800 pt-4">
            <legend className="mb-2 text-sm font-medium text-slate-200">Archivo</legend>
            <label className="flex cursor-pointer items-center gap-3 rounded-lg border border-dashed border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-400 hover:border-cyan-600/60">
              <Upload className="h-4 w-4 text-cyan-400" />
              <span className="truncate">{archivo ? archivo.name : 'Selecciona la imagen o documento (se calculará su SHA-256)'}</span>
              <input type="file" className="sr-only" accept={tipo.clave === 'IMAGEN' ? 'image/png,image/jpeg,image/gif,image/webp' : '.pdf,.png,.jpg,.jpeg,.gif,.webp,.txt,.csv,.json,.docx,.xlsx'} onChange={(e) => setArchivo(e.target.files?.[0] ?? null)} />
            </label>
          </fieldset>
        )}

        {editando && (
          <div className="border-t border-slate-800 pt-4">
            <label htmlFor="motivo" className={claseEtiquetaCampo}>
              Motivo del cambio <span className="text-rose-400">*</span>
            </label>
            <input id="motivo" className={claseInput} required minLength={5} value={motivo} onChange={(e) => setMotivo(e.target.value)} placeholder="Queda registrado en la cadena de custodia" />
          </div>
        )}

        <MensajeError>{error}</MensajeError>
        <div className="flex justify-end gap-2">
          <Boton variante="secundario" onClick={onCerrar}>
            Cancelar
          </Boton>
          <Boton type="submit" cargando={guardando}>
            {editando ? 'Guardar cambios' : 'Registrar evidencia'}
          </Boton>
        </div>
      </form>
    </Modal>
  )
}
