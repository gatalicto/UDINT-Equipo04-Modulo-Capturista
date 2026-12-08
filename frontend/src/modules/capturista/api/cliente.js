import { tokenActual } from '../lib/sesion.js'

const API_BASE = import.meta.env.VITE_API_URL || '/api/v1/capturista'
export const MAX_MB_ARCHIVO = 25

function extraerDetalleYMensaje(body, status) {
  const rawDetail = body && typeof body === 'object' && 'detail' in body ? body.detail : body

  if (typeof rawDetail === 'string' && rawDetail.trim()) {
    return {
      detail: { mensaje: rawDetail },
      mensaje: rawDetail,
    }
  }

  if (Array.isArray(rawDetail)) {
    const textos = rawDetail
      .map((item) => {
        if (typeof item === 'string') return item
        const campo = Array.isArray(item?.loc) ? item.loc.slice(1).join('.') : ''
        const msg = item?.msg || item?.mensaje || JSON.stringify(item)
        return campo ? `${campo}: ${msg}` : msg
      })
      .filter(Boolean)
    const mensaje = textos.join(' · ') || `Error de validación (${status})`
    return {
      detail: {
        codigo: 'VALIDACION_ERROR',
        mensaje,
        errores: rawDetail,
      },
      mensaje,
    }
  }

  if (rawDetail && typeof rawDetail === 'object') {
    const mensaje =
      rawDetail.mensaje ||
      rawDetail.message ||
      rawDetail.error ||
      `Error HTTP ${status}`
    return {
      detail: { ...rawDetail },
      mensaje,
    }
  }

  const fallback = `Error HTTP ${status}`
  return {
    detail: { mensaje: fallback },
    mensaje: fallback,
  }
}

async function construirErrorHttp(res) {
  let body = null
  const tipoContenido = res.headers.get('content-type') || ''
  try {
    if (tipoContenido.includes('application/json')) {
      body = await res.json()
    } else {
      const texto = await res.text()
      if (texto) body = texto
    }
  } catch {
    body = null
  }

  const { detail, mensaje } = extraerDetalleYMensaje(body, res.status)
  const err = new Error(mensaje)
  err.status = res.status
  err.estado = res.status
  err.detail = detail
  if (detail?.codigo !== undefined) err.codigo = detail.codigo
  if (detail?.version_vigente !== undefined) err.version_vigente = detail.version_vigente
  return err
}

function encabezadosBase(esFormData = false) {
  const headers = {}
  if (!esFormData) headers['Content-Type'] = 'application/json'
  const token = typeof tokenActual === 'function' ? tokenActual() : null
  if (token) headers.Authorization = `Bearer ${token}`
  return headers
}

async function peticion(ruta, opciones = {}) {
  const { method = 'GET', body, signal, esFormData = false } = opciones
  try {
    const res = await fetch(`${API_BASE}${ruta}`, {
      method,
      signal,
      headers: encabezadosBase(esFormData),
      body: body === undefined ? undefined : esFormData ? body : JSON.stringify(body),
    })

    if (!res.ok) {
      throw await construirErrorHttp(res)
    }

    if (res.status === 204) return null
    return await res.json()
  } catch (err) {
    if (err?.name === 'AbortError' || signal?.aborted) {
      const abortErr = new Error('Solicitud cancelada')
      abortErr.aborted = true
      throw abortErr
    }
    throw err
  }
}

function construirQuery(params = {}) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') {
      search.set(k, String(v))
    }
  })
  const qs = search.toString()
  return qs ? `?${qs}` : ''
}

export async function descargarArchivo(archivo) {
  const res = await fetch(`${API_BASE}/archivos/${archivo.id_archivo}/descargar`, {
    headers: encabezadosBase(true),
  })
  if (!res.ok) {
    throw await construirErrorHttp(res)
  }
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = archivo.nombre_original || `archivo-${archivo.id_archivo}`
  document.body.appendChild(enlace)
  enlace.click()
  enlace.remove()
  URL.revokeObjectURL(url)
}

export const api = {
  casosAsignados: (params = {}, opts = {}) =>
    peticion(`/casos${construirQuery(params)}`, opts),

  tiposEntidad: (opts = {}) => peticion('/tipos-entidad', opts),

  resumenCaso: (idCaso, opts = {}) => peticion(`/casos/${idCaso}/resumen`, opts),

  etiquetas: (opts = {}) => peticion('/etiquetas', opts),

  grafo: (idCaso, opts = {}) => peticion(`/casos/${idCaso}/grafo`, opts),

  evidencias: (idCaso, params = {}, opts = {}) =>
    peticion(`/casos/${idCaso}/evidencias${construirQuery(params)}`, opts),

  evidencia: (idEvidencia, opts = {}) => peticion(`/evidencias/${idEvidencia}`, opts),

  crearEvidencia: (idCaso, datos, opts = {}) =>
    peticion(`/casos/${idCaso}/evidencias`, { ...opts, method: 'POST', body: datos }),

  modificarEvidencia: (idEvidencia, datos, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}`, { ...opts, method: 'PUT', body: datos }),

  bajaEvidencia: (idEvidencia, motivo, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}/baja`, {
      ...opts,
      method: 'PATCH',
      body: { motivo },
    }),

  subirArchivo: (idEvidencia, archivo, claveTipo, opts = {}) => {
    const form = new FormData()
    form.append('archivo', archivo)
    if (claveTipo) form.append('clave_tipo', claveTipo)
    return peticion(`/evidencias/${idEvidencia}/archivos`, {
      ...opts,
      method: 'POST',
      body: form,
      esFormData: true,
    })
  },

  verificarArchivo: (idArchivo, opts = {}) =>
    peticion(`/archivos/${idArchivo}/verificar`, { ...opts, method: 'POST' }),

  tiposRelacion: (opts = {}) => peticion('/tipos-relacion', opts),

  relacionar: (idEvidencia, datos, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}/relaciones`, {
      ...opts,
      method: 'POST',
      body: datos,
    }),

  bajaRelacion: (idRelacion, motivo, opts = {}) =>
    peticion(`/relaciones/${idRelacion}/baja`, {
      ...opts,
      method: 'PATCH',
      body: { motivo },
    }),

  etiquetar: (idEvidencia, datos, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}/etiquetas`, {
      ...opts,
      method: 'POST',
      body: datos,
    }),

  quitarEtiqueta: (idEvidencia, idEtiqueta, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}/etiquetas/${idEtiqueta}`, {
      ...opts,
      method: 'DELETE',
    }),

  custodia: (idEvidencia, opts = {}) =>
    peticion(`/evidencias/${idEvidencia}/custodia`, opts),
}
