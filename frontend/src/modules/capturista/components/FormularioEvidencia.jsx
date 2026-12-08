import { useEffect, useMemo, useState } from 'react'
import { ArrowLeft, Plus, RefreshCw, Trash2, Upload } from 'lucide-react'
import { MAX_MB_ARCHIVO, api } from '../api/cliente.js'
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

const esCampoMultiple = (campo) =>
  Boolean(campo?.multiple || campo?.tipo === 'seleccion_multiple')

const esCampoSeleccion = (campo) =>
  campo?.tipo === 'seleccion' || campo?.tipo === 'seleccion_multiple'

const esCampoSoloLectura = (campo) =>
  Boolean(campo?.solo_lectura || campo?.soloLectura || campo?.readOnly)

const esCampoOculto = (campo) =>
  Boolean(campo?.oculto || campo?.hidden)

function normalizarDefinicionObjeto(definicion, metaFallback = null) {
  if (!definicion) return null
  if (Array.isArray(definicion)) {
    return {
      ...(metaFallback && typeof metaFallback === 'object' ? metaFallback : {}),
      campos: definicion,
    }
  }
  if (typeof definicion === 'object' && Array.isArray(definicion.campos)) {
    return definicion
  }
  return null
}

function ordenarCampos(campos = []) {
  return [...campos].sort((a, b) => {
    const oa = typeof a.orden === 'number' ? a.orden : Number.MAX_SAFE_INTEGER
    const ob = typeof b.orden === 'number' ? b.orden : Number.MAX_SAFE_INTEGER
    return oa - ob
  })
}

function obtenerOpcionesCampo(campo) {
  if (Array.isArray(campo.opciones_detalle) && campo.opciones_detalle.length > 0) {
    return campo.opciones_detalle.map((opt) => ({
      valor: String(opt.valor ?? ''),
      etiqueta: String(opt.etiqueta ?? opt.valor ?? ''),
    }))
  }
  return (campo.opciones ?? []).map((opt) => {
    if (opt && typeof opt === 'object') {
      const val = opt.valor ?? opt.value ?? ''
      const etq = opt.etiqueta ?? opt.label ?? String(val)
      return { valor: String(val), etiqueta: String(etq) }
    }
    return { valor: String(opt), etiqueta: String(opt) }
  })
}

function obtenerValorInicialCampo(campo, contexto = {}) {
  const explicito =
    campo.valor_defecto ??
    campo.default ??
    campo.valor_inicial ??
    campo.valor

  if (explicito !== undefined && explicito !== null && explicito !== '') {
    return explicito
  }

  // Para campos institucionales ocultos o de solo lectura conocidos del expediente
  if (esCampoOculto(campo) || esCampoSoloLectura(campo)) {
    const clave = String(campo.nombre || '').toLowerCase()
    if ((clave === 'id_caso' || clave === 'caso_id') && (contexto.idCaso ?? contexto.caso?.id_caso)) {
      return contexto.idCaso ?? contexto.caso.id_caso
    }
    if ((clave === 'numero_caso' || clave === 'folio_caso') && contexto.caso?.numero_caso) {
      return contexto.caso.numero_caso
    }
  }

  return undefined
}

function construirValoresIniciales(
  campos = [],
  atributosExistentes = null,
  editando = false,
  contexto = {},
) {
  const base =
    editando && atributosExistentes && typeof atributosExistentes === 'object'
      ? { ...atributosExistentes }
      : {}

  for (const campo of campos) {
    const tienePrevio =
      editando &&
      atributosExistentes &&
      Object.prototype.hasOwnProperty.call(atributosExistentes, campo.nombre)
    const val = tienePrevio
      ? atributosExistentes[campo.nombre]
      : !editando
      ? obtenerValorInicialCampo(campo, contexto)
      : undefined

    if (esCampoMultiple(campo)) {
      if (Array.isArray(val)) {
        base[campo.nombre] = val.length > 0 ? [...val] : ['']
      } else if (val !== undefined && val !== null && val !== '') {
        base[campo.nombre] = [val]
      } else {
        base[campo.nombre] = ['']
      }
    } else if (campo.tipo === 'booleano') {
      if (editando) {
        base[campo.nombre] = typeof val === 'boolean' ? val : undefined
      } else {
        base[campo.nombre] = typeof val === 'boolean' ? val : false
      }
    } else {
      base[campo.nombre] = val !== undefined && val !== null ? val : ''
    }
  }

  return base
}

