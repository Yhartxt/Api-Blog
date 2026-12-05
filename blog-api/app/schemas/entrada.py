from datetime import date
from typing import Literal, Optional

from pydantic import Field, field_validator

from app.schemas.comunes import ModeloEditar, ModeloEntrante, ModeloSalida, no_futura


class EntradaCrear(ModeloEntrante):
    titulo: str = Field(min_length=3, max_length=80)
    categoria: str = Field("General", min_length=1, max_length=20)
    contenido: Optional[str] = None
    fecha: Optional[date] = None
    estado: Literal["borrador", "publicada"] = "borrador"     # archivada al crear: 422

    @field_validator("fecha")
    @classmethod
    def _fecha(cls, v):
        return no_futura(v)


class EntradaEditar(ModeloEditar):
    NO_NULOS = {"titulo", "categoria", "fecha", "estado"}
    titulo: Optional[str] = Field(None, min_length=3, max_length=80)
    categoria: Optional[str] = Field(None, min_length=1, max_length=20)
    contenido: Optional[str] = None
    fecha: Optional[date] = None
    estado: Optional[Literal["borrador", "publicada", "archivada"]] = None

    @field_validator("fecha")
    @classmethod
    def _fecha(cls, v):
        return no_futura(v)


class EntradaSalida(ModeloSalida):
    id: int
    titulo: str
    categoria: str
    contenido: Optional[str]
    fecha: date
    estado: str
