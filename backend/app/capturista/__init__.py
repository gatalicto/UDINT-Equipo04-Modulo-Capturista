"""Módulo Capturista (Equipo 4): casos asignados y evidencia.

Se integra al backend común con ``app.include_router(capturista.router)``.
"""

from fastapi import APIRouter

from app.capturista.routers import (
    archivos,
    casos_asignados,
    evidencias,
    integracion,
    relaciones,
)

router = APIRouter()
for _r in (casos_asignados, evidencias, archivos, relaciones, integracion):
    router.include_router(_r.router)

__all__ = ["router"]
