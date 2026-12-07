"""API que el Módulo Capturista PROVEE a otros equipos (sección 4).

* Eq. 3 (Administración de casos): resumen de evidencia por caso.
* Eq. 8 (Reportes): estadísticas de captura (mismo formato que su mock).
* Eq. 5, 9 y 10 leen la evidencia con el JWT del usuario (y, si son un
  servicio, su X-API-Key con alcance evidencias:leer); se aplican los
  permisos del usuario. El Eq. 7 y el Eq. 8 leen las tablas con SQL propio.
"""

from datetime import date, datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.capturista.database import get_db
from app.capturista.models import (
    ArchivoEvidencia,
    Evidencia,
    RelacionEvidencia,
    TipoEntidad,
)
from app.capturista.respuestas import RutaCapturista, ok
from app.capturista.seguridad import (
    ESTATUS_ESCRITURA,
    UsuarioActual,
    obtener_usuario_actual,
    requerir_roles,
    verificar_lectura,
)

router = APIRouter(
    prefix="/api/v1/capturista",
    tags=["Capturista: integración"],
    route_class=RutaCapturista,
)


@router.get("/casos/{id_caso}/resumen")
def resumen_evidencia_caso(
    id_caso: int,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(obtener_usuario_actual),
):
    """Resumen de evidencia por caso (Eq. 3 y Eq. 10), sin archivos ni atributos."""
    caso = verificar_lectura(db, usuario, id_caso)
    activas = (Evidencia.id_caso == id_caso, Evidencia.activo.is_(True))
    por_tipo = (
        db.query(
            TipoEntidad.clave, TipoEntidad.nombre, func.count(Evidencia.id_evidencia)
        )
        .join(Evidencia, Evidencia.id_tipo_entidad == TipoEntidad.id_tipo_entidad)
        .filter(*activas)
        .group_by(TipoEntidad.clave, TipoEntidad.nombre)
        .order_by(func.count(Evidencia.id_evidencia).desc())
        .all()
    )
    total, ultima = (
        db.query(func.count(Evidencia.id_evidencia), func.max(Evidencia.fecha_registro))
        .filter(*activas)
        .one()
    )
    archivos = (
        db.query(func.count(ArchivoEvidencia.id_archivo))
        .join(Evidencia)
        .filter(*activas, ArchivoEvidencia.activo.is_(True))
        .scalar()
    )
    relaciones = (
        db.query(func.count(RelacionEvidencia.id_relacion))
        .join(
            Evidencia, Evidencia.id_evidencia == RelacionEvidencia.id_evidencia_origen
        )
        .filter(*activas, RelacionEvidencia.activo.is_(True))
        .scalar()
    )
    capturistas = [
        fila[0]
        for fila in db.query(Evidencia.id_capturista).filter(*activas).distinct()
    ]
    return ok(
        {
            "id_caso": id_caso,
            "numero_caso": caso.numero_caso,
            "estatus": caso.estatus,
            "admite_captura": caso.estatus in ESTATUS_ESCRITURA,
            "total_evidencias": total,
            "total_archivos": archivos,
            "total_relaciones": relaciones,
            "ultima_captura": ultima,
            "capturistas": sorted(capturistas),
            "por_tipo_entidad": [
                {"clave": c, "tipo": n, "cantidad": k} for c, n, k in por_tipo
            ],
        }
    )


@router.get("/estadisticas")
def estadisticas_evidencia(
    id_caso: Optional[int] = None,
    desde: Optional[date] = None,
    hasta: Optional[date] = None,
    db: Session = Depends(get_db),
    _: UsuarioActual = Depends(requerir_roles("ADMINISTRADOR")),
):
    """Estadísticas para el Equipo 8 (formato de su /estadisticas/evidencias)."""
    filtros = [Evidencia.activo.is_(True)]
    if id_caso:
        filtros.append(Evidencia.id_caso == id_caso)
    if desde:
        filtros.append(
            Evidencia.fecha_registro >= datetime.combine(desde, datetime.min.time())
        )
    if hasta:
        filtros.append(
            Evidencia.fecha_registro
            < datetime.combine(hasta + timedelta(days=1), datetime.min.time())
        )

    total = db.query(func.count(Evidencia.id_evidencia)).filter(*filtros).scalar()
    por_tipo = (
        db.query(TipoEntidad.nombre, func.count(Evidencia.id_evidencia))
        .join(Evidencia, Evidencia.id_tipo_entidad == TipoEntidad.id_tipo_entidad)
        .filter(*filtros)
        .group_by(TipoEntidad.nombre)
        .order_by(func.count(Evidencia.id_evidencia).desc())
        .all()
    )
    capturas = dict(
        db.query(Evidencia.id_capturista, func.count(Evidencia.id_evidencia))
        .filter(*filtros)
        .group_by(Evidencia.id_capturista)
        .all()
    )
    con_archivo = dict(
        db.query(
            ArchivoEvidencia.id_usuario_carga, func.count(ArchivoEvidencia.id_archivo)
        )
        .join(Evidencia)
        .filter(*filtros, ArchivoEvidencia.activo.is_(True))
        .group_by(ArchivoEvidencia.id_usuario_carga)
        .all()
    )
    por_formato = (
        db.query(
            ArchivoEvidencia.tipo_mime,
            func.count(ArchivoEvidencia.id_archivo),
            func.sum(ArchivoEvidencia.tamano_bytes),
        )
        .join(Evidencia)
        .filter(*filtros, ArchivoEvidencia.activo.is_(True))
        .group_by(ArchivoEvidencia.tipo_mime)
        .order_by(func.count(ArchivoEvidencia.id_archivo).desc())
        .all()
    )
    return ok(
        {
            "total_evidencias": total,
            "por_tipo_entidad": [{"tipo": t, "cantidad": c} for t, c in por_tipo],
            "por_formato_archivo": [
                {"formato": f, "cantidad": c, "tamano_total_bytes": int(b or 0)}
                for f, c, b in por_formato
            ],
            "por_capturista": [
                {
                    "id_capturista": id_usuario,
                    "nombre": f"Capturista #{id_usuario}",
                    "capturas": cantidad,
                    "archivos_sha256": con_archivo.get(id_usuario, 0),
                }
                for id_usuario, cantidad in sorted(
                    capturas.items(), key=lambda par: par[1], reverse=True
                )
            ],
        },
        "Estadísticas de evidencias obtenidas correctamente",
    )
