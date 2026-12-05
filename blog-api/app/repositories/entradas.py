from typing import Optional

from sqlalchemy import func, or_, select

from app.models import Entrada
from app.repositories.base import RepositorioBase


def _escapar(texto: str) -> str:
    """Para que % y _ escritos por el usuario no actúen como comodines."""
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class EntradaRepositorio(RepositorioBase[Entrada]):
    modelo = Entrada

    def listar_filtrado(self, pagina: int, limite: int, busqueda: Optional[str],
                        categoria: Optional[str], estado: Optional[str]):
        condiciones = []
        if estado:
            condiciones.append(Entrada.estado == estado)
        if categoria:
            condiciones.append(Entrada.categoria == categoria)
        if busqueda:
            patron = f"%{_escapar(busqueda)}%"
            condiciones.append(or_(Entrada.titulo.ilike(patron, escape="\\"),
                                   Entrada.categoria.ilike(patron, escape="\\"),
                                   Entrada.contenido.ilike(patron, escape="\\")))
        total = self.db.scalar(select(func.count()).select_from(Entrada).where(*condiciones))
        consulta = (select(Entrada).where(*condiciones)
                    .order_by(Entrada.fecha.desc(), Entrada.id.desc())     # orden fijo
                    .offset((pagina - 1) * limite).limit(limite))
        return list(self.db.scalars(consulta).all()), total
