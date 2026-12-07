import { encabezadosSesion } from '../lib/sesion.js'

// Misma variable que usa el resto del frontend unificado (services/udintApi.js)
const API_URL = (import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
const BASE = `${API_URL}/api/v1/capturista`

export class ErrorApi extends Error {
  constructor(mensaje, estado, datos) {
    super(mensaje)
    this.estado = estado
    this.datos = datos
  }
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
  const json = await respuesta.json().catch(() => null)
  if (!respuesta.ok || json?.ok === false) {
    const detalle = Array.isArray(json?.data)
      ? json.data.map((e) => `${e.campo}: ${e.mensaje}`).join(' · ')
      : ''
    throw new ErrorApi(
      [json?.mensaje ?? `Error ${respuesta.status}`, detalle].filter(Boolean).join(' — '),
      respuesta.status,
      json?.data,
    )
  }
  return json?.data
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
  subirArchivo: (id, archivo) => {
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

// Los archivos no tienen URL pública: se descargan con la sesión y se
// entregan al navegador como blob.
export async function descargarArchivo(archivo) {
  const respuesta = await fetch(`${BASE}/archivos/${archivo.id_archivo}/descarga`, {
    headers: encabezadosSesion(),
  })
  if (!respuesta.ok) {
    const json = await respuesta.json().catch(() => null)
    throw new ErrorApi(json?.mensaje ?? 'No se pudo descargar el archivo', respuesta.status)
  }
  const url = URL.createObjectURL(await respuesta.blob())
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = archivo.nombre_original
  enlace.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
