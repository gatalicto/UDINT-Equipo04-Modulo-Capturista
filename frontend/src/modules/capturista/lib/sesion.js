// Sesión del usuario.
// En la plataforma integrada el cascarón (Equipo 2) guarda el JWT en
// localStorage con la clave "udint_token". Mientras tanto, en desarrollo se
// usa un usuario de prueba que viaja en los encabezados X-Dev-User-Id y X-Dev-Rol (app/auth_jwt.py).
const CLAVE_TOKEN = 'udint_token'
const CLAVE_DEV = 'udint_sesion_dev'
const DEV_POR_OMISION = { idUsuario: '2', rol: 'CAPTURISTA' }

function leer(clave) {
  try {
    return window.localStorage.getItem(clave)
  } catch {
    return null
  }
}

function escribir(clave, valor) {
  try {
    window.localStorage.setItem(clave, valor)
  } catch {
    // Sin almacenamiento disponible: la sesión vive solo en memoria
  }
}

let sesionDevEnMemoria = null

export function tokenSesion() {
  return leer(CLAVE_TOKEN)
}

export function sesionDev() {
  if (sesionDevEnMemoria) return sesionDevEnMemoria
  try {
    return JSON.parse(leer(CLAVE_DEV)) ?? DEV_POR_OMISION
  } catch {
    return DEV_POR_OMISION
  }
}

export function guardarSesionDev(sesion) {
  sesionDevEnMemoria = sesion
  escribir(CLAVE_DEV, JSON.stringify(sesion))
}

export function encabezadosSesion() {
  const token = tokenSesion()
  if (token) return { Authorization: `Bearer ${token}` }
  const { idUsuario, rol } = sesionDev()
  return { 'X-Dev-User-Id': String(idUsuario), 'X-Dev-Rol': rol }
}

export function rolActual() {
  const token = tokenSesion()
  if (token) {
    try {
      const cuerpo = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
      return String(cuerpo.rol ?? '').toUpperCase()
    } catch {
      return ''
    }
  }
  return sesionDev().rol
}
