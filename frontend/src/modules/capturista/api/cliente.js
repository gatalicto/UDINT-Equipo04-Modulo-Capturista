import {
  encabezadosSesion,
  guardarUsuarioActual,
  invalidarSesionLocal,
} from '../lib/sesion.js'

const API_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
const BASE = `${API_URL}/api/v1/capturista`

const maxMbEnv = Number(import.meta.env?.VITE_EVIDENCIAS_MAX_MB)
export const MAX_MB_ARCHIVO = Number.isFinite(maxMbEnv) && maxMbEnv > 0 ? maxMbEnv : 20
export const MAX_BYTES_ARCHIVO = MAX_MB_ARCHIVO * 1024 * 1024

const EXTENSIONES_PERMITIDAS = new Set([
  'pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp', 'txt', 'csv', 'json', 'docx', 'xlsx',
])
const EXTENSIONES_IMAGEN = new Set(['png', 'jpg', 'jpeg', 'gif', 'webp'])

export class ErrorApi extends Error {
  constructor(mensaje, estado, datos, { aborted = false } = {}) {
    super(mensaje)
    this.estado = estado
    this.status = estado
    this.datos = datos
    this.aborted = aborted
  }
}

function manejarRespuestaNoAutorizada(estado, mensaje, omitirEventoGlobal = false) {
  if (estado === 401) {
    invalidarSesionLocal()
  }
  if (!omitirEventoGlobal && (estado === 401 || estado === 403)) {
    try {
      window.dispatchEvent(
        new CustomEvent('udint:auth-error', {
          detail: { status: estado, message: mensaje },
        }),
      )
    } catch {
      // Ignorar fuera de navegador
    }
  }
}

function extraerMensajeError(json, estado) {
  const detail = json?.detail
  if (typeof detail === 'string' && detail.trim()) return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((err) => {
        const campo = Array.isArray(err.loc) ? err.loc.slice(1).join('.') : ''
        return campo ? `${campo}: ${err.msg}` : err.msg
      })
      .join(' · ')
  }
  const detalleLegacy = Array.isArray(json?.data)
    ? json.data.map((e) => `${e.campo}: ${e.mensaje}`).join(' · ')
    : ''
  return [json?.mensaje ?? json?.error ?? `Error ${estado}`, detalleLegacy].filter(Boolean).join(' — ')
}

async function solicitar(
  ruta,
  { metodo = 'GET', cuerpo, formData, params, signal, baseUrl = BASE, omitirEventoAuth = false } = {},
) {
  const url = new URL(`${baseUrl}${ruta}`)
  Object.entries(params ?? {}).forEach(([clave, valor]) => {
    if (valor !== undefined && valor !== null && valor !== '') {
      url.searchParams.set(clave, String(valor))
    }
  })

  const headers = {
    Accept: 'application/json',
    ...encabezadosSesion(),
  }
  let body
  if (formData) {
    body = formData
  } else if (cuerpo !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(cuerpo)
  }

  let respuesta
  try {
    respuesta = await fetch(url.toString(), { method: metodo, headers, body, signal })
  } catch (err) {
    if (err?.name === 'AbortError' || signal?.aborted) {
      throw new ErrorApi('Solicitud cancelada.', 0, null, { aborted: true })
    }
    throw new ErrorApi('No hay conexión con el servidor del Módulo Capturista.', 0)
  }

  if (respuesta.status === 204) return null

  const json = await respuesta.json().catch(() => null)
  if (!respuesta.ok || json?.ok === false) {
    const mensaje = extraerMensajeError(json, respuesta.status)
    manejarRespuestaNoAutorizada(respuesta.status, mensaje, omitirEventoAuth)
    throw new ErrorApi(mensaje, respuesta.status, json?.data)
  }

  return json && typeof json === 'object' && 'data' in json ? json.data : json
}

