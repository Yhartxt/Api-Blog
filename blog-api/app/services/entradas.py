"""Capa de LÓGICA de Entrada: RN-01, RN-03, RN-04, RN-05, RN-06, RN-11.
No sabe nada de HTTP: recibe datos simples y lanza errores de dominio."""
from typing import Optional

from app.core.errors import Conflicto, NoAutorizado, NoEncontrado, ReglaInvalida
from app.core.tiempo import hoy
from app.models import Entrada
from app.repositories.entradas import EntradaRepositorio

# RN-03: transiciones permitidas (origen, destino)
TRANSICIONES = {("borrador", "publicada"), ("publicada", "borrador"),
                ("publicada", "archivada"), ("archivada", "publicada")}


def _limpio(texto: Optional[str]) -> Optional[str]:
    return (texto or "").strip() or None


class EntradaServicio:
    def __init__(self, repo: EntradaRepositorio):
        self.repo = repo

    # ---- lectura (RN-01)
    def listar(self, pagina, limite, busqueda, categoria, estado, admin: bool):
        if not admin:
            if estado not in (None, "publicada"):
                raise NoAutorizado("Solo el administrador puede consultar otros estados")
            estado = "publicada"
        return self.repo.listar_filtrado(pagina, limite, busqueda, categoria, estado)

    def obtener(self, id: int, admin: bool = True) -> Entrada:
        entrada = self.repo.obtener(id)
        # 404 y no 403: no se revela que una entrada no publicada existe
        if entrada is None or (not admin and entrada.estado != "publicada"):
            raise NoEncontrado("Entrada no encontrada")
        return entrada

    # ---- escritura
    def crear(self, datos: dict) -> Entrada:
        contenido = _limpio(datos.get("contenido"))
        if datos["estado"] == "publicada" and not contenido:            # RN-05
            raise ReglaInvalida("No se puede publicar una entrada sin contenido")
        return self.repo.guardar(Entrada(
            titulo=datos["titulo"], categoria=datos["categoria"], contenido=contenido,
            fecha=datos.get("fecha") or hoy(), estado=datos["estado"]))      # RN-06

    def editar(self, id: int, datos: dict) -> Entrada:
        entrada = self.obtener(id)
        actual = entrada.estado
        nuevo = datos.get("estado", actual)

        if actual == "archivada" and set(datos) - {"estado"}:               # RN-04
            raise Conflicto("Una entrada archivada solo admite cambiar su estado; restáurala primero")
        if nuevo != actual and (actual, nuevo) not in TRANSICIONES:         # RN-03
            raise Conflicto(f"Transición no permitida: {actual} -> {nuevo}")

        # RN-05 se evalúa contra el estado RESULTANTE (contenido nuevo si viene, si no el actual)
        contenido = _limpio(datos["contenido"] if "contenido" in datos else entrada.contenido)
        if nuevo == "publicada" and not contenido:
            raise ReglaInvalida("No se puede publicar una entrada sin contenido")
        if "contenido" in datos:
            datos["contenido"] = contenido

        if actual == "borrador" and nuevo == "publicada" and "fecha" not in datos:   # RN-06
            datos["fecha"] = hoy()

        for campo, valor in datos.items():
            setattr(entrada, campo, valor)
        return self.repo.guardar(entrada)

    def eliminar(self, id: int) -> None:                                    # RN-11
        self.repo.eliminar(self.obtener(id))
