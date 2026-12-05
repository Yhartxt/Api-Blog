"""Ensamblado: aquí se conecta cada capa con la siguiente (router -> servicio -> repositorio -> sesión)."""
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.catalogos import AprendizajeRepositorio, ContactoRepositorio, CursoRepositorio
from app.repositories.entradas import EntradaRepositorio
from app.repositories.hobbies import FotoRepositorio, HobbyRepositorio
from app.services.catalogos import CatalogoServicio, HobbyServicio
from app.services.entradas import EntradaServicio


def servicio_entradas(db: Session = Depends(get_db)) -> EntradaServicio:
    return EntradaServicio(EntradaRepositorio(db))


def servicio_cursos(db: Session = Depends(get_db)) -> CatalogoServicio:
    return CatalogoServicio(CursoRepositorio(db), "Curso")


def servicio_aprendizajes(db: Session = Depends(get_db)) -> CatalogoServicio:
    return CatalogoServicio(AprendizajeRepositorio(db), "Aprendizaje")


def servicio_contactos(db: Session = Depends(get_db)) -> CatalogoServicio:
    return CatalogoServicio(ContactoRepositorio(db), "Contacto")


def servicio_hobbies(db: Session = Depends(get_db)) -> HobbyServicio:
    return HobbyServicio(HobbyRepositorio(db), FotoRepositorio(db))