export const api = {
  perfilInstitucional: ({ signal } = {}) =>
    solicitar('/auth/perfil', {
      baseUrl: `${API_URL}/api/v1`,
      signal,
      omitirEventoAuth: true,
    }).then((datos) => {
      if (datos && typeof datos === 'object') {
        guardarUsuarioActual(datos)
      }
      return datos
    }),

  casosAsignados: (params, { signal } = {}) =>
    solicitar('/casos-asignados', { params, signal }),

  tiposEntidad: ({ signal } = {}) =>
    solicitar('/tipos-entidad', { signal }),

  tiposRelacion: ({ signal } = {}) =>
    solicitar('/tipos-relacion', { signal }),

  etiquetas: ({ signal } = {}) =>
    solicitar('/etiquetas', { signal }),

  resumenCaso: (idCaso, { signal } = {}) =>
    solicitar(`/casos/${idCaso}/resumen`, { signal }),

  estadisticas: (params, { signal } = {}) =>
    solicitar('/estadisticas', { params, signal }),

  evidencias: (idCaso, params, { signal } = {}) =>
    solicitar(`/casos/${idCaso}/evidencias`, { params, signal }),

  grafo: (idCaso, { signal } = {}) =>
    solicitar(`/casos/${idCaso}/grafo`, { signal }),

  crearEvidencia: (idCaso, cuerpo, { signal } = {}) =>
    solicitar(`/casos/${idCaso}/evidencias`, { metodo: 'POST', cuerpo, signal }),

  evidencia: (id, { signal } = {}) =>
    solicitar(`/evidencias/${id}`, { signal }),

  modificarEvidencia: (id, cuerpo, { signal } = {}) =>
    solicitar(`/evidencias/${id}`, { metodo: 'PUT', cuerpo, signal }),

  bajaEvidencia: (id, motivo, { signal } = {}) =>
    solicitar(`/evidencias/${id}/baja`, { metodo: 'PATCH', cuerpo: { motivo }, signal }),

  custodia: (id, { signal } = {}) =>
    solicitar(`/evidencias/${id}/custodia`, { signal }),

  subirArchivo: (id, archivo, claveTipo = '', { signal } = {}) => {
    if (!archivo) throw new ErrorApi('Selecciona un archivo antes de subir.', 422)
    if (archivo.size === 0) throw new ErrorApi('El archivo está vacío (0 bytes).', 422)
    if (archivo.size > MAX_BYTES_ARCHIVO) {
      throw new ErrorApi(
        `El archivo supera el límite máximo permitido de ${MAX_MB_ARCHIVO} MB.`,
        413,
      )
    }
    const ext = (archivo.name.split('.').pop() || '').toLowerCase()
    if (!EXTENSIONES_PERMITIDAS.has(ext)) {
      throw new ErrorApi(
        `Formato .${ext} no permitido. Usa PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX o XLSX.`,
        415,
      )
    }
    if (claveTipo === 'IMAGEN' && !EXTENSIONES_IMAGEN.has(ext)) {
      throw new ErrorApi('Las evidencias de tipo IMAGEN solo aceptan PNG, JPG, GIF o WEBP.', 415)
    }

    const formData = new FormData()
    formData.append('archivo', archivo)
    return solicitar(`/evidencias/${id}/archivos`, { metodo: 'POST', formData, signal })
  },

  verificarArchivo: (idArchivo, { signal } = {}) =>
    solicitar(`/archivos/${idArchivo}/verificacion`, { signal }),

  relacionar: (id, cuerpo, { signal } = {}) =>
    solicitar(`/evidencias/${id}/relaciones`, { metodo: 'POST', cuerpo, signal }),

  bajaRelacion: (idRelacion, motivo, { signal } = {}) =>
    solicitar(`/relaciones/${idRelacion}/baja`, { metodo: 'PATCH', cuerpo: { motivo }, signal }),

  etiquetar: (id, cuerpo, { signal } = {}) =>
    solicitar(`/evidencias/${id}/etiquetas`, { metodo: 'POST', cuerpo, signal }),

  quitarEtiqueta: (id, idEtiqueta, { signal } = {}) =>
    solicitar(`/evidencias/${id}/etiquetas/${idEtiqueta}`, { metodo: 'DELETE', signal }),
}

export async function descargarArchivo(archivo, { signal } = {}) {
  let respuesta
  try {
    respuesta = await fetch(`${BASE}/archivos/${archivo.id_archivo}/descarga`, {
      headers: encabezadosSesion(),
      signal,
    })
  } catch (err) {
    if (err?.name === 'AbortError' || signal?.aborted) {
      throw new ErrorApi('Descarga cancelada.', 0, null, { aborted: true })
    }
    throw new ErrorApi('No se pudo conectar para descargar el archivo.', 0)
  }

  if (!respuesta.ok) {
    const json = await respuesta.json().catch(() => null)
    const mensaje = extraerMensajeError(json, respuesta.status)
    manejarRespuestaNoAutorizada(respuesta.status, mensaje)
    throw new ErrorApi(mensaje, respuesta.status)
  }
  const hashSha256 = respuesta.headers.get('X-Hash-SHA256') || ''
  const url = URL.createObjectURL(await respuesta.blob())
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = archivo.nombre_original
  enlace.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
  return { hashSha256 }
}
