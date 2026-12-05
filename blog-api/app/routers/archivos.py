import hashlib
import os
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from app.core.config import PROJECT_ROOT
from app.core.security import exigir_admin

MEDIA_DIR = Path(os.getenv("MEDIA_DIR", PROJECT_ROOT / "media"))
router = APIRouter(tags=["Imágenes"])


def extension(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    raise HTTPException(422, "Selecciona una imagen PNG, JPEG, GIF o WebP")


@router.post("/archivos", status_code=201, dependencies=[Depends(exigir_admin)])
async def subir(request: Request):
    data = await request.body()
    suffix = extension(data)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    name = hashlib.sha256(data).hexdigest() + suffix
    path = MEDIA_DIR / name
    if not path.exists():
        path.write_bytes(data)
    return {"url": f"/media/{name}"}
