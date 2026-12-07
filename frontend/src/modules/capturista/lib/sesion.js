// Sesión del usuario.
// Equipo 2 almacena el JWT en localStorage y sessionStorage con la clave "token",
// y los datos del usuario en localStorage con la clave "usuario_actual".
// En desarrollo sin JWT se envían X-Dev-User-Id y X-Dev-Rol.
const CLAVE_TOKEN = 'token'
const CLAVE_USUARIO = 'usuario_actual'
const CLAVE_DEV = 'udint_sesion_dev'
const DEV_POR_OMISION = { idUsuario: '2', rol: 'CAPTURISTA' }
const ROLES_GENERALES = new Set(['ADMINISTRADOR', 'CAPTURISTA', 'CONSULTOR'])

let sesionDevEnMemoria = null
let perfilEnMemoria = null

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
}

export function encabezadosSesion() {
  const token = tokenSesion()
  if (token) {
    return { Authorization: `Bearer ${token}` }
  }
  const { idUsuario, rol } = sesionDev()
  return { 'X-Dev-User-Id': String(idUsuario), 'X-Dev-Rol': rol }
}

export function rolActual() {
  const token = tokenSesion()
  if (token) {
    const perfil = usuarioActual()
    const rolPerfil = String(perfil?.rol || perfil?.rol_general || '').toUpperCase()
    if (rolPerfil) return rolPerfil

    try {
      const cuerpo = JSON.parse(
        atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))
      )
      return String(cuerpo.rol ?? '').toUpperCase()
    } catch {
      return ''
    }
  }
  return sesionDev().rol
}
