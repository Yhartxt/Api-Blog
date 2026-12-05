from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.core.errors import Conflicto
from app.core.database import normalizar_nombre
from app.models import Foto, Hobby
from app.repositories.base import RepositorioBase


class HobbyRepositorio(RepositorioBase[Hobby]):
    modelo = Hobby

    def existe_nombre(self, nombre: str, excluir_id: Optional[int] = None) -> bool:
        consulta = select(Hobby.id).where(func.unicode_casefold(Hobby.nombre) == normalizar_nombre(nombre))
        if excluir_id is not None:
            consulta = consulta.where(Hobby.id != excluir_id)
        return self.db.scalars(consulta).first() is not None

    def guardar(self, obj):
        try:
            return super().guardar(obj)
        except IntegrityError:          # dos peticiones simultáneas con el mismo nombre
            self.db.rollback()
            raise Conflicto("Ya existe un hobby con ese nombre")


class FotoRepositorio(RepositorioBase[Foto]):
    modelo = Foto
