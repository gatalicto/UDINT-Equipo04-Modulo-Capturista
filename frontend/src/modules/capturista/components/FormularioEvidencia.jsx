import { useEffect, useMemo, useState } from 'react'
import { ArrowLeft, Plus, Trash2, Upload } from 'lucide-react'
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

function construirValoresIniciales(campos = [], atributosExistentes = null, editando = false) {
  // Partir de una copia íntegra en edición para no descartar atributos previos ni _plantilla
  const base =
    editando && atributosExistentes && typeof atributosExistentes === 'object'
      ? { ...atributosExistentes }
      : {}

  for (const campo of campos) {
    const tienePrevio =
      editando &&
      atributosExistentes &&
      Object.prototype.hasOwnProperty.call(atributosExistentes, campo.nombre)
    const val = tienePrevio ? atributosExistentes[campo.nombre] : undefined

    if (campo.multiple) {
      if (Array.isArray(val)) {
        base[campo.nombre] = val.length > 0 ? [...val] : ['']
      } else if (val !== undefined && val !== null && val !== '') {
        // Preservar valor escalar histórico sin vaciarlo a []
        base[campo.nombre] = [val]
      } else {
        base[campo.nombre] = ['']
      }
    } else if (campo.tipo === 'booleano') {
      if (editando) {
        // No convertir booleanos históricos ausentes en false automáticamente
        base[campo.nombre] = typeof val === 'boolean' ? val : undefined
      } else {
        base[campo.nombre] = false
      }
    } else {
      base[campo.nombre] = val !== undefined && val !== null ? val : ''
    }
  }

  return base
}

function InputSimple({ campo, valor, onChange, mono, editando, id }) {
  const claseMono =
    mono || ['ip', 'dominio', 'correo', 'telefono'].includes(campo.tipo) ? 'font-mono' : ''

  if (campo.tipo === 'booleano') {
    if (editando) {
      const sel = valor === true ? 'true' : valor === false ? 'false' : ''
      return (
        <select
          id={id}
          className={claseInput}
          value={sel}
          onChange={(e) => {
            if (e.target.value === 'true') onChange(true)
            else if (e.target.value === 'false') onChange(false)
            else onChange(undefined)
          }}
        >
          <option value="">Sin definir (conservar estado histórico)</option>
          <option value="true">Sí / Verdadero</option>
          <option value="false">No / Falso</option>
        </select>
      )
    }

    return (
      <label className="flex items-center gap-2 pt-2 text-sm text-slate-300">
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
    const opciones = campo.opciones ?? []
    const actual = valor ?? ''
    const historicoFueraDeCatalogo = editando && actual !== '' && !opciones.includes(actual)

    return (
      <select
        id={id}
        className={claseInput}
        value={actual}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !campo.multiple}
      >
        <option value="">Selecciona…</option>
        {historicoFueraDeCatalogo && (
          <option value={actual}>{actual} (valor histórico)</option>
        )}
        {opciones.map((o) => (
          <option key={o} value={o}>
            {o}
          </option>
        ))}
      </select>
    )
  }

  if (campo.tipo === 'texto_largo') {
    return (
      <textarea
        id={id}
        rows={3}
        className={claseInput}
        value={valor ?? ''}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !campo.multiple}
      />
    )
  }

  return (
    <input
      id={id}
      type={INPUT_POR_TIPO[campo.tipo] ?? 'text'}
      step={campo.tipo === 'numero' ? 'any' : undefined}
      className={`${claseInput} ${claseMono}`}
      value={valor ?? ''}
      onChange={(e) => onChange(e.target.value)}
      required={campo.requerido && !campo.multiple}
      placeholder={campo.tipo === 'telefono' ? '+52 444 123 4567' : campo.tipo === 'url' ? 'https://' : ''}
    />
  )
}

function CampoDinamico({ campo, valor, onChange, mono, editando }) {
  const id = `campo-${campo.nombre}`
  const etiqueta = (
    <label htmlFor={id} className={claseEtiquetaCampo}>
      {campo.etiqueta || campo.nombre}
      {campo.requerido && <span className="text-rose-400"> *</span>}
    </label>
  )

  if (campo.multiple) {
    const lista = Array.isArray(valor) ? valor : ['']
    return (
      <div className="sm:col-span-2 space-y-2">
        {etiqueta}
        {lista.map((item, idx) => (
          <div key={idx} className="flex items-center gap-2">
            <div className="flex-1">
              <InputSimple
                id={idx === 0 ? id : `${id}-${idx}`}
                campo={campo}
                valor={item}
                mono={mono}
                editando={editando}
                onChange={(nuevo) => {
                  const copia = [...lista]
                  copia[idx] = nuevo
                  onChange(copia)
                }}
              />
            </div>
            {lista.length > 1 && (
              <button
                type="button"
                onClick={() => onChange(lista.filter((_, i) => i !== idx))}
                className="rounded-md border border-slate-800 bg-slate-950 p-2 text-slate-400 hover:border-rose-800 hover:text-rose-300"
                title="Quitar valor"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            )}
          </div>
        ))}
        <button
          type="button"
          onClick={() => onChange([...lista, ''])}
          className="inline-flex items-center gap-1 text-xs font-medium text-cyan-400 hover:text-cyan-300"
        >
          <Plus className="h-3.5 w-3.5" /> Agregar otro valor
        </button>
      </div>
    )
  }

  return (
    <div className={campo.principal || campo.tipo === 'texto_largo' ? 'sm:col-span-2' : ''}>
      {!(campo.tipo === 'booleano' && !editando) && etiqueta}
      <InputSimple
        id={id}
        campo={campo}
        valor={valor}
        mono={mono}
        editando={editando}
        onChange={onChange}
      />
    </div>
  )
}

