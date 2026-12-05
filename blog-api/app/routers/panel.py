import os
import secrets
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import exigir_admin
from app.core.sesion import COOKIE, ahora, huella, verificar_origen
from app.models import Entrada, Curso, Aprendizaje, Hobby, Contacto, Foto
from app.models.panel import Sesion, ConfiguracionSitio
from app.schemas.sitio import PerfilSitio
from app.schemas.entrada import EntradaSalida
from app.schemas.curso import CursoSalida
from app.schemas.aprendizaje import AprendizajeSalida
from app.schemas.hobby import HobbySalida
from app.schemas.contacto import ContactoSalida

router = APIRouter(tags=["Administración"])


class Acceso(BaseModel):
    clave: str = Field(min_length=1, max_length=1024)


@router.post("/sesion")
def entrar(body: Acceso, request: Request, response: Response, db: Session = Depends(get_db)):
    verificar_origen(request)
    if not settings.admin_key or not secrets.compare_digest(body.clave.encode(), settings.admin_key.encode()):
        raise HTTPException(401, "La clave de administrador no es correcta")
    token = secrets.token_urlsafe(32)
    db.execute(delete(Sesion).where(Sesion.vence <= ahora()))
    db.add(Sesion(token=huella(token), vence=ahora() + timedelta(hours=8), clave_version=huella(settings.admin_key)))
    db.commit()
    response.set_cookie(COOKIE, token, max_age=8 * 3600, httponly=True, samesite="lax",
                        secure=os.getenv("ENVIRONMENT") == "production", path="/api/v1")
    response.headers["Cache-Control"] = "no-store"
    return {"administrador": True}


@router.get("/sesion", dependencies=[Depends(exigir_admin)])
def comprobar():
    return {"administrador": True}


@router.delete("/sesion", status_code=204)
def salir(request: Request, db: Session = Depends(get_db)):
    verificar_origen(request)
    db.execute(delete(Sesion).where(Sesion.token == huella(request.cookies.get(COOKIE, ""))))
    db.commit()
    response = Response(status_code=204)
    response.delete_cookie(COOKIE, path="/api/v1")
    return response


@router.get("/sitio", response_model=PerfilSitio)
def perfil(db: Session = Depends(get_db)):
    row = db.get(ConfiguracionSitio, 1)
    return row.datos if row else PerfilSitio()


@router.put("/sitio", response_model=PerfilSitio, dependencies=[Depends(exigir_admin)])
def editar_perfil(body: PerfilSitio, db: Session = Depends(get_db)):
    db.merge(ConfiguracionSitio(id=1, datos=body.model_dump()))
    db.commit()
    return body


@router.get("/resumen", dependencies=[Depends(exigir_admin)])
def resumen(db: Session = Depends(get_db)):
    states = dict(db.execute(select(Entrada.estado, func.count()).group_by(Entrada.estado)).all())
    counts = {name: db.scalar(select(func.count()).select_from(model)) for name, model in
              [("cursos", Curso), ("aprendizajes", Aprendizaje), ("hobbies", Hobby), ("contactos", Contacto), ("fotos", Foto)]}
    recent = db.scalars(select(Entrada).order_by(Entrada.fecha.desc(), Entrada.id.desc()).limit(5)).all()
    return {"estados": {name: states.get(name, 0) for name in ("borrador", "publicada", "archivada")},
            "totales": {"entradas": sum(states.values()), **counts},
            "recientes": [EntradaSalida.model_validate(e) for e in recent]}


@router.get("/exportar", dependencies=[Depends(exigir_admin)])
def exportar(db: Session = Depends(get_db)):
    data = {name: [schema.model_validate(row).model_dump(mode="json", by_alias=True)
                   for row in db.scalars(select(model).order_by(model.id)).all()]
            for name, model, schema in [("entradas", Entrada, EntradaSalida), ("cursos", Curso, CursoSalida),
                ("aprendizajes", Aprendizaje, AprendizajeSalida), ("hobbies", Hobby, HobbySalida), ("contactos", Contacto, ContactoSalida)]}
    profile = perfil(db)
    return {"version": 1, "sitio": profile.model_dump() if isinstance(profile, PerfilSitio) else profile, **data}
