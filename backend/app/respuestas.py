def ok(data, mensaje: str = "Operación realizada correctamente") -> dict:
    """Envoltorio estándar de la guía de estilos."""
    return {"ok": True, "data": data, "mensaje": mensaje}
