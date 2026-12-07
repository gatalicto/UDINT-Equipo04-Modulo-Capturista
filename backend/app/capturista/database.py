"""Conexión del Módulo Capturista: usa el motor y la sesión comunes del backend.

El módulo tiene su propio ``Base`` porque mapea solo las columnas de las tablas
comunes que lee (casos, asignaciones_caso, usuarios) y la bitácora con las
columnas de la migración oficial del Equipo 1.
"""

from sqlalchemy.orm import declarative_base

from app.database import SessionLocal, engine, get_db

Base = declarative_base()

__all__ = ["Base", "SessionLocal", "engine", "get_db"]
