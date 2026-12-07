"""
Esquemas Pydantic para Evidencias y Adaptador de Plantillas (Equipo 5)
Módulo Capturista - UDINT Equipo 04
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CampoPlantillaV03(BaseModel):
    nombre: str
    etiqueta: Optional[str] = None
    tipo: str = "string"
    requerido: bool = False
    opciones: Optional[List[Any]] = None
    valor_defecto: Optional[Any] = None


class PlantillaCatalogoItem(BaseModel):
    catalogo_version: str = "0.3"
    origen: str = "equipo5"
    plantilla_id: str
    version: str
    nombre: str
    descripcion: Optional[str] = ""
    tipo_entidad_clave: Optional[str] = None
    activa: bool = True
    campos: List[CampoPlantillaV03] = Field(default_factory=list)


class PlantillaMetadata(BaseModel):
    plantilla_id: str
    version: str
    nombre: str
    origen: str = "equipo5"
    catalogo_version: str = "0.3"
    validado_en: Optional[str] = None
    ultima_validacion_historica: Optional[str] = None
    snapshot_campos: List[Dict[str, Any]] = Field(default_factory=list)


class EvidenciaCrear(BaseModel):
    id_caso: int = Field(..., gt=0, description="Identificador del caso al que pertenece la evidencia")
    tipo_entidad_id: int = Field(..., gt=0, description="ID del TipoEntidad en catálogo local")
    titulo: Optional[str] = Field(None, max_length=255)
    descripcion: Optional[str] = None
    ubicacion_hallazgo: Optional[str] = Field(None, max_length=255)
    plantilla_id: Optional[str] = Field(
        None,
        description="ID opcional de plantilla externa (Equipo 5) para validar y estructurar atributos",
    )
    atributos: Dict[str, Any] = Field(
        default_factory=dict,
        description="Atributos dinámicos en JSONB; el adaptador agrega `_plantilla` si aplica",
    )


class EvidenciaActualizar(BaseModel):
    titulo: Optional[str] = Field(None, max_length=255)
    descripcion: Optional[str] = None
    ubicacion_hallazgo: Optional[str] = Field(None, max_length=255)
    plantilla_id: Optional[str] = Field(
        None,
        description="Debe coincidir con la plantilla histórica si la evidencia ya posee `_plantilla`",
    )
    atributos: Optional[Dict[str, Any]] = Field(
        None,
        description="Atributos JSONB a actualizar bajo validación histórica no destructiva",
    )
    motivo_modificacion: Optional[str] = Field(
        None,
        max_length=500,
        description="Justificación operativa para el registro en cadena de custodia",
    )


class EvidenciaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_caso: int
    tipo_entidad_id: Optional[int] = None
    titulo: Optional[str] = None
    descripcion: Optional[str] = None
    ubicacion_hallazgo: Optional[str] = None
    atributos: Dict[str, Any] = Field(default_factory=dict)
    fecha_registro: Optional[datetime] = None


class MovimientoCustodiaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evidencia_id: Optional[int] = None
    tipo_movimiento: Optional[str] = None
    observaciones: Optional[str] = None
    usuario_id: Optional[Any] = None
    fecha_movimiento: Optional[datetime] = None
