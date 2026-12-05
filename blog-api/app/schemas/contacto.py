from typing import Optional

from pydantic import Field, field_validator

from app.schemas.comunes import ModeloEditar, ModeloEntrante, ModeloSalida, https


class ContactoCrear(ModeloEntrante):
    nombre: str = Field(min_length=1, max_length=30)
    detalle: Optional[str] = Field(None, max_length=60)
    url: str = Field(min_length=1, max_length=255)

    @field_validator("url")
    @classmethod
    def _url(cls, v):
        return https(v)


class ContactoEditar(ModeloEditar):
    NO_NULOS = {"nombre", "url"}
    nombre: Optional[str] = Field(None, min_length=1, max_length=30)
    detalle: Optional[str] = Field(None, max_length=60)
    url: Optional[str] = Field(None, min_length=1, max_length=255)

    @field_validator("url")
    @classmethod
    def _url(cls, v):
        return https(v)


class ContactoSalida(ModeloSalida):
    id: int
    nombre: str
    detalle: Optional[str]
    url: str
