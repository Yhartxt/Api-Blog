from app.models import Aprendizaje, Contacto, Curso
from app.repositories.base import RepositorioBase


class CursoRepositorio(RepositorioBase[Curso]):
    modelo = Curso


class AprendizajeRepositorio(RepositorioBase[Aprendizaje]):
    modelo = Aprendizaje


class ContactoRepositorio(RepositorioBase[Contacto]):
    modelo = Contacto
