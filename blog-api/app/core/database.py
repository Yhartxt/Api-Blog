"""Conexión y sesión. Es la base de la capa de datos."""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings
import unicodedata


def normalizar_nombre(value):
    return unicodedata.normalize("NFC", value).casefold() if value is not None else None


class Base(DeclarativeBase):
    pass


def activar_fk(engine):
    """SQLite ignora las llaves foráneas salvo que se activen (necesario para la cascada RN-07)."""
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _pragma(conexion, _):
            conexion.create_function("unicode_casefold", 1, normalizar_nombre, deterministic=True)
            cursor = conexion.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()


_url = settings.database_url
engine = create_engine(_url, connect_args={"check_same_thread": False} if _url.startswith("sqlite") else {})
activar_fk(engine)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
