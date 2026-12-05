from typing import Optional

from pydantic import Field, field_validator

from app.schemas.comunes import ModeloEditar, ModeloEntrante, ModeloSalida, fecha_mes


class CursoCrear(ModeloEntrante):
    titulo: str = Field(min_length=1, max_length=100)
    emisor: str = Field(min_length=1, max_length=60)
    fecha: str
    imagen_url: Optional[str] = Field(None, max_length=255)
    descripcion: Optional[str] = Field(None, max_length=300)

    @field_validator("fecha")
    @classmethod
    def _fecha(cls, v):
        return fecha_mes(v)


class CursoEditar(ModeloEditar):
    NO_NULOS = {"titulo", "emisor", "fecha"}
    titulo: Optional[str] = Field(None, min_length=1, max_length=100)
    emisor: Optional[str] = Field(None, min_length=1, max_length=60)
    fecha: Optional[str] = None
    imagen_url: Optional[str] = Field(None, max_length=255)
    descripcion: Optional[str] = Field(None, max_length=300)

    @field_validator("fecha")
    @classmethod
    def _fecha(cls, v):
        return fecha_mes(v)


class CursoSalida(ModeloSalida):
    id: int
    titulo: str
    emisor: str
    fecha: str
    imagen_url: Optional[str]
    descripcion: Optional[str]
