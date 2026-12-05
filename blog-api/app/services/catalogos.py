"""Capa de LÓGICA de los recursos simples (curso, aprendizaje, contacto) y de Hobby/Foto."""
from app.core.errors import Conflicto, NoEncontrado
from app.models import Foto
from app.repositories.base import RepositorioBase
from app.repositories.hobbies import FotoRepositorio, HobbyRepositorio


class CatalogoServicio:
    def __init__(self, repo: RepositorioBase, nombre: str):
        self.repo = repo
        self.nombre = nombre

    def listar(self, pagina: int, limite: int):
        return self.repo.listar(pagina, limite)

    def obtener(self, id: int):
        obj = self.repo.obtener(id)
        if obj is None:
            raise NoEncontrado(f"{self.nombre} no encontrado")
        return obj

    def crear(self, datos: dict):
        self._validar(datos, None)
        return self.repo.guardar(self.repo.modelo(**datos))

    def editar(self, id: int, datos: dict):
        obj = self.obtener(id)
        self._validar(datos, id)
        for campo, valor in datos.items():
            setattr(obj, campo, valor)
        return self.repo.guardar(obj)

    def eliminar(self, id: int) -> None:
        self.repo.eliminar(self.obtener(id))

    def _validar(self, datos: dict, id_actual) -> None:
        """Gancho para reglas propias de un recurso."""


class HobbyServicio(CatalogoServicio):
    def __init__(self, repo: HobbyRepositorio, repo_fotos: FotoRepositorio):
        super().__init__(repo, "Hobby")
        self.fotos = repo_fotos

    def _validar(self, datos: dict, id_actual) -> None:
        nombre = datos.get("nombre")
        if nombre is not None and self.repo.existe_nombre(nombre, id_actual):     # RN-09
            raise Conflicto("Ya existe un hobby con ese nombre")

    # RN-07 (cascada) la resuelve el modelo al eliminar el hobby
    def crear_foto(self, hobby_id: int, datos: dict):
        self.obtener(hobby_id)                       # 404 si el hobby no existe
        return self.fotos.guardar(Foto(hobby_id=hobby_id, **datos))

    def _foto(self, id: int):
        foto = self.fotos.obtener(id)
        if foto is None:
            raise NoEncontrado("Foto no encontrada")
        return foto

    def editar_foto(self, id: int, datos: dict):
        foto = self._foto(id)
        for campo, valor in datos.items():
            setattr(foto, campo, valor)
        return self.fotos.guardar(foto)

    def eliminar_foto(self, id: int) -> None:
        self.fotos.eliminar(self._foto(id))