export default function FormularioEvidencia({ tipos, idCaso, evidencia, onGuardado, onCerrar }) {
  const avisar = useAviso()
  const editando = Boolean(evidencia)
  const [clave, setClave] = useState(evidencia?.tipo.clave ?? null)

  const tipoVigente = useMemo(() => tipos.find((t) => t.clave === clave), [tipos, clave])

  // Resolver definición aplicable: vigente en alta, histórica en edición (sin llamada directa a E5)
  const { definicionActiva, errorPlantillaHistorica } = useMemo(() => {
    if (!editando) {
      return { definicionActiva: tipoVigente ?? null, errorPlantillaHistorica: '' }
    }

    if (evidencia?.error_plantilla_historica) {
      return {
        definicionActiva: null,
        errorPlantillaHistorica: String(evidencia.error_plantilla_historica),
      }
    }

    const historica =
      evidencia?.plantilla_historica ||
      evidencia?.definicion_plantilla ||
      null

    if (historica && Array.isArray(historica.campos)) {
      return { definicionActiva: historica, errorPlantillaHistorica: '' }
    }

    const metaPlantilla =
      evidencia?.referencia_plantilla ||
      evidencia?.atributos?._plantilla ||
      null

    if (
      metaPlantilla?.origen === 'EQUIPO_5' &&
      tipoVigente &&
      tipoVigente.origen_plantilla !== 'EQUIPO_5'
    ) {
      return {
        definicionActiva: null,
        errorPlantillaHistorica: `No se pudo recuperar la definición histórica de la plantilla "${metaPlantilla.id || clave}" (v${metaPlantilla.version ?? '?'}). Se bloquea la edición para evitar pérdida de información.`,
      }
    }

    return { definicionActiva: tipoVigente ?? null, errorPlantillaHistorica: '' }
  }, [editando, evidencia, tipoVigente, clave])

  const [valores, setValores] = useState(() =>
    construirValoresIniciales(definicionActiva?.campos ?? [], evidencia?.atributos, editando),
  )
  const [fuente, setFuente] = useState(evidencia?.fuente ?? '')
  const [herramienta, setHerramienta] = useState(evidencia?.herramienta ?? '')
  const [fecha, setFecha] = useState(evidencia ? localDesdeIso(evidencia.fecha_obtencion) : localAhora())
  const [notas, setNotas] = useState(evidencia?.notas ?? '')
  const [archivo, setArchivo] = useState(null)
  const [motivo, setMotivo] = useState('')
  const [error, setError] = useState('')
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    if (!editando && tipoVigente) {
      setValores(construirValoresIniciales(tipoVigente.campos ?? [], null, false))
    }
  }, [editando, tipoVigente])

  useEffect(() => {
    if (editando && definicionActiva) {
      setValores(construirValoresIniciales(definicionActiva.campos ?? [], evidencia?.atributos, true))
    }
  }, [editando, definicionActiva, evidencia])

  // Atributos históricos anteriores que ya no aparecen en la definición actual (excluyendo _plantilla)
  const atributosHistoricosConservados = useMemo(() => {
    if (!editando || !evidencia?.atributos || !definicionActiva) return []
    const nombresActuales = new Set((definicionActiva.campos ?? []).map((c) => c.nombre))
    return Object.entries(evidencia.atributos).filter(
      ([k]) => k !== '_plantilla' && !nombresActuales.has(k),
    )
  }, [editando, evidencia, definicionActiva])

  async function guardar(e) {
    e.preventDefault()
    if (errorPlantillaHistorica || !definicionActiva) return
    setError('')

    // Partir de los atributos previos en edición para no descartar datos históricos ni _plantilla
    const atributos =
      editando && evidencia?.atributos && typeof evidencia.atributos === 'object'
        ? { ...evidencia.atributos }
        : {}

    for (const campo of definicionActiva.campos ?? []) {
      const raw = valores[campo.nombre]
      if (campo.multiple) {
        const lista = (Array.isArray(raw) ? raw : [])
          .map((v) => (typeof v === 'string' ? v.trim() : v))
          .filter((v) => v !== '' && v !== null && v !== undefined)
        if (campo.requerido && lista.length === 0) {
          setError(`El campo "${campo.etiqueta || campo.nombre}" requiere al menos un valor.`)
          return
        }
        if (lista.length > 0) {
          atributos[campo.nombre] = campo.tipo === 'numero' ? lista.map(Number) : lista
        } else {
          delete atributos[campo.nombre]
        }
      } else if (campo.tipo === 'booleano') {
        if (typeof raw === 'boolean') {
          atributos[campo.nombre] = raw
        } else {
          delete atributos[campo.nombre]
        }
      } else if (raw !== '' && raw !== null && raw !== undefined) {
        atributos[campo.nombre] = campo.tipo === 'numero' ? Number(raw) : raw
      } else {
        delete atributos[campo.nombre]
      }
    }

    setGuardando(true)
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
            const subido = await api.subirArchivo(guardada.id_evidencia, archivo, clave)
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

  if (!editando && !tipoVigente) {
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

  const claveRender = definicionActiva?.clave || clave || 'CORREO'
  const nombreRender = definicionActiva?.nombre || tipoVigente?.nombre || claveRender
  const { icono: Icono, color } = estiloTipo(claveRender)

  return (
    <Modal
      titulo={editando ? `Editar evidencia #${evidencia.id_evidencia}` : `Nueva evidencia: ${nombreRender}`}
      subtitulo={
        editando
          ? 'El cambio genera una nueva versión y queda en la cadena de custodia.'
          : 'Registra el dato junto con su fuente, herramienta y fecha de obtención.'
      }
      onCerrar={onCerrar}
    >
      {errorPlantillaHistorica ? (
        <div className="space-y-4">
          <div className="rounded-lg border border-amber-800 bg-amber-950/60 p-4 text-sm text-amber-200">
            <p className="font-semibold">Edición bloqueada por compatibilidad de plantilla</p>
            <p className="mt-1 text-xs text-amber-300/90">{errorPlantillaHistorica}</p>
          </div>
          <div className="flex justify-end">
            <Boton variante="secundario" onClick={onCerrar}>
              Cerrar
            </Boton>
          </div>
        </div>
      ) : (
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
              {(definicionActiva?.campos ?? []).map((campo) => (
                <CampoDinamico
                  key={campo.nombre}
                  campo={campo}
                  mono={TIPOS_MONO.has(claveRender) && campo.principal}
                  valor={valores[campo.nombre]}
                  editando={editando}
                  onChange={(v) => setValores((actual) => ({ ...actual, [campo.nombre]: v }))}
                />
              ))}
            </div>
            {(definicionActiva?.origen_plantilla === 'EQUIPO_5' ||
              evidencia?.atributos?._plantilla?.origen === 'EQUIPO_5') && (
              <p className="mt-2 text-xs text-slate-500">
                Campos definidos por la plantilla del Equipo 5
                {evidencia?.atributos?._plantilla?.version
                  ? ` (versión ${evidencia.atributos._plantilla.version}).`
                  : '.'}
              </p>
            )}
          </fieldset>

          {atributosHistoricosConservados.length > 0 && (
            <fieldset className="border-t border-slate-800 pt-4">
              <legend className="mb-2 text-xs font-medium uppercase tracking-wider text-slate-400">
                Atributos históricos conservados (solo lectura)
              </legend>
              <dl className="grid gap-2 sm:grid-cols-2">
                {atributosHistoricosConservados.map(([k, v]) => (
                  <div key={k} className="rounded-md border border-slate-800 bg-slate-950 px-3 py-2 text-xs">
                    <dt className="text-slate-500">{k}</dt>
                    <dd className="mt-0.5 break-all font-mono text-slate-200">
                      {Array.isArray(v) ? v.join(', ') : String(v)}
                    </dd>
                  </div>
                ))}
              </dl>
            </fieldset>
          )}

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

          {!editando && definicionActiva?.requiere_archivo && (
            <fieldset className="border-t border-slate-800 pt-4">
              <legend className="mb-2 text-sm font-medium text-slate-200">Archivo</legend>
              <label className="flex cursor-pointer items-center gap-3 rounded-lg border border-dashed border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-400 hover:border-cyan-600/60">
                <Upload className="h-4 w-4 text-cyan-400" />
                <span className="truncate">{archivo ? archivo.name : 'Selecciona la imagen o documento (se calculará su SHA-256)'}</span>
                <input type="file" className="sr-only" accept={claveRender === 'IMAGEN' ? 'image/png,image/jpeg,image/gif,image/webp' : '.pdf,.png,.jpg,.jpeg,.gif,.webp,.txt,.csv,.json,.docx,.xlsx'} onChange={(e) => setArchivo(e.target.files?.[0] ?? null)} />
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
      )}
    </Modal>
  )
}
