"""Fábrica de routers para los recursos con el mismo patrón (cursos, aprendizajes, hobbies, contactos)."""
from fastapi import APIRouter, Depends, Query, Response

from app.core.config import settings
from app.core.security import exigir_admin
from app.schemas.comunes import Pagina, armar_pagina


def crear_router_catalogo(prefijo, etiqueta, Salida, Crear, Editar, dependencia_servicio) -> APIRouter:
    router = APIRouter(prefix=f"/{prefijo}", tags=[etiqueta])

    @router.get("", response_model=Pagina[Salida])
    def listar(pagina: int = Query(1, ge=1), limite: int = Query(10, ge=1, le=settings.limite_maximo),
               servicio=Depends(dependencia_servicio)):
        items, total = servicio.listar(pagina, limite)
        return armar_pagina(items, pagina, limite, total)

    @router.get("/{id}", response_model=Salida)
    def obtener(id: int, servicio=Depends(dependencia_servicio)):
        return servicio.obtener(id)

    @router.post("", response_model=Salida, status_code=201, dependencies=[Depends(exigir_admin)])
    def crear(cuerpo: Crear, response: Response, servicio=Depends(dependencia_servicio)):
        obj = servicio.crear(cuerpo.model_dump())
        response.headers["Location"] = f"/api/v1/{prefijo}/{obj.id}"
        return obj

    @router.patch("/{id}", response_model=Salida, dependencies=[Depends(exigir_admin)])
    def editar(id: int, cuerpo: Editar, servicio=Depends(dependencia_servicio)):
        return servicio.editar(id, cuerpo.model_dump(exclude_unset=True))

    @router.delete("/{id}", status_code=204, dependencies=[Depends(exigir_admin)])
    def eliminar(id: int, servicio=Depends(dependencia_servicio)):
        servicio.eliminar(id)
        return Response(status_code=204)

    return router
