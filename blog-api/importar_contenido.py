"""Importa una vez el contenido del blog de Diego. Conserva ediciones posteriores."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from sqlalchemy import select
from app.core.config import PROJECT_ROOT
from app.core.database import Base, SessionLocal, engine
from app.models import Entrada, Curso, Aprendizaje, Hobby, Foto, Contacto
from app.models.panel import ConfiguracionSitio
from app.schemas.entrada import EntradaCrear
from app.schemas.curso import CursoCrear
from app.schemas.aprendizaje import AprendizajeCrear
from app.schemas.hobby import HobbyCrear, FotoCrear
from app.schemas.contacto import ContactoCrear


def importar(db, data):
    if db.get(ConfiguracionSitio, 2):
        return False

    def upsert(model, schema, values, field, demo=None):
        validated = schema.model_validate(values).model_dump()
        row = db.scalar(select(model).where(getattr(model, field) == validated[field]))
        if row is None and demo:
            row = db.scalar(select(model).where(*(getattr(model, k) == v for k, v in demo.items())))
        if row is None:
            row = model(**validated); db.add(row)
        elif demo and all(getattr(row, k) == v for k, v in demo.items()):
            for k, v in validated.items(): setattr(row, k, v)
        db.flush()
        return row

    for index, item in enumerate(data['posts']):
        demo = [{'titulo':'Mi primera entrada','contenido':'Bienvenido a mi blog.'},
                {'titulo':'Aprendiendo Kotlin','contenido':'Notas de la semana.'}][index] if index < 2 else None
        upsert(Entrada, EntradaCrear, {**item, 'estado':'publicada'}, 'titulo', demo)
    for item in data['cursos']:
        demo = {'titulo':'AWS Cloud Practitioner Essentials','descripcion':'Fundamentos de la nube.'} if item['emisor']=='AWS' else None
        upsert(Curso, CursoCrear, item, 'titulo', demo)
    for item in data['aprendiendo']:
        upsert(Aprendizaje, AprendizajeCrear, item, 'titulo', {'titulo':item['titulo'],'descripcion':'Estoy aprendiendo...'})
    for item in data['hobbies']:
        values = {k:v for k,v in item.items() if k!='fotos'}
        hobby = upsert(Hobby, HobbyCrear, values, 'nombre', {'nombre':item['nombre'],'descripcion':'Me gusta fotografiar...'})
        for i, photo in enumerate(item['fotos']):
            values = FotoCrear.model_validate(photo).model_dump()
            row = db.scalar(select(Foto).where(Foto.hobby_id==hobby.id, Foto.url==values['url']))
            if row is None and i == 0:
                row = db.scalar(select(Foto).where(Foto.hobby_id==hobby.id, Foto.url=='images/foto-1.jpg', Foto.alt=='Atardecer en el malecón'))
                if row:
                    row.url, row.alt = values['url'], values['alt']
            if row is None: db.add(Foto(hobby_id=hobby.id, **values))
    for item in data['contactos']:
        demo = {'nombre':'GitHub','url':'https://github.com/usuario'} if item['nombre']=='GitHub' else None
        upsert(Contacto, ContactoCrear, item, 'nombre', demo)
    db.add(ConfiguracionSitio(id=2, datos={'importacion':'contenido-personal-v1'}))
    db.commit()
    return True


def main():
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        conn.exec_driver_sql('CREATE UNIQUE INDEX IF NOT EXISTS ux_hobby_nombre_unicode ON hobbies (unicode_casefold(nombre))')
    with SessionLocal() as db:
        if db.get(ConfiguracionSitio, 2):
            print('El contenido personal ya está importado. Se conservan tus cambios.'); return
        if engine.dialect.name=='sqlite' and engine.url.database not in (None, ':memory:'):
            backup=PROJECT_ROOT / ('blog.db.backup-'+datetime.now().strftime('%Y%m%d-%H%M%S'))
            raw=engine.raw_connection()
            try:
                with sqlite3.connect(backup) as destination: raw.driver_connection.backup(destination)
            finally: raw.close()
            print('Respaldo creado:',backup.name)
        data=json.loads((PROJECT_ROOT/'contenido_personal.json').read_text())
        importar(db,data)
        print('Contenido de Diego importado. Borradores, archivos y cambios propios conservados.')


if __name__=='__main__': main()
