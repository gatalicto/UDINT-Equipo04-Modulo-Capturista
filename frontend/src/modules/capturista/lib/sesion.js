// Sesión del usuario.
// Equipo 2 almacena el JWT en localStorage y sessionStorage con la clave "token",
// y los datos del usuario en localStorage con la clave "usuario_actual".
// Los encabezados provisionales X-Dev-* SOLO se envían si VITE_DEV_AUTH_ENABLED=true
// y no existe un JWT institucional.
export const EVENTO_SESION = 'sesion:actualizada'

const CLAVES_TOKEN = ['access_token', 'token', 'jwt_token', 'auth_token']
const CLAVES_USUARIO = ['usuario_actual', 'usuario', 'perfil_usuario', 'user']
const EVENTOS_SESION = [
  EVENTO_SESION,
  'sesion-actualizada',
  'auth:changed',
  'auth:login',
  'auth:logout',
]

function leerStorage(clave) {
  try {
    return window.sessionStorage?.getItem(clave) ?? window.localStorage?.getItem(clave) ?? null
  } catch {
    return null
  }
}

export function tokenSesion() {
  for (const clave of CLAVES_TOKEN) {
    const valor = leerStorage(clave)
    if (typeof valor === 'string' && valor.trim() !== '') {
      return valor.trim()
    }
  }
  return null
}

export function encabezadosSesion(extra = {}) {
  const headers = { ...extra }
  const token = tokenSesion()
  if (token) {
    headers.Authorization = `Bearer ${token}`
  }
  return headers
}

export function usuarioActual() {
  for (const clave of CLAVES_USUARIO) {
    const raw = leerStorage(clave)
    if (!raw) continue
    try {
      const parsed = JSON.parse(raw)
      if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
        return parsed
      }
    } catch {
      // Ignorar entradas que no sean JSON válido
    }
  }
  return null
}

export function sesionActual() {
  const token = tokenSesion()
  const usuario = usuarioActual()
  if (!token && !usuario) return null
  return { token, usuario }
}

export function rolActual(perfilInstitucional = null) {
  const fuente = perfilInstitucional || usuarioActual()
  const rol =
    fuente?.rol_general ??
    fuente?.rol ??
    fuente?.role ??
    fuente?.usuario?.rol_general ??
    fuente?.usuario?.rol ??
    ''
  return typeof rol === 'string' ? rol.trim().toUpperCase() : ''
}

export function guardarSesion({ token, usuario } = {}) {
  try {
    if (typeof token === 'string' && token.trim() !== '') {
      window.sessionStorage?.setItem('access_token', token.trim())
    }
    if (usuario && typeof usuario === 'object') {
      window.sessionStorage?.setItem('usuario_actual', JSON.stringify(usuario))
    }
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new CustomEvent(EVENTO_SESION))
    }
  } catch {
    // Ignorar errores de almacenamiento restringido
  }
}

export function cerrarSesion() {
  try {
    for (const clave of [...CLAVES_TOKEN, ...CLAVES_USUARIO]) {
      window.sessionStorage?.removeItem(clave)
      window.localStorage?.removeItem(clave)
    }
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new CustomEvent('auth:logout'))
    }
  } catch {
    // Ignorar errores de almacenamiento restringido
  }
}

export function suscribirCambioSesion(callback) {
  if (typeof window === 'undefined' || typeof callback !== 'function') {
    return () => {}
  }

  const manejarStorage = (e) => {
    if (!e.key || CLAVES_TOKEN.includes(e.key) || CLAVES_USUARIO.includes(e.key)) {
      callback()
    }
  }

  const manejarEvento = () => callback()

  window.addEventListener('storage', manejarStorage)
  for (const nombreEvento of EVENTOS_SESION) {
    window.addEventListener(nombreEvento, manejarEvento)
  }

  return () => {
    window.removeEventListener('storage', manejarStorage)
    for (const nombreEvento of EVENTOS_SESION) {
      window.removeEventListener(nombreEvento, manejarEvento)
    }
  }
}
