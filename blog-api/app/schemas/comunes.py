"""Base de los esquemas + validadores de FORMATO reutilizables.
Los esquemas solo validan la forma de cada campo; las reglas de negocio viven en services/."""
import re
from urllib.parse import urlsplit
from typing import ClassVar, Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic.alias_generators import to_camel

from app.core.tiempo import hoy, mes_actual

T = TypeVar("T")


class ModeloEntrante(BaseModel):
    """Cuerpo de POST/PATCH. extra=forbid: un campo desconocido (id, hobbyId...) da 422.
    El cliente usa camelCase (imagenUrl); dentro del código es snake_case (imagen_url)."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, alias_generator=to_camel)


class ModeloEditar(ModeloEntrante):
    """Base de los PATCH: al menos un campo, y algunos campos no admiten null."""
    NO_NULOS: ClassVar[set] = set()

    @model_validator(mode="after")
    def _validar_parche(self):
        if not self.model_fields_set:
            raise ValueError("El cuerpo debe traer al menos un campo editable")
        for campo in self.NO_NULOS & self.model_fields_set:
            if getattr(self, campo) is None:
                raise ValueError(f"{campo} no puede ser null")
        return self


class ModeloSalida(BaseModel):
    """Respuestas: se leen del objeto de la base y salen en camelCase."""
    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)


class Pagina(BaseModel, Generic[T]):
    datos: list[T]
    pagina: int
    limite: int
    total: int


def armar_pagina(items, pagina: int, limite: int, total: int) -> dict:
    return {"datos": items, "pagina": pagina, "limite": limite, "total": total}


# ---- validadores de formato
def no_futura(v):
    if v is not None and v > hoy():
        raise ValueError("La fecha no puede ser futura")
    return v


def fecha_mes(v):
    if v is None:
        return v
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", v) or v.startswith("0000"):
        raise ValueError("La fecha debe tener formato AAAA-MM (mes 01 a 12)")
    if v > mes_actual():
        raise ValueError("La fecha no puede ser futura")
    return v


def https(v):
    if v is not None:
        try:
            parsed = urlsplit(v)
            valid = (parsed.scheme == "https" and parsed.hostname and not parsed.username
                     and not parsed.password and not any(c.isspace() for c in v))
            parsed.port
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("La url debe ser HTTPS válida y tener un dominio")
    return v


def etiquetas(v):
    if v is None:
        return v
    if len(v) > 5:
        raise ValueError("Máximo 5 etiquetas")
    limpias = [e.strip() for e in v]
    if any(not e or len(e) > 20 for e in limpias):
        raise ValueError("Cada etiqueta debe tener de 1 a 20 caracteres")
    if len({e.lower() for e in limpias}) != len(limpias):
        raise ValueError("Las etiquetas no pueden repetirse")
    return limpias
