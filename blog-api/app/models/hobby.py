from typing import Optional

from sqlalchemy import ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Hobby(Base):
    __tablename__ = "hobbies"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    descripcion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # RN-07: al borrar el hobby se borran sus fotos
    fotos: Mapped[list["Foto"]] = relationship(
        back_populates="hobby", cascade="all, delete-orphan", order_by="Foto.id", lazy="selectin")


# RN-09: nombre único SIN distinguir mayúsculas, también a nivel de base de datos
Index("ux_hobby_nombre_unicode", func.unicode_casefold(Hobby.nombre), unique=True)


class Foto(Base):
    __tablename__ = "fotos"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    hobby_id: Mapped[int] = mapped_column(ForeignKey("hobbies.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(String(255))
    alt: Mapped[str] = mapped_column(String(120))
    hobby: Mapped[Hobby] = relationship(back_populates="fotos")
