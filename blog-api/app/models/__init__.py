"""Capa de DATOS: tablas. Importarlas aquí registra todas en Base.metadata."""
from app.models.aprendizaje import Aprendizaje
from app.models.contacto import Contacto
from app.models.curso import Curso
from app.models.entrada import Entrada
from app.models.hobby import Foto, Hobby
from app.models.panel import Sesion, ConfiguracionSitio

__all__ = ["Aprendizaje", "Contacto", "Curso", "Entrada", "Foto", "Hobby"]
