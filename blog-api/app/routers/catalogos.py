from fastapi import Depends, Response

from app.core.security import exigir_admin
from app.dependencias import servicio_aprendizajes, servicio_contactos, servicio_cursos, servicio_hobbies
from app.routers._catalogo import crear_router_catalogo
from app.schemas.aprendizaje import AprendizajeCrear, AprendizajeEditar, AprendizajeSalida
from app.schemas.contacto import ContactoCrear, ContactoEditar, ContactoSalida
from app.schemas.curso import CursoCrear, CursoEditar, CursoSalida
from app.schemas.hobby import FotoCrear, FotoEditar, FotoSalida, HobbyCrear, HobbyEditar, HobbySalida
from app.services.catalogos import HobbyServicio
from fastapi import APIRouter

cursos = crear_router_catalogo("cursos", "Cursos", CursoSalida, CursoCrear, CursoEditar, servicio_cursos)
aprendizajes = crear_router_catalogo("aprendizajes", "Aprendizajes", AprendizajeSalida,
                                     AprendizajeCrear, AprendizajeEditar, servicio_aprendizajes)
contactos = crear_router_catalogo("contactos", "Contactos", ContactoSalida,
                                  ContactoCrear, ContactoEditar, servicio_contactos)
hobbies = crear_router_catalogo("hobbies", "Hobbies", HobbySalida, HobbyCrear, HobbyEditar, servicio_hobbies)


# Las fotos se leen dentro del hobby (campo fotos); aquí solo se escriben.
@hobbies.post("/{hobby_id}/fotos", response_model=FotoSalida, status_code=201,
              dependencies=[Depends(exigir_admin)], tags=["Fotos"])
def crear_foto(hobby_id: int, cuerpo: FotoCrear, response: Response,
               servicio: HobbyServicio = Depends(servicio_hobbies)):
    foto = servicio.crear_foto(hobby_id, cuerpo.model_dump())
    response.headers["Location"] = f"/api/v1/hobbies/{hobby_id}"
    return foto


fotos = APIRouter(prefix="/fotos", tags=["Fotos"], dependencies=[Depends(exigir_admin)])


@fotos.patch("/{id}", response_model=FotoSalida)
def editar_foto(id: int, cuerpo: FotoEditar, servicio: HobbyServicio = Depends(servicio_hobbies)):
    return servicio.editar_foto(id, cuerpo.model_dump(exclude_unset=True))   # hobbyId => 422 (RN-08)


@fotos.delete("/{id}", status_code=204)
def eliminar_foto(id: int, servicio: HobbyServicio = Depends(servicio_hobbies)):
    servicio.eliminar_foto(id)
    return Response(status_code=204)
