import { encabezadosSesion } from '../lib/sesion.js'

const API_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
const BASE = `${API_URL}/api/v1/capturista`
const MAX_BYTES_ARCHIVO = 20 * 1024 * 1024 // 20 MB

const EXTENSIONES_PERMITIDAS = new Set([
  'pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp', 'txt', 'csv', 'json', 'docx', 'xlsx',
])
const EXTENSIONES_IMAGEN = new Set(['png', 'jpg', 'jpeg', 'gif', 'webp'])

export class ErrorApi extends Error {
  constructor(mensaje, estado, datos) {
    super(mensaje)
    this.estado = estado
    this.datos = datos
  }
}

function notificarErrorAutorizacion(estado, mensaje) {
  if (estado === 401 || estado === 403) {
    try {
      window.dispatchEvent(
        new CustomEvent('udint:auth-error', {
          detail: { status: estado, message: mensaje },
        }),
      )
    } catch {
      // Ignorar fuera del navegador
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

async function solicitar(ruta, { metodo = 'GET', cuerpo, formData, params } = {}) {
  const url = new URL(`${BASE}${ruta}`)
  Object.entries(params ?? {}).forEach(([clave, valor]) => {
    if (valor !== undefined && valor !== null && valor !== '') url.searchParams.set(clave, valor)
  })
  const headers = { ...encabezadosSesion() }
  let body
  if (formData) body = formData
  else if (cuerpo !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(cuerpo)
  }

  let respuesta
  try {
    respuesta = await fetch(url, { method: metodo, headers, body })
  } catch {
    throw new ErrorApi('No hay conexión con el servidor del Módulo Capturista', 0)
  }
  if (respuesta.status === 204) return null

  const json = await respuesta.json().catch(() => null)
  if (!respuesta.ok || json?.ok === false) {
    const mensaje = extraerMensajeError(json, respuesta.status)
    notificarErrorAutorizacion(respuesta.status, mensaje)
    throw new ErrorApi(mensaje, respuesta.status, json?.data)
  }
  return json && typeof json === 'object' && 'data' in json ? json.data : json
}

export const api = {
  casosAsignados: (params) => solicitar('/casos-asignados', { params }),
  tiposEntidad: () => solicitar('/tipos-entidad'),
  tiposRelacion: () => solicitar('/tipos-relacion'),
  etiquetas: () => solicitar('/etiquetas'),
  resumenCaso: (idCaso) => solicitar(`/casos/${idCaso}/resumen`),
  evidencias: (idCaso, params) => solicitar(`/casos/${idCaso}/evidencias`, { params }),
  grafo: (idCaso) => solicitar(`/casos/${idCaso}/grafo`),
  crearEvidencia: (idCaso, cuerpo) =>
    solicitar(`/casos/${idCaso}/evidencias`, { metodo: 'POST', cuerpo }),
  evidencia: (id) => solicitar(`/evidencias/${id}`),
  modificarEvidencia: (id, cuerpo) => solicitar(`/evidencias/${id}`, { metodo: 'PUT', cuerpo }),
  bajaEvidencia: (id, motivo) =>
    solicitar(`/evidencias/${id}/baja`, { metodo: 'PATCH', cuerpo: { motivo } }),
  custodia: (id) => solicitar(`/evidencias/${id}/custodia`),
  subirArchivo: (id, archivo, claveTipo = '') => {
    if (!archivo) throw new ErrorApi('Selecciona un archivo antes de subir.', 422)
    if (archivo.size === 0) throw new ErrorApi('El archivo está vacío (0 bytes).', 422)
    if (archivo.size > MAX_BYTES_ARCHIVO) {
      throw new ErrorApi('El archivo supera el límite máximo permitido de 20 MB.', 413)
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
    return solicitar(`/evidencias/${id}/archivos`, { metodo: 'POST', formData })
  },
  verificarArchivo: (idArchivo) => solicitar(`/archivos/${idArchivo}/verificacion`),
  relacionar: (id, cuerpo) => solicitar(`/evidencias/${id}/relaciones`, { metodo: 'POST', cuerpo }),
  bajaRelacion: (idRelacion, motivo) =>
    solicitar(`/relaciones/${idRelacion}/baja`, { metodo: 'PATCH', cuerpo: { motivo } }),
  etiquetar: (id, cuerpo) => solicitar(`/evidencias/${id}/etiquetas`, { metodo: 'POST', cuerpo }),
  quitarEtiqueta: (id, idEtiqueta) =>
    solicitar(`/evidencias/${id}/etiquetas/${idEtiqueta}`, { metodo: 'DELETE' }),
}

export async function descargarArchivo(archivo) {
  const respuesta = await fetch(`${BASE}/archivos/${archivo.id_archivo}/descarga`, {
    headers: encabezadosSesion(),
  })
  if (!respuesta.ok) {
    const json = await respuesta.json().catch(() => null)
    const mensaje = extraerMensajeError(json, respuesta.status)
    notificarErrorAutorizacion(respuesta.status, mensaje)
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
