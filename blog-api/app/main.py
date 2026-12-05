from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import app.models
from app.core.body_limit import LimitarCuerpo
from app.core.config import settings
from app.core.database import Base, engine
from app.core.errors import registrar_errores
from app.routers import catalogos, entradas, panel, archivos

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    if engine.dialect.name == 'sqlite':
        with engine.begin() as conn:
            conn.exec_driver_sql('CREATE UNIQUE INDEX IF NOT EXISTS ux_hobby_nombre_unicode '
                                 'ON hobbies (unicode_casefold(nombre))')
    yield


app = FastAPI(title='Blog de Diego · API', version='1.1.0', lifespan=lifespan)
registrar_errores(app)
app.add_middleware(LimitarCuerpo)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
                   allow_headers=['Content-Type', 'Authorization'])


@app.middleware('http')
async def headers(request: Request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


for router in (entradas.router, catalogos.cursos, catalogos.aprendizajes, catalogos.hobbies,
               catalogos.contactos, catalogos.fotos, panel.router, archivos.router):
    app.include_router(router, prefix='/api/v1')


@app.get('/health')
def health():
    return {'status': 'ok'}


archivos.MEDIA_DIR.mkdir(parents=True, exist_ok=True)
app.mount('/media', StaticFiles(directory=archivos.MEDIA_DIR), name='media')
