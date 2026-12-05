"""Capa de LLAMADAS (HTTP): lee la petición, llama al servicio, arma la respuesta.
Sin reglas de negocio aquí."""
from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, Response

from app.core.config import settings
from app.core.security import es_admin, exigir_admin
from app.dependencias import servicio_entradas
from app.schemas.comunes import Pagina, armar_pagina
from app.schemas.entrada import EntradaCrear, EntradaEditar, EntradaSalida
from app.services.entradas import EntradaServicio

router = APIRouter(prefix="/entradas", tags=["Entradas"])


@router.get("", response_model=Pagina[EntradaSalida])
def listar_entradas(
    pagina: int = Query(1, ge=1),
    limite: int = Query(10, ge=1, le=settings.limite_maximo),
    busqueda: Optional[str] = None,
    categoria: Optional[str] = None,
    estado: Optional[Literal["borrador", "publicada", "archivada"]] = None,
    admin: bool = Depends(es_admin),
    servicio: EntradaServicio = Depends(servicio_entradas),
):
    items, total = servicio.listar(pagina, limite, busqueda, categoria, estado, admin)
    return armar_pagina(items, pagina, limite, total)


@router.get("/{id}", response_model=EntradaSalida)
def obtener_entrada(id: int, admin: bool = Depends(es_admin),
                    servicio: EntradaServicio = Depends(servicio_entradas)):
    return servicio.obtener(id, admin)


@router.post("", response_model=EntradaSalida, status_code=201, dependencies=[Depends(exigir_admin)])
def crear_entrada(cuerpo: EntradaCrear, response: Response,
                  servicio: EntradaServicio = Depends(servicio_entradas)):
    entrada = servicio.crear(cuerpo.model_dump())
    response.headers["Location"] = f"/api/v1/entradas/{entrada.id}"
    return entrada


@router.patch("/{id}", response_model=EntradaSalida, dependencies=[Depends(exigir_admin)])
def editar_entrada(id: int, cuerpo: EntradaEditar,
                   servicio: EntradaServicio = Depends(servicio_entradas)):
    return servicio.editar(id, cuerpo.model_dump(exclude_unset=True))    # omitido != null


@router.delete("/{id}", status_code=204, dependencies=[Depends(exigir_admin)])
def eliminar_entrada(id: int, servicio: EntradaServicio = Depends(servicio_entradas)):
    servicio.eliminar(id)
    return Response(status_code=204)
