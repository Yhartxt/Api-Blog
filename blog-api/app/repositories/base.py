"""Capa de DATOS: los repositorios son lo único que habla con la base.
No contienen reglas de negocio, solo consultas y guardado."""
from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

T = TypeVar("T")


class RepositorioBase(Generic[T]):
    modelo: type

    def __init__(self, db: Session):
        self.db = db

    def obtener(self, id: int):
        return self.db.get(self.modelo, id)

    def listar(self, pagina: int, limite: int):
        """Orden fijo por id (cursos, aprendizajes, hobbies, contactos)."""
        total = self.db.scalar(select(func.count()).select_from(self.modelo))
        consulta = select(self.modelo).order_by(self.modelo.id).offset((pagina - 1) * limite).limit(limite)
        return list(self.db.scalars(consulta).all()), total

    def guardar(self, obj):
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def eliminar(self, obj) -> None:
        self.db.delete(obj)
        self.db.commit()
