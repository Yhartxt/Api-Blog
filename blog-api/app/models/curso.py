from typing import Optional

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Curso(Base):
    __tablename__ = "cursos"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(100))
    emisor: Mapped[str] = mapped_column(String(60))
    fecha: Mapped[str] = mapped_column(String(7))            # AAAA-MM
    imagen_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    descripcion: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
