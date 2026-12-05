"""Distingue visitante de administrador (RN-02)."""
import logging
import secrets
from typing import Optional

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.sesion import COOKIE, ahora, huella, verificar_origen
from app.models.panel import Sesion

from app.core.config import settings
from app.core.errors import NoAutorizado

log = logging.getLogger("blog-api")


def _clave_valida(authorization: Optional[str]) -> bool:
    clave = settings.admin_key
    if not clave or not authorization:      # sin ADMIN_KEY nadie es administrador
        return False
    return secrets.compare_digest(authorization.encode(), f"Bearer {clave}".encode())


def es_admin(request: Request, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> bool:
    """Para las consultas GET: una clave ausente o mala simplemente es un visitante."""
    if _clave_valida(authorization):
        return True
    token = request.cookies.get(COOKIE, "")
    session = db.get(Sesion, huella(token)) if token else None
    valid = bool(settings.admin_key and session and session.vence > ahora()
                 and session.clave_version == huella(settings.admin_key))
    if valid and request.method not in {"GET", "HEAD", "OPTIONS"}:
        verificar_origen(request)
    return valid


def exigir_admin(authorization: Optional[str] = Header(None), admin: bool = Depends(es_admin)) -> None:
    """Para crear, editar y eliminar."""
    if not admin:
        if authorization:                    # RNF-09: se registra el intento, nunca la clave
            log.warning("Intento con clave de administrador inválida")
        raise NoAutorizado("Falta la clave de administrador o es incorrecta",
                           headers={"WWW-Authenticate": "Bearer"})
