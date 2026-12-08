"""Esquemas de entrada de la API de evidencia (contrato OpenAPI Eq 4 v1.1.0)."""

from datetime import datetime, timedelta, timezone
from typing import Any, Literal, Optional

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

CLAVES_TIPO = Literal[
    "PERSONA", "ALIAS", "CORREO", "TELEFONO", "DOMINIO", "IP",
    "PERFIL_RED_SOCIAL", "UBICACION", "ORGANIZACION", "VEHICULO",
    "IMAGEN", "DOCUMENTO",
]  # fmt: skip
COLORES = Literal["cyan", "emerald", "amber", "rose", "violet", "sky", "slate"]


def _no_futura(valor: Optional[datetime]) -> Optional[datetime]:
    if valor and valor > datetime.now(timezone.utc) + timedelta(minutes=5):
        raise ValueError("La fecha de obtención no puede estar en el futuro")
    return valor


class _Entrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ReferenciaPlantilla(_Entrada):
    origen: Literal["EQUIPO_5", "CATALOGO_LOCAL"]
    id: Optional[str] = Field(None, min_length=1, max_length=100)
    version: Optional[int] = Field(None, ge=1)

    @model_validator(mode="after")
    def _completa(self):
        if self.origen == "EQUIPO_5" and (not self.id or self.version is None):
            raise ValueError("EQUIPO_5 requiere id y version")
        if self.origen == "CATALOGO_LOCAL" and (self.id is not None or self.version is not None):
            raise ValueError("CATALOGO_LOCAL no admite id ni version")
        return self


class EvidenciaCrear(_Entrada):
    id_tipo_entidad: Optional[int] = Field(None, gt=0)
    clave_tipo: Optional[CLAVES_TIPO] = None
    plantilla_id: Optional[str] = Field(None, min_length=1, max_length=100)
    referencia_plantilla: Optional[ReferenciaPlantilla] = None
    atributos: dict[str, Any]
    fuente: str = Field(..., min_length=3, max_length=300)
    herramienta: str = Field(..., min_length=2, max_length=150)
    fecha_obtencion: AwareDatetime
    notas: Optional[str] = Field(None, max_length=5000)

    _fecha = field_validator("fecha_obtencion")(_no_futura)

    @model_validator(mode="after")
    def _tipo(self):
        if self.id_tipo_entidad is None and self.clave_tipo is None:
            raise ValueError("Indique id_tipo_entidad o clave_tipo")
        return self


class EvidenciaActualizar(_Entrada):
    motivo: str = Field(..., min_length=5, max_length=500)
    atributos: Optional[dict[str, Any]] = None
    fuente: Optional[str] = Field(None, min_length=3, max_length=300)
    herramienta: Optional[str] = Field(None, min_length=2, max_length=150)
    fecha_obtencion: Optional[AwareDatetime] = None
    notas: Optional[str] = Field(None, max_length=5000)

    _fecha = field_validator("fecha_obtencion")(_no_futura)


class Motivo(_Entrada):
    motivo: str = Field(..., min_length=5, max_length=500)


class RelacionCrear(_Entrada):
    id_evidencia_destino: int = Field(..., gt=0)
    tipo_relacion: str = Field(..., min_length=3, max_length=50)
    descripcion: Optional[str] = Field(None, max_length=1000)


class EtiquetaAsignar(_Entrada):
    nombre: str = Field(..., min_length=2, max_length=40)
    color: COLORES = "cyan"
