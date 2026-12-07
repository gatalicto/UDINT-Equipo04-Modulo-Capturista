const DEFAULT_API_BASE_URL = 'http://localhost:8000';
const MAX_FILE_BYTES = 20 * 1024 * 1024; // 20 MB

const EXTENSIONES_PERMITIDAS = new Set([
  'pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp', 'txt', 'csv', 'json', 'docx', 'xlsx',
]);
const EXTENSIONES_IMAGEN = new Set(['png', 'jpg', 'jpeg', 'gif', 'webp']);

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
).replace(/\/$/, '');

export class CapturistaApiError extends Error {
  constructor(message, { status = 0, detail = '' } = {}) {
    super(message);
    this.name = 'CapturistaApiError';
    this.status = status;
    this.detail = detail;
  }
}

export function getDevAuthConfig() {
  try {
    return {
      enabled: window.localStorage.getItem('udint_dev_auth') !== 'false',
      userId: window.localStorage.getItem('udint_dev_user_id') || '1',
      rol: window.localStorage.getItem('udint_dev_rol') || 'ADMINISTRADOR',
    };
  } catch {
    return { enabled: true, userId: '1', rol: 'ADMINISTRADOR' };
  }
}

export function setDevAuthConfig({ enabled, userId, rol }) {
  try {
    window.localStorage.setItem('udint_dev_auth', String(enabled));
    if (userId) window.localStorage.setItem('udint_dev_user_id', String(userId));
    if (rol) window.localStorage.setItem('udint_dev_rol', String(rol));
  } catch {
    // Ignorar si localStorage no está disponible
  }
}

function getAuthToken() {
  if (import.meta.env.VITE_API_TOKEN) return import.meta.env.VITE_API_TOKEN;
  try {
    return window.localStorage.getItem('udint_token') || '';
  } catch {
    return '';
  }
}

function buildAuthHeaders() {
  const headers = {};
  const token = getAuthToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const dev = getDevAuthConfig();
  if (dev.enabled) {
    headers['X-Dev-User-Id'] = String(dev.userId || '1');
    headers['X-Dev-Rol'] = String(dev.rol || 'ADMINISTRADOR');
  }
  return headers;
}

function formatFastApiDetail(payload, status) {
  const detail = payload?.detail;
  if (typeof detail === 'string' && detail.trim()) return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((err) => {
        const campo = Array.isArray(err.loc) ? err.loc.slice(1).join('.') : '';
        return campo ? `${campo}: ${err.msg}` : err.msg;
      })
      .join(' | ');
  }
  return payload?.mensaje || payload?.error || `Error HTTP ${status}`;
}

async function requestJson(path, { method = 'GET', query, body } = {}) {
  const url = new URL(`${API_BASE_URL}${path}`);
  if (query) {
    Object.entries(query).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') {
        url.searchParams.set(k, String(v));
      }
    });
  }

  const headers = {
    Accept: 'application/json',
    ...buildAuthHeaders(),
  };

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  let response;
  try {
    response = await fetch(url.toString(), {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    throw new CapturistaApiError('No se pudo conectar con el backend de UDINT.', {
      status: 0,
      detail: err?.message || 'Error de red',
    });
  }

  if (response.status === 204) return null;

  const contentType = response.headers.get('content-type') || '';
  const payload = contentType.includes('application/json')
    ? await response.json()
    : null;

  if (!response.ok) {
    const msg = formatFastApiDetail(payload, response.status);
    throw new CapturistaApiError(msg, { status: response.status, detail: msg });
  }

  if (payload && typeof payload === 'object' && 'data' in payload) {
    return payload.data;
  }
  return payload;
}

// --- Catálogos y casos ---
export function listarCasosAsignados({ estatus, q } = {}) {
  return requestJson('/api/v1/capturista/casos-asignados', {
    query: { estatus, q },
  });
}

export function listarTiposEntidad() {
  return requestJson('/api/v1/capturista/tipos-entidad');
}

export function listarEtiquetas() {
  return requestJson('/api/v1/capturista/etiquetas');
}

export function listarTiposRelacion() {
  return requestJson('/api/v1/capturista/tipos-relacion');
}

// --- Evidencias ---
export function buscarEvidencias(idCaso, params = {}) {
  return requestJson(`/api/v1/capturista/casos/${idCaso}/evidencias`, {
    query: {
      page: params.page ?? 1,
      limit: params.limit ?? 20,
      q: params.q,
      tipo: params.tipo,
      etiqueta: params.etiqueta,
      id_capturista: params.id_capturista,
      desde: params.desde,
      hasta: params.hasta,
      con_archivo: params.con_archivo,
      incluir_bajas: params.incluir_bajas ?? false,
      incluir_contenido: false,
    },
  });
}

export function registrarEvidencia(idCaso, payload) {
  return requestJson(`/api/v1/capturista/casos/${idCaso}/evidencias`, {
    method: 'POST',
    body: payload,
  });
}

export function consultarEvidencia(idEvidencia) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}`);
}

export function modificarEvidencia(idEvidencia, payload) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}`, {
    method: 'PUT',
    body: payload,
  });
}

