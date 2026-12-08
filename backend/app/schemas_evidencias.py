from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class MetadatosPlantilla(BaseModel):
    plantilla_id: Optional[str] = None
    codigo: Optional[str] = None
    version: Optional[str] = None
    hash_definicion: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class EvidenciaCreate(BaseModel):
    folio: str = Field(..., min_length=3, max_length=64)
    expediente_id: int = Field(..., gt=0)
    titulo: str = Field(..., min_length=3, max_length=255)
    descripcion: Optional[str] = None
    tipo_evidencia: str = Field(..., min_length=2, max_length=80)
    estado: str = Field(default="REGISTRADA", max_length=40)
    atributos: Dict[str, Any] = Field(default_factory=dict)
    motivo_custodia: str = Field(
        default="Registro inicial de evidencia", min_length=3, max_length=500
    )

    @field_validator("atributos")
    @classmethod
    def validar_estructura_atributos(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        if "_plantilla" in v and v["_plantilla"] is not None:
            if not isinstance(v["_plantilla"], dict):
                raise ValueError("El metadato reservado '_plantilla' debe ser un objeto JSON.")
        return v


class EvidenciaUpdate(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=3, max_length=255)
    descripcion: Optional[str] = None
    tipo_evidencia: Optional[str] = Field(default=None, min_length=2, max_length=80)
    estado: Optional[str] = Field(default=None, max_length=40)
    atributos: Optional[Dict[str, Any]] = None
    motivo_custodia: str = Field(..., min_length=3, max_length=500)

    @field_validator("atributos")
    @classmethod
    def validar_estructura_atributos(cls, v: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if v is not None and "_plantilla" in v and v["_plantilla"] is not None:
            if not isinstance(v["_plantilla"], dict):
                raise ValueError("El metadato reservado '_plantilla' debe ser un objeto JSON.")
        return v


class EvidenciaBajaLogica(BaseModel):
    motivo: str = Field(..., min_length=5, max_length=500)


class ArchivoEvidenciaOut(BaseModel):
    id: int
    evidencia_id: int
    nombre_original: str
    mime_type: str
    tamano_bytes: int
    sha256: str
    activo: bool
    subido_por: int
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)


class VerificacionIntegridadOut(BaseModel):
    archivo_id: int
    evidencia_id: int
    sha256_registrado: str
    sha256_actual: str
    integro: bool
    verificado_en: datetime


class CadenaCustodiaOut(BaseModel):
    id: int
    evidencia_id: int
    archivo_id: Optional[int] = None
    accion: str
    version: int
    motivo: str
    datos_anteriores: Optional[Dict[str, Any]] = None
    datos_nuevos: Optional[Dict[str, Any]] = None
    usuario_id: Optional[int] = None
    origen_servicio: Optional[str] = None
    ip_origen: Optional[str] = None
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)


class EvidenciaOut(BaseModel):
    id: int
    folio: str
    expediente_id: int
    titulo: str
    descripcion: Optional[str] = None
    tipo_evidencia: str
    estado: str
    atributos: Dict[str, Any]
    version: int
    activo: bool
    creado_por: int
    actualizado_por: Optional[int] = None
    creado_en: datetime
    actualizado_en: datetime
    archivos: List[ArchivoEvidenciaOut] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
