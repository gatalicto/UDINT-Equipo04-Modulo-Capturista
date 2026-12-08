from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, model_validator

ColorEtiqueta = Literal["cyan", "emerald", "amber", "rose", "violet", "sky", "slate"]


class EvidenciaCrear(BaseModel):
    """RF-04.02 y RF-04.03: dato por tipo de entidad con su procedencia."""

    id_tipo_entidad: Optional[int] = Field(None, gt=0)
    clave_tipo: Optional[str] = Field(None, max_length=30)
    atributos: dict[str, Any]
    fuente: str = Field(..., min_length=3, max_length=300)
    herramienta: str = Field(..., min_length=2, max_length=150)
    fecha_obtencion: datetime
    notas: Optional[str] = Field(None, max_length=5000)

    @model_validator(mode="after")
    def _tipo_requerido(self):
        if self.id_tipo_entidad is None and not self.clave_tipo:
            raise ValueError("Indique id_tipo_entidad o clave_tipo")
        return self


class EvidenciaActualizar(BaseModel):
    atributos: Optional[dict[str, Any]] = None
    fuente: Optional[str] = Field(None, min_length=3, max_length=300)
    herramienta: Optional[str] = Field(None, min_length=2, max_length=150)
    fecha_obtencion: Optional[datetime] = None
    notas: Optional[str] = Field(None, max_length=5000)
    motivo: str = Field(..., min_length=5, max_length=500)


class Motivo(BaseModel):
    motivo: str = Field(..., min_length=5, max_length=500)


class RelacionCrear(BaseModel):
    id_evidencia_destino: int = Field(..., gt=0)
    tipo_relacion: str = Field(..., min_length=3, max_length=50)
    descripcion: Optional[str] = Field(None, max_length=1000)


class EtiquetaAsignar(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=40)
    color: ColorEtiqueta = "cyan"