function InputSimple({ campo, valor, onChange, mono, editando, id }) {
  const soloLectura = esCampoSoloLectura(campo)
  const multiple = esCampoMultiple(campo)
  const claseMono =
    mono || ['ip', 'dominio', 'correo', 'telefono'].includes(campo.tipo) ? 'font-mono' : ''

  if (campo.tipo === 'booleano') {
    if (editando) {
      const sel = valor === true ? 'true' : valor === false ? 'false' : ''
      return (
        <select
          id={id}
          disabled={soloLectura}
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
          disabled={soloLectura}
          className="h-4 w-4 rounded border-slate-700 bg-slate-950 accent-cyan-600"
          checked={valor === true}
          onChange={(e) => onChange(e.target.checked)}
        />
        {campo.etiqueta}
      </label>
    )
  }

  if (esCampoSeleccion(campo)) {
    const opciones = obtenerOpcionesCampo(campo)
    const actual = valor !== undefined && valor !== null ? String(valor) : ''
    const historicoFueraDeCatalogo =
      editando && actual !== '' && !opciones.some((o) => o.valor === actual)

    return (
      <select
        id={id}
        disabled={soloLectura}
        className={claseInput}
        value={actual}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !multiple && !soloLectura}
      >
        <option value="">{soloLectura && !actual ? 'Asignado automáticamente' : 'Selecciona…'}</option>
        {historicoFueraDeCatalogo && (
          <option value={actual}>{actual} (valor histórico)</option>
        )}
        {opciones.map((o) => (
          <option key={o.valor} value={o.valor}>
            {o.etiqueta}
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
        readOnly={soloLectura}
        className={claseInput}
        value={valor ?? ''}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !multiple && !soloLectura}
        placeholder={soloLectura && !valor ? 'Asignado automáticamente' : ''}
      />
    )
  }

  return (
    <input
      id={id}
      type={INPUT_POR_TIPO[campo.tipo] ?? 'text'}
      step={campo.tipo === 'numero' ? 'any' : undefined}
      minLength={soloLectura ? undefined : campo.validacion?.min_length ?? undefined}
      maxLength={soloLectura ? undefined : campo.validacion?.max_length ?? undefined}
      min={soloLectura ? undefined : campo.validacion?.min ?? undefined}
      max={soloLectura ? undefined : campo.validacion?.max ?? undefined}
      readOnly={soloLectura}
      className={`${claseInput} ${claseMono} ${soloLectura ? 'cursor-not-allowed opacity-75' : ''}`}
      value={valor ?? ''}
      onChange={(e) => onChange(e.target.value)}
      required={campo.requerido && !multiple && !soloLectura}
      placeholder={
        soloLectura && !valor
          ? 'Asignado automáticamente'
          : campo.tipo === 'telefono'
          ? '+52 444 123 4567'
          : campo.tipo === 'url'
          ? 'https://'
          : ''
      }
    />
  )
}

function CampoDinamico({ campo, valor, onChange, mono, editando }) {
  if (esCampoOculto(campo)) return null

  const soloLectura = esCampoSoloLectura(campo)
  const id = `campo-${campo.nombre}`
  const etiqueta = (
    <label htmlFor={id} className={claseEtiquetaCampo}>
      {campo.etiqueta || campo.nombre}
      {campo.requerido && !soloLectura && <span className="text-rose-400"> *</span>}
      {soloLectura && <span className="ml-1.5 text-[11px] text-slate-500">(solo lectura)</span>}
    </label>
  )

  if (esCampoMultiple(campo)) {
    const lista = Array.isArray(valor) ? valor : ['']
    return (
      <div className="space-y-2 sm:col-span-2">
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
            {!soloLectura && lista.length > 1 && (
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
        {!soloLectura && (
          <button
            type="button"
            onClick={() => onChange([...lista, ''])}
            className="inline-flex items-center gap-1 text-xs font-medium text-cyan-400 hover:text-cyan-300"
          >
            <Plus className="h-3.5 w-3.5" /> Agregar otro valor
          </button>
        )}
        {campo.ayuda && <p className="text-xs text-slate-500">{campo.ayuda}</p>}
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
      {campo.ayuda && <p className="mt-1 text-xs text-slate-500">{campo.ayuda}</p>}
    </div>
  )
}

function coincidePlantillaExacta(definicion, meta) {
  if (!definicion || typeof definicion !== 'object' || !Array.isArray(definicion.campos)) {
    return false
  }
  if (!meta) return true

  const idDef =
    definicion.id ??
    definicion.id_plantilla ??
    definicion.plantilla_id ??
    definicion.clave_tipo ??
    definicion.clave
  if (meta.id && idDef && String(idDef) !== String(meta.id)) {
    return false
  }
  const versionDef = definicion.version ?? definicion.version_plantilla
  if (meta.version !== undefined && meta.version !== null) {
    if (versionDef === undefined || versionDef === null) return false
    if (Number(versionDef) !== Number(meta.version)) return false
  }
  return true
}

// Durante el alta únicamente se envía EQUIPO_5 (con id y version) o CATALOGO_LOCAL.
// SIN_REFERENCIA es exclusivo de respuestas de consulta y nunca se envía en POST.
function extraerReferenciaAlta(tipo) {
  if (!tipo) return { origen: 'CATALOGO_LOCAL' }
  const ref = tipo.referencia_plantilla
  if (ref && ref.origen === 'EQUIPO_5' && ref.id !== undefined) {
    return {
      origen: 'EQUIPO_5',
      id: ref.id,
      ...(ref.version !== undefined && ref.version !== null ? { version: ref.version } : {}),
    }
  }
  if (tipo.origen_plantilla === 'EQUIPO_5') {
    const id = tipo.id ?? tipo.id_plantilla ?? tipo.plantilla_id ?? tipo.clave
    const version = tipo.version ?? tipo.version_plantilla
    return {
      origen: 'EQUIPO_5',
      id,
      ...(version !== undefined && version !== null ? { version } : {}),
    }
  }
  return { origen: 'CATALOGO_LOCAL' }
}

export default function FormularioEvidencia({
  tipos,
  idCaso,
  caso = null,
  evidencia,
  onRecargarTipos,
  onGuardado,
  onCerrar,
}) {
  const avisar = useAviso()
  const editando = Boolean(evidencia)
  const [clave, setClave] = useState(evidencia?.tipo.clave ?? null)

  const tipoVigente = useMemo(() => tipos.find((t) => t.clave === clave), [tipos, clave])

  const metaPlantilla = useMemo(
    () =>
      evidencia?.referencia_plantilla ||
      evidencia?.atributos?._plantilla ||
      null,
    [evidencia],
  )

  const { definicionActiva, errorPlantillaHistorica, esSinReferencia } = useMemo(() => {
    if (!editando) {
      return {
        definicionActiva: tipoVigente ?? null,
        errorPlantillaHistorica: '',
        esSinReferencia: false,
      }
    }

    if (evidencia?.edicion_habilitada === false || evidencia?.error_plantilla_historica) {
      return {
        definicionActiva: null,
        errorPlantillaHistorica: String(
          evidencia?.error_plantilla_historica ||
            'No fue posible recuperar la definición histórica exacta de esta evidencia. La edición está bloqueada para evitar pérdida de datos.',
        ),
        esSinReferencia: metaPlantilla?.origen === 'SIN_REFERENCIA',
      }
    }

    const historica = normalizarDefinicionObjeto(
      evidencia?.definicion_plantilla ?? evidencia?.plantilla_historica,
      metaPlantilla,
    )

    // Origen EQUIPO_5: exige identidad y versión históricas exactas
    if (metaPlantilla?.origen === 'EQUIPO_5') {
      if (historica && Array.isArray(historica.campos)) {
        if (!coincidePlantillaExacta(historica, metaPlantilla)) {
          return {
            definicionActiva: null,
            errorPlantillaHistorica: `La definición entregada no coincide con la versión exacta de la plantilla histórica (${metaPlantilla?.id || clave} v${metaPlantilla?.version ?? '?'}). Edición bloqueada.`,
            esSinReferencia: false,
          }
        }
        return { definicionActiva: historica, errorPlantillaHistorica: '', esSinReferencia: false }
      }

      const refVigente = tipoVigente?.referencia_plantilla
      const vigenteEsMismaVersion =
        (refVigente?.origen === 'EQUIPO_5' &&
          String(refVigente.id) === String(metaPlantilla.id) &&
          Number(refVigente.version) === Number(metaPlantilla.version)) ||
        (tipoVigente?.origen_plantilla === 'EQUIPO_5' &&
          coincidePlantillaExacta(tipoVigente, metaPlantilla))

      if (!vigenteEsMismaVersion) {
        return {
          definicionActiva: null,
          errorPlantillaHistorica: `No está disponible la definición histórica exacta de la plantilla "${metaPlantilla.id || clave}" (v${metaPlantilla.version ?? '?'}). Se bloquea la edición para evitar sobrescribir atributos con otra versión.`,
          esSinReferencia: false,
        }
      }

      return { definicionActiva: tipoVigente ?? null, errorPlantillaHistorica: '', esSinReferencia: false }
    }

    // Origen CATALOGO_LOCAL o SIN_REFERENCIA: utiliza definicion_plantilla si existe o la definición local aplicable
    const sinRef = metaPlantilla?.origen === 'SIN_REFERENCIA'
    return {
      definicionActiva: historica || tipoVigente || null,
      errorPlantillaHistorica: '',
      esSinReferencia: sinRef,
    }
  }, [editando, evidencia, tipoVigente, clave, metaPlantilla])

  const camposOrdenados = useMemo(
    () => ordenarCampos(definicionActiva?.campos ?? []),
    [definicionActiva],
  )

  const contextoCaso = useMemo(() => ({ idCaso, caso }), [idCaso, caso])

  const [valores, setValores] = useState(() =>
    construirValoresIniciales(camposOrdenados, evidencia?.atributos, editando, contextoCaso),
  )
  const [camposTocados, setCamposTocados] = useState(() => new Set())
  const [fuente, setFuente] = useState(evidencia?.fuente ?? '')
  const [herramienta, setHerramienta] = useState(evidencia?.herramienta ?? '')
  const [fecha, setFecha] = useState(evidencia ? localDesdeIso(evidencia.fecha_obtencion) : localAhora())
  const [notas, setNotas] = useState(evidencia?.notas ?? '')
  const [archivo, setArchivo] = useState(null)
  const [motivo, setMotivo] = useState('')
  const [error, setError] = useState('')
  const [conflictoPlantilla, setConflictoPlantilla] = useState(false)
  const [recargandoTipos, setRecargandoTipos] = useState(false)
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    if (!editando && tipoVigente) {
      setValores(
        construirValoresIniciales(
          ordenarCampos(tipoVigente.campos ?? []),
          null,
          false,
          contextoCaso,
        ),
      )
      setCamposTocados(new Set())
      setConflictoPlantilla(false)
    }
  }, [editando, tipoVigente, contextoCaso])

  useEffect(() => {
    if (editando && definicionActiva) {
      setValores(
        construirValoresIniciales(camposOrdenados, evidencia?.atributos, true, contextoCaso),
      )
      setCamposTocados(new Set())
    }
  }, [editando, definicionActiva, camposOrdenados, evidencia, contextoCaso])

  const atributosHistoricosConservados = useMemo(() => {
    if (!editando || !evidencia?.atributos || !definicionActiva) return []
    const nombresActuales = new Set((definicionActiva.campos ?? []).map((c) => c.nombre))
    return Object.entries(evidencia.atributos).filter(
      ([k]) => k !== '_plantilla' && !nombresActuales.has(k),
    )
  }, [editando, evidencia, definicionActiva])

  async function manejarRecargaPlantilla() {
    if (!onRecargarTipos) return
    setRecargandoTipos(true)
    try {
      await onRecargarTipos()
      setConflictoPlantilla(false)
      setError('')
      avisar('Plantilla actualizada con la versión vigente')
    } catch (e) {
      setError(e.message)
    } finally {
      setRecargandoTipos(false)
    }
  }

  async function guardar(e) {
    e.preventDefault()
    if (errorPlantillaHistorica || !definicionActiva) return
    setError('')
    setConflictoPlantilla(false)

    // Si se edita y no se tocó ningún campo dinámico, se omite "atributos" en el PUT
    const incluirAtributos = !editando || camposTocados.size > 0
    let atributos = undefined

    if (incluirAtributos) {
      atributos = {}
      if (editando && evidencia?.atributos && typeof evidencia.atributos === 'object') {
        for (const [k, v] of Object.entries(evidencia.atributos)) {
          if (k !== '_plantilla') atributos[k] = v
        }
      }

      for (const campo of camposOrdenados) {
        const soloLectura = esCampoSoloLectura(campo)
        const oculto = esCampoOculto(campo)

        if (editando) {
          if (soloLectura || oculto) continue
          if (!camposTocados.has(campo.nombre)) continue
        }

        const raw = valores[campo.nombre]

        // En alta, los campos institucionales ocultos/solo lectura solo se envían si tienen valor inicial definido
        if (!editando && (soloLectura || oculto)) {
          if (esCampoMultiple(campo)) {
            const listaPreset = (Array.isArray(raw) ? raw : [])
              .map((v) => (typeof v === 'string' ? v.trim() : v))
              .filter((v) => v !== '' && v !== null && v !== undefined)
            if (listaPreset.length > 0) {
              atributos[campo.nombre] = campo.tipo === 'numero' ? listaPreset.map(Number) : listaPreset
            }
          } else if (campo.tipo === 'booleano') {
            if (obtenerValorInicialCampo(campo, contextoCaso) !== undefined) {
              atributos[campo.nombre] = Boolean(raw)
            }
          } else if (raw !== '' && raw !== null && raw !== undefined) {
            atributos[campo.nombre] = campo.tipo === 'numero' ? Number(raw) : raw
          }
          continue
        }

        if (esCampoMultiple(campo)) {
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
    }

    setGuardando(true)
    const cuerpoBase = {
      ...(incluirAtributos ? { atributos } : {}),
      fuente,
      herramienta,
      fecha_obtencion: isoDesdeLocal(fecha),
      notas: notas || null,
    }

    try {
      let guardada
      if (editando) {
        guardada = await api.modificarEvidencia(evidencia.id_evidencia, {
          ...cuerpoBase,
          notas: notas ?? '',
          motivo,
        })
        avisar(`Evidencia actualizada (versión ${guardada.version})`)
      } else {
        const payloadAlta = {
          ...cuerpoBase,
          clave_tipo: clave,
          referencia_plantilla: extraerReferenciaAlta(definicionActiva),
        }
        guardada = await api.crearEvidencia(idCaso, payloadAlta)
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
      if (err?.status === 409 || err?.estado === 409) {
        setConflictoPlantilla(true)
        setError(
          err.message ||
            'La versión de la plantilla cambió mientras completabas el formulario. Recarga la plantilla para continuar sin perder consistencia.',
        )
      } else {
        setError(err.message)
      }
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

  const claveRender = definicionActiva?.clave_tipo || definicionActiva?.clave || clave || 'CORREO'
  const nombreRender = definicionActiva?.nombre || tipoVigente?.nombre || claveRender
  const { icono: Icono, color } = estiloTipo(claveRender)
  const refMostrar =
    metaPlantilla ||
    definicionActiva?.referencia_plantilla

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
          {esSinReferencia && (
            <p className="rounded-md border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-300">
              Evidencia histórica sin referencia de plantilla (<span className="font-mono">SIN_REFERENCIA</span>): se edita con la definición local vigente conservando sus atributos previos.
            </p>
          )}

          <fieldset>
            <legend className="mb-3 flex w-full items-center justify-between text-sm font-medium text-slate-200">
              <span className="flex items-center gap-2">
                <Icono className={`h-4 w-4 ${color}`} /> Datos de la entidad
              </span>
              {!editando && (
                <button
                  type="button"
                  onClick={() => (setClave(null), setValores({}), setCamposTocados(new Set()), setConflictoPlantilla(false))}
                  className="flex items-center gap-1 text-xs text-slate-400 hover:text-cyan-400"
                >
                  <ArrowLeft className="h-3.5 w-3.5" /> Cambiar tipo
                </button>
              )}
            </legend>
            <div className="grid gap-3 sm:grid-cols-2">
              {camposOrdenados.map((campo, idx) => {
                const anterior = idx > 0 ? camposOrdenados[idx - 1] : null
                const mostrarSeccion =
                  campo.seccion && campo.seccion !== anterior?.seccion && !esCampoOculto(campo)
                return (
                  <div key={campo.nombre} className="contents">
                    {mostrarSeccion && (
                      <p className="mt-1 border-b border-slate-800/80 pb-1 text-xs font-medium uppercase tracking-wider text-slate-400 sm:col-span-2">
                        {campo.seccion}
                      </p>
                    )}
                    <CampoDinamico
                      campo={campo}
                      mono={TIPOS_MONO.has(claveRender) && campo.principal}
                      valor={valores[campo.nombre]}
                      editando={editando}
                      onChange={(v) => {
                        setCamposTocados((prev) => new Set(prev).add(campo.nombre))
                        setValores((actual) => ({ ...actual, [campo.nombre]: v }))
                      }}
                    />
                  </div>
                )
              })}
            </div>
            {(refMostrar?.origen === 'EQUIPO_5' || definicionActiva?.origen_plantilla === 'EQUIPO_5') && (
              <p className="mt-2 text-xs text-slate-500">
                Campos definidos por la plantilla del Equipo 5
                {(refMostrar?.version ?? definicionActiva?.version ?? definicionActiva?.version_plantilla) !== undefined
                  ? ` (versión ${refMostrar?.version ?? definicionActiva?.version ?? definicionActiva?.version_plantilla}).`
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
                <span className="truncate">
                  {archivo
                    ? archivo.name
                    : `Selecciona la imagen o documento (máx. ${MAX_MB_ARCHIVO} MB, se calculará su SHA-256)`}
                </span>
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

          {conflictoPlantilla && onRecargarTipos && (
            <div className="flex items-center justify-between rounded-md border border-amber-800/80 bg-amber-950/40 px-3 py-2 text-xs text-amber-200">
              <span>La definición de la plantilla cambió antes de guardar.</span>
              <Boton
                type="button"
                variante="secundario"
                cargando={recargandoTipos}
                onClick={manejarRecargaPlantilla}
              >
                <RefreshCw className="h-3.5 w-3.5" /> Recargar plantilla
              </Boton>
            </div>
          )}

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