export function darDeBajaEvidencia(idEvidencia, motivo) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}/baja`, {
    method: 'PATCH',
    body: { motivo },
  });
}

export function consultarCustodia(idEvidencia) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}/custodia`);
}

// --- Archivos y SHA-256 ---
export async function cargarArchivo(idEvidencia, file, claveTipoEntidad = '') {
  if (!file) {
    throw new CapturistaApiError('Selecciona un archivo antes de subir.', { status: 422 });
  }
  if (file.size === 0) {
    throw new CapturistaApiError('El archivo está vacío (0 bytes).', { status: 422 });
  }
  if (file.size > MAX_FILE_BYTES) {
    throw new CapturistaApiError('El archivo supera el límite máximo permitido de 20 MB.', {
      status: 413,
    });
  }

  const ext = (file.name.split('.').pop() || '').toLowerCase();
  if (!EXTENSIONES_PERMITIDAS.has(ext)) {
    throw new CapturistaApiError(
      `Formato .${ext} no permitido. Usa PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX o XLSX.`,
      { status: 415 }
    );
  }
  if (claveTipoEntidad === 'IMAGEN' && !EXTENSIONES_IMAGEN.has(ext)) {
    throw new CapturistaApiError(
      'Las evidencias de tipo IMAGEN solo aceptan PNG, JPG, GIF o WEBP.',
      { status: 415 }
    );
  }

  const formData = new FormData();
  formData.append('archivo', file);

  let response;
  try {
    response = await fetch(
      `${API_BASE_URL}/api/v1/capturista/evidencias/${idEvidencia}/archivos`,
      {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          ...buildAuthHeaders(),
        },
        body: formData,
      }
    );
  } catch (err) {
    throw new CapturistaApiError('Error de red al subir el archivo.', {
      status: 0,
      detail: err?.message || '',
    });
  }

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const msg = formatFastApiDetail(payload, response.status);
    throw new CapturistaApiError(msg, { status: response.status, detail: msg });
  }
  return payload?.data ?? payload;
}

export function verificarIntegridadArchivo(idArchivo) {
  return requestJson(`/api/v1/capturista/archivos/${idArchivo}/verificacion`);
}

export async function descargarArchivo(idArchivo, nombreFallback = 'evidencia') {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/capturista/archivos/${idArchivo}/descarga`,
    {
      method: 'GET',
      headers: buildAuthHeaders(),
    }
  );

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const msg = formatFastApiDetail(payload, response.status);
    throw new CapturistaApiError(msg, { status: response.status, detail: msg });
  }

  const hashHeader = response.headers.get('X-Hash-SHA256') || '';
  const blob = await response.blob();
  const objectUrl = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = objectUrl;
  a.download = nombreFallback;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(objectUrl);

  return { hashSha256: hashHeader };
}

// --- Relaciones, grafo y etiquetas ---
export function relacionarEvidencias(idEvidencia, payload) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}/relaciones`, {
    method: 'POST',
    body: payload,
  });
}

export function quitarRelacion(idRelacion, motivo) {
  return requestJson(`/api/v1/capturista/relaciones/${idRelacion}/baja`, {
    method: 'PATCH',
    body: { motivo },
  });
}

export function obtenerGrafoCaso(idCaso) {
  return requestJson(`/api/v1/capturista/casos/${idCaso}/grafo`);
}

export function etiquetarEvidencia(idEvidencia, payload) {
  return requestJson(`/api/v1/capturista/evidencias/${idEvidencia}/etiquetas`, {
    method: 'POST',
    body: payload,
  });
}

export function quitarEtiqueta(idEvidencia, idEtiqueta) {
  return requestJson(
    `/api/v1/capturista/evidencias/${idEvidencia}/etiquetas/${idEtiqueta}`,
    { method: 'DELETE' }
  );
}

// --- Resumen y estadísticas (solo ADMINISTRADOR) ---
export function obtenerResumenCaso(idCaso) {
  return requestJson(`/api/v1/capturista/casos/${idCaso}/resumen`);
}

export function obtenerEstadisticas({ id_caso, desde, hasta } = {}) {
  return requestJson('/api/v1/capturista/estadisticas', {
    query: { id_caso, desde, hasta },
  });
}
