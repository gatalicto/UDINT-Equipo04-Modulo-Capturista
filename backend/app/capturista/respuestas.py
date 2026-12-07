"""Formato estándar de respuesta de la plataforma UDINT (GUIA_DE_ESTILOS §3)."""

from typing import Any

from fastapi import HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute


def ok(data: Any = None, mensaje: str = "Operación realizada correctamente") -> dict:
    return {"ok": True, "data": jsonable_encoder(data), "mensaje": mensaje}


def _error(status: int, mensaje: str, data: Any = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"ok": False, "data": jsonable_encoder(data), "mensaje": mensaje},
    )


class RutaCapturista(APIRoute):
    """Aplica el formato {ok, data, mensaje} solo a los errores de este módulo.

    No se registran manejadores globales para no cambiar las respuestas de
    los demás equipos en el backend común.
    """

    def get_route_handler(self):
        original = super().get_route_handler()

        async def manejador(request: Request):
            try:
                return await original(request)
            except HTTPException as exc:
                respuesta = _error(exc.status_code, str(exc.detail))
                if exc.headers:
                    respuesta.headers.update(exc.headers)
                return respuesta
            except RequestValidationError as exc:
                errores = [
                    {
                        "campo": ".".join(str(p) for p in e.get("loc", [])[1:]),
                        "mensaje": e.get("msg", ""),
                    }
                    for e in exc.errors()
                ]
                return _error(422, "Los datos enviados no son válidos", errores)

        return manejador
