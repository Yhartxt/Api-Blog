import hashlib
from datetime import datetime, timezone
from fastapi import HTTPException
from app.core.config import settings

COOKIE = "blog_sesion"


def ahora():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def huella(value):
    return hashlib.sha256(value.encode()).hexdigest()


def verificar_origen(request):
    origin = request.headers.get("origin")
    if origin and origin not in {str(request.base_url).rstrip("/"), *settings.cors_origins}:
        raise HTTPException(403, "Origen no permitido")
