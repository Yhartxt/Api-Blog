from datetime import datetime
from sqlalchemy import JSON, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Sesion(Base):
    __tablename__ = "sesiones_admin"
    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    vence: Mapped[datetime] = mapped_column(DateTime)
    clave_version: Mapped[str] = mapped_column(String(64))


class ConfiguracionSitio(Base):
    __tablename__ = "configuracion_sitio"
    id: Mapped[int] = mapped_column(primary_key=True)
    datos: Mapped[dict] = mapped_column(JSON)
