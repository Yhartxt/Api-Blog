from datetime import date
from typing import Optional

from sqlalchemy import CheckConstraint, Date, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Entrada(Base):
    __tablename__ = "entradas"
    __table_args__ = (
        CheckConstraint("estado IN ('borrador','publicada','archivada')", name="ck_entrada_estado"),
        {"sqlite_autoincrement": True},      # los id no se reutilizan
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(80))
    categoria: Mapped[str] = mapped_column(String(20), default="General")
    contenido: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fecha: Mapped[date] = mapped_column(Date)
    estado: Mapped[str] = mapped_column(String(10), default="borrador")
