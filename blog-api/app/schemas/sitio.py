from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class PerfilSitio(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    nombre: str = Field("Diego Solis Ruz", min_length=1, max_length=80)
    ocupacion: str = Field("Estudiante de Ingeniería en Software", min_length=1, max_length=120)
    titulo: str = Field("Soy Diego. Aquí comparto lo que voy aprendiendo.", min_length=1, max_length=180)
    introduccion: str = Field("Bases de datos, desarrollo web y aplicaciones con Kotlin. Un espacio para mis proyectos, mis apuntes y las cosas que me inspiran.", min_length=1, max_length=600)
    sobreMi: str = Field("Soy estudiante de cuarto semestre de Ingeniería en Software. Mi área más fuerte son las bases de datos y ahora aprendo desarrollo web y aplicaciones Android con Kotlin.", min_length=1, max_length=3000)
    acento: Literal["grafito", "bosque", "azul"] = "grafito"
