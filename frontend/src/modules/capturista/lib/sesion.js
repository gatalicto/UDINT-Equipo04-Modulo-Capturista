// Sesión del usuario.
// Equipo 2 almacena el JWT en localStorage y sessionStorage con la clave "token",
// y los datos del usuario en localStorage con la clave "usuario_actual".
// Los encabezados provisionales X-Dev-* SOLO se envían si VITE_DEV_AUTH_ENABLED=true
// y no existe un JWT institucional.
const CLAVE_TOKEN = 'token'
const CLAVE_USUARIO = 'usuario_actual'
const CLAVE_DEV = 'udint_sesion_dev'
const DEV_POR_OMISION = { idUsuario: '2', rol: 'CAPTURISTA' }
const ROLES_GENERALES = new Set(['ADMINISTRADOR', 'CAPTURISTA', 'CONSULTOR'])

let sesionDevEnMemoria = null
let perfilEnMemoria = null

export function modoDesarrolloHabilitado() {
  return String(import.meta.env?.VITE_DEV_AUTH_ENABLED || '').toLowerCase() === 'true'
}

function leerStorage(storage, clave) {
  try {
    return storage.getItem(clave)
  } catch {
    return null
  }
}

function escribirLocal(clave, valor) {
  try {
    window.localStorage.setItem(clave, valor)
  } catch {
    // Sin almacenamiento disponible
  }
}

function eliminarDeStorages(clave) {
  try {
    window.localStorage.removeItem(clave)
  } catch {
    // Ignorar
  }
  try {
    window.sessionStorage.removeItem(clave)
  } catch {
    // Ignorar
  }
}

function emitirCambioSesion(clave = '') {
  try {
    window.dispatchEvent(
      new CustomEvent('udint:sesion-cambiada', { detail: { key: clave } }),
    )
  } catch {
    // Ignorar fuera de navegador
  }
}

// Observa cambios a "token" o "usuario_actual" realizados en la misma pestaña por E2
function instalarObservadorStorageMismaPestana() {
  if (typeof window === 'undefined' || window.__udintStorageObservado) return
  window.__udintStorageObservado = true

  const origSetItem = Storage.prototype.setItem
  const origRemoveItem = Storage.prototype.removeItem
  const origClear = Storage.prototype.clear

  Storage.prototype.setItem = function (clave, valor) {
    origSetItem.apply(this, arguments)
    if (clave === CLAVE_TOKEN || clave === CLAVE_USUARIO) {
      if (clave === CLAVE_USUARIO) perfilEnMemoria = null
      queueMicrotask(() => emitirCambioSesion(clave))
    }
  }

  Storage.prototype.removeItem = function (clave) {
    origRemoveItem.apply(this, arguments)
    if (clave === CLAVE_TOKEN || clave === CLAVE_USUARIO) {
      if (clave === CLAVE_USUARIO) perfilEnMemoria = null
      queueMicrotask(() => emitirCambioSesion(clave))
    }
  }

  Storage.prototype.clear = function () {
    origClear.apply(this, arguments)
    perfilEnMemoria = null
    queueMicrotask(() => emitirCambioSesion(''))
  }
}

instalarObservadorStorageMismaPestana()

export function tokenSesion() {
  return (
    leerStorage(window.localStorage, CLAVE_TOKEN) ||
    leerStorage(window.sessionStorage, CLAVE_TOKEN) ||
    ''
  )
}

export function usuarioActual() {
  if (perfilEnMemoria) return perfilEnMemoria
  const raw =
    leerStorage(window.localStorage, CLAVE_USUARIO) ||
    leerStorage(window.sessionStorage, CLAVE_USUARIO)
  if (!raw) return null
  try {
    const parsed = JSON.parse(raw)
    return parsed && typeof parsed === 'object' ? parsed : null
  } catch {
    return null
  }
}

export function guardarUsuarioActual(perfil) {
  if (!perfil || typeof perfil !== 'object') return
  perfilEnMemoria = perfil
  escribirLocal(CLAVE_USUARIO, JSON.stringify(perfil))
}

export function limpiarCacheSesion() {
  sesionDevEnMemoria = null
  perfilEnMemoria = null
}

// Invalida credenciales locales rechazadas (HTTP 401) conforme a E2
export function invalidarSesionLocal() {
  limpiarCacheSesion()
  eliminarDeStorages(CLAVE_TOKEN)
  eliminarDeStorages(CLAVE_USUARIO)
  emitirCambioSesion(CLAVE_TOKEN)
}

export function sesionDev() {
  const normalizar = (s) => {
    const rol = String(s?.rol || '').toUpperCase()
    if (!s || !ROLES_GENERALES.has(rol)) {
      return { idUsuario: String(s?.idUsuario || '2'), rol: 'CAPTURISTA' }
    }
    return { idUsuario: String(s.idUsuario || '2'), rol }
  }

  if (sesionDevEnMemoria) return normalizar(sesionDevEnMemoria)
  try {
    const raw = leerStorage(window.localStorage, CLAVE_DEV)
    return normalizar(raw ? JSON.parse(raw) : DEV_POR_OMISION)
  } catch {
    return DEV_POR_OMISION
  }
}

export function guardarSesionDev(sesion) {
  const rol = String(sesion?.rol || '').toUpperCase()
  const limpia = {
    idUsuario: String(sesion?.idUsuario || '2'),
    rol: ROLES_GENERALES.has(rol) ? rol : 'CAPTURISTA',
  }
  sesionDevEnMemoria = limpia
  escribirLocal(CLAVE_DEV, JSON.stringify(limpia))
  emitirCambioSesion(CLAVE_DEV)
}

export function encabezadosSesion() {
  const token = tokenSesion()
  if (token) {
    return { Authorization: `Bearer ${token}` }
  }
  if (modoDesarrolloHabilitado()) {
    const { idUsuario, rol } = sesionDev()
    return { 'X-Dev-User-Id': String(idUsuario), 'X-Dev-Rol': rol }
  }
  return {}
}

export function rolActual(perfilExplicito = null) {
  const token = tokenSesion()
  if (token) {
    const perfil = perfilExplicito || usuarioActual()
    const rolPerfil = String(perfil?.rol || perfil?.rol_general || '').toUpperCase()
    if (rolPerfil) return rolPerfil

    try {
      const cuerpo = JSON.parse(
        atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')),
      )
      return String(cuerpo.rol ?? '').toUpperCase()
    } catch {
      return ''
    }
  }
  if (modoDesarrolloHabilitado()) {
    return sesionDev().rol
  }
  return ''
}

export function suscribirCambiosSesion(callback) {
  const alStorage = (e) => {
    if (!e.key || e.key === CLAVE_TOKEN || e.key === CLAVE_USUARIO) {
      if (e.key === CLAVE_USUARIO) perfilEnMemoria = null
      callback(e.key || '')
    }
  }
  const alCambioInterno = (e) => {
    callback(e.detail?.key || '')
  }

  window.addEventListener('storage', alStorage)
  window.addEventListener('udint:sesion-cambiada', alCambioInterno)
  return () => {
    window.removeEventListener('storage', alStorage)
    window.removeEventListener('udint:sesion-cambiada', alCambioInterno)
  }
}
