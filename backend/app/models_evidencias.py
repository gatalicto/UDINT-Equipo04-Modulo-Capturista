from datetime import datetime, timezone
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Evidencia(Base):
    __tablename__ = "cap_evidencias"

    id = Column(Integer, primary_key=True, index=True)
    folio = Column(String(64), unique=True, nullable=False, index=True)
    expediente_id = Column(Integer, nullable=False, index=True)
    titulo = Column(String(255), nullable=False)
    descripcion = Column(Text, nullable=True)
    tipo_evidencia = Column(String(80), nullable=False, index=True)
    estado = Column(String(40), nullable=False, default="REGISTRADA", index=True)

    # Almacena campos dinámicos del formulario y la clave reservada "_plantilla"
    atributos = Column(JSONB, nullable=False, default=dict)

    version = Column(Integer, nullable=False, default=1)
    activo = Column(Boolean, nullable=False, default=True, index=True)
    creado_por = Column(Integer, nullable=False)
    actualizado_por = Column(Integer, nullable=True)
    creado_en = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    actualizado_en = Column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    eliminado_en = Column(DateTime(timezone=True), nullable=True)

    archivos = relationship(
        "ArchivoEvidencia",
        back_populates="evidencia",
        cascade="all, delete-orphan",
    )
    custodia = relationship(
        "CadenaCustodia",
        back_populates="evidencia",
        order_by="CadenaCustodia.id.asc()",
    )


class ArchivoEvidencia(Base):
    __tablename__ = "cap_archivos_evidencia"

    id = Column(Integer, primary_key=True, index=True)
    evidencia_id = Column(
        Integer, ForeignKey("cap_evidencias.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    nombre_original = Column(String(255), nullable=False)
    nombre_almacenado = Column(String(255), unique=True, nullable=False)
    ruta_relativa = Column(String(512), nullable=False)
    mime_type = Column(String(120), nullable=False)
    tamano_bytes = Column(BigInteger, nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)

    activo = Column(Boolean, nullable=False, default=True, index=True)
    subido_por = Column(Integer, nullable=False)
    creado_en = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    eliminado_en = Column(DateTime(timezone=True), nullable=True)

    evidencia = relationship("Evidencia", back_populates="archivos")


class CadenaCustodia(Base):
    __tablename__ = "cap_cadena_custodia"

    id = Column(Integer, primary_key=True, index=True)
    evidencia_id = Column(
        Integer, ForeignKey("cap_evidencias.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    archivo_id = Column(
        Integer, ForeignKey("cap_archivos_evidencia.id", ondelete="RESTRICT"), nullable=True
    )
    accion = Column(String(50), nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)
    motivo = Column(Text, nullable=False)
    datos_anteriores = Column(JSONB, nullable=True)
    datos_nuevos = Column(JSONB, nullable=True)
    usuario_id = Column(Integer, nullable=True)
    origen_servicio = Column(String(64), nullable=True)
    ip_origen = Column(String(64), nullable=True)
    creado_en = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    evidencia = relationship("Evidencia", back_populates="custodia")
