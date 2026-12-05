from typing import Optional

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Contacto(Base):
    __tablename__ = "contactos"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(30))
    detalle: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    url: Mapped[str] = mapped_column(String(255))
