from typing import Optional

from pydantic import Field, field_validator

from app.schemas.comunes import ModeloEditar, ModeloEntrante, ModeloSalida, etiquetas


class AprendizajeCrear(ModeloEntrante):
    titulo: str = Field(min_length=1, max_length=80)
    descripcion: str = Field(min_length=1)
    etiquetas: list[str] = Field(default_factory=list)

    @field_validator("etiquetas")
    @classmethod
    def _etiquetas(cls, v):
        return etiquetas(v)


class AprendizajeEditar(ModeloEditar):
    NO_NULOS = {"titulo", "descripcion", "etiquetas"}
    titulo: Optional[str] = Field(None, min_length=1, max_length=80)
    descripcion: Optional[str] = Field(None, min_length=1)
    etiquetas: Optional[list[str]] = None

    @field_validator("etiquetas")
    @classmethod
    def _etiquetas(cls, v):
        return etiquetas(v)


class AprendizajeSalida(ModeloSalida):
    id: int
    titulo: str
    descripcion: str
    etiquetas: list[str]
