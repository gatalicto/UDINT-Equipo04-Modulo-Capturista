"""Modelos del Equipo 4 (V202611250401__eq04_capturista_evidencias.sql)."""

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import INET, JSONB
from sqlalchemy.orm import relationship

from app.database import Base

# Variantes para que las pruebas de otros módulos (SQLite) sigan funcionando.
Json = JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql")
Inet = String(45).with_variant(INET(), "postgresql")
BigId = BigInteger().with_variant(Integer(), "sqlite")


def _ahora():
    return Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class TipoEntidad(Base):
    __tablename__ = "cap_tipos_entidad"

    id_tipo_entidad = Column(Integer, primary_key=True)
    clave = Column(String(30), unique=True, nullable=False)
    nombre = Column(String(60), nullable=False)
    descripcion = Column(Text)
    atributos = Column(Json, nullable=False, default=list)
    requiere_archivo = Column(Boolean, nullable=False, default=False)
    activo = Column(Boolean, nullable=False, default=True)


class Evidencia(Base):
    __tablename__ = "evidencias"

    id_evidencia = Column(Integer, primary_key=True)
    id_caso = Column(Integer, ForeignKey("casos.id_caso"), nullable=False)
    id_tipo_entidad = Column(
        Integer, ForeignKey("cap_tipos_entidad.id_tipo_entidad"), nullable=False
    )
    valor_principal = Column(String(500), nullable=False)
    atributos = Column(Json, nullable=False, default=dict)
    fuente = Column(String(300), nullable=False)
    herramienta = Column(String(150), nullable=False)
    fecha_obtencion = Column(DateTime(timezone=True), nullable=False)
    id_capturista = Column(Integer, nullable=False)
    notas = Column(Text)
    version = Column(Integer, nullable=False, default=1)
    activo = Column(Boolean, nullable=False, default=True)
    fecha_registro = _ahora()
    fecha_ultima_modificacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    tipo = relationship("TipoEntidad", lazy="joined")
    archivos = relationship(
        "ArchivoEvidencia",
        primaryjoin="and_(Evidencia.id_evidencia==ArchivoEvidencia.id_evidencia,"
        " ArchivoEvidencia.activo.is_(True))",
        order_by="ArchivoEvidencia.id_archivo",
        viewonly=True,
        lazy="select",
    )
    etiquetas = relationship(
        "Etiqueta",
        secondary="cap_evidencias_etiquetas",
        order_by="Etiqueta.nombre",
        viewonly=True,
        lazy="select",
    )


class ArchivoEvidencia(Base):
    __tablename__ = "cap_archivos_evidencia"

    id_archivo = Column(Integer, primary_key=True)
    id_evidencia = Column(
        Integer, ForeignKey("evidencias.id_evidencia"), nullable=False
    )
    nombre_original = Column(String(255), nullable=False)
    clave_almacenamiento = Column(String(300), unique=True, nullable=False)
    tipo_mime = Column(String(100), nullable=False)
    tamano_bytes = Column(BigInteger, nullable=False)
    hash_sha256 = Column(String(64), nullable=False)
    id_usuario_carga = Column(Integer, nullable=False)
    fecha_carga = _ahora()
    activo = Column(Boolean, nullable=False, default=True)


class MovimientoCustodia(Base):
    __tablename__ = "cap_cadena_custodia"

    id_movimiento = Column(BigId, primary_key=True)
    id_evidencia = Column(
        Integer, ForeignKey("evidencias.id_evidencia"), nullable=False
    )
    accion = Column(String(30), nullable=False)
    version = Column(Integer, nullable=False)
    datos_anteriores = Column(Json)
    datos_nuevos = Column(Json)
    motivo = Column(Text)
    id_usuario = Column(Integer, nullable=False)
    ip_origen = Column(Inet)
    fecha_movimiento = _ahora()


class RelacionEvidencia(Base):
    __tablename__ = "cap_relaciones_evidencia"

    id_relacion = Column(Integer, primary_key=True)
    id_evidencia_origen = Column(
        Integer, ForeignKey("evidencias.id_evidencia"), nullable=False
    )
    id_evidencia_destino = Column(
        Integer, ForeignKey("evidencias.id_evidencia"), nullable=False
    )
    tipo_relacion = Column(String(50), nullable=False)
    descripcion = Column(Text)
    id_usuario = Column(Integer, nullable=False)
    fecha_registro = _ahora()
    activo = Column(Boolean, nullable=False, default=True)

    origen = relationship("Evidencia", foreign_keys=[id_evidencia_origen])
    destino = relationship("Evidencia", foreign_keys=[id_evidencia_destino])


class Etiqueta(Base):
    __tablename__ = "cap_etiquetas"

    id_etiqueta = Column(Integer, primary_key=True)
    nombre = Column(String(40), unique=True, nullable=False)
    color = Column(String(20), nullable=False, default="cyan")


class EvidenciaEtiqueta(Base):
    __tablename__ = "cap_evidencias_etiquetas"

    id_evidencia = Column(
        Integer, ForeignKey("evidencias.id_evidencia"), primary_key=True
    )
    id_etiqueta = Column(
        Integer, ForeignKey("cap_etiquetas.id_etiqueta"), primary_key=True
    )
    id_usuario = Column(Integer, nullable=False)
    fecha_registro = _ahora()


# Nombre usado antes de integrar con el router de relaciones
CadenaCustodia = MovimientoCustodia
