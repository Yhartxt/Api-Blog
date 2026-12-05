from typing import Optional

from pydantic import Field

from app.schemas.comunes import ModeloEditar, ModeloEntrante, ModeloSalida


class HobbyCrear(ModeloEntrante):
    nombre: str = Field(min_length=1, max_length=50)
    descripcion: Optional[str] = None


class HobbyEditar(ModeloEditar):
    NO_NULOS = {"nombre"}
    nombre: Optional[str] = Field(None, min_length=1, max_length=50)
    descripcion: Optional[str] = None


# hobbyId va en la ruta, nunca en el cuerpo: enviarlo da 422 (RN-08)
class FotoCrear(ModeloEntrante):
    url: str = Field(min_length=1, max_length=255)
    alt: str = Field(min_length=1, max_length=120)


class FotoEditar(ModeloEditar):
    NO_NULOS = {"url", "alt"}
    url: Optional[str] = Field(None, min_length=1, max_length=255)
    alt: Optional[str] = Field(None, min_length=1, max_length=120)


class FotoSalida(ModeloSalida):
    id: int
    hobby_id: int
    url: str
    alt: str


class HobbySalida(ModeloSalida):
    id: int
    nombre: str
    descripcion: Optional[str]
    fotos: list[FotoSalida]
