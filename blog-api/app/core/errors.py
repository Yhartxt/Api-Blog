"""Errores de dominio + manejadores. Todo error sale como { "error": "...", "codigo": N }.

Las capas internas lanzan estas excepciones sin saber nada de HTTP;
solo este módulo las traduce a respuestas.
"""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("blog-api")


class ErrorAPI(Exception):
    codigo = 500

    def __init__(self, mensaje: str, headers: dict | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.headers = headers


class ParametroInvalido(ErrorAPI):
    codigo = 400


class NoAutorizado(ErrorAPI):
    codigo = 401


class NoEncontrado(ErrorAPI):
    codigo = 404


class Conflicto(ErrorAPI):
    codigo = 409


class ReglaInvalida(ErrorAPI):
    codigo = 422


def _resp(mensaje: str, codigo: int, headers=None):
    return JSONResponse({"error": mensaje, "codigo": codigo}, status_code=codigo, headers=headers)


def registrar_errores(app: FastAPI):
    @app.exception_handler(ErrorAPI)
    async def _dominio(request: Request, exc: ErrorAPI):
        return _resp(exc.mensaje, exc.codigo, exc.headers)

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException):  # rutas desconocidas, 405...
        return _resp(str(exc.detail), exc.status_code, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def _validacion(request: Request, exc: RequestValidationError):
        errores = exc.errors()

        def mensaje(e):
            texto = e["msg"].removeprefix("Value error, ")
            campo = ".".join(str(p) for p in e["loc"] if p != "body")
            return f"{campo}: {texto}" if campo else texto

        # 400: JSON roto o parámetro de ruta/consulta inválido. 422: campo del cuerpo.
        if any(e["type"] == "json_invalid" for e in errores):
            return _resp("El cuerpo no es JSON válido", 400)
        if any(e["loc"][0] in ("path", "query") for e in errores):
            return _resp(mensaje(errores[0]), 400)
        return _resp(mensaje(errores[0]), 422)

    @app.exception_handler(Exception)
    async def _inesperado(request: Request, exc: Exception):   # RNF-09: registrar 5xx
        log.exception("Error 5xx en %s %s", request.method, request.url.path)
        return _resp("Error interno del servidor", 500)
