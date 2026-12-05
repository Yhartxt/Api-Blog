import json
from pathlib import Path
import pytest
from sqlalchemy import select
from app.main import app
from app.core.database import get_db
from app.models import Entrada
from importar_contenido import importar

B = '/api/v1'


def login(client):
    response = client.post(B + '/sesion', json={'clave': 'clave-de-prueba'})
    assert response.status_code == 200, response.text
    return response


def test_session_is_private_and_revocable(client):
    assert client.get(B + '/sesion').status_code == 401
    assert client.post(B + '/sesion', json={'clave': 'incorrecta'}).status_code == 401
    response = login(client)
    assert 'httponly' in response.headers['set-cookie'].lower()
    assert client.get(B + '/sesion').status_code == 200
    token = client.cookies.get('blog_sesion')
    assert client.delete(B + '/sesion').status_code == 204
    client.cookies.set('blog_sesion', token)
    assert client.get(B + '/sesion').status_code == 401


def test_cookie_auth_works_for_all_original_resources(client):
    login(client)
    entry = client.post(B + '/entradas', json={'titulo': 'Una idea', 'contenido': 'Un apunte'}).json()
    assert client.get(B + '/entradas?estado=borrador').json()['total'] == 1
    assert client.patch(f"{B}/entradas/{entry['id']}", json={'estado': 'publicada'}).status_code == 200
    assert client.patch(f"{B}/entradas/{entry['id']}", json={'estado': 'archivada'}).status_code == 200
    assert client.patch(f"{B}/entradas/{entry['id']}", json={'titulo': 'Cambio'}).status_code == 409
    client.cookies.clear()
    assert client.get(B + '/entradas').json()['total'] == 0
    assert client.get(f"{B}/entradas/{entry['id']}").status_code == 404


@pytest.mark.parametrize('resource,payload,patch', [
    ('cursos', {'titulo': 'Curso de Linux', 'emisor': 'Cisco', 'fecha': '2026-06'}, {'descripcion': 'Mis notas'}),
    ('aprendizajes', {'titulo': 'Kotlin', 'descripcion': 'Composables', 'etiquetas': ['Android']}, {'etiquetas': ['Kotlin']}),
    ('hobbies', {'nombre': 'Fotografía'}, {'descripcion': 'Mi galería'}),
    ('contactos', {'nombre': 'GitHub', 'url': 'https://github.com/Yhartxt'}, {'detalle': 'Mis proyectos'}),
])
def test_catalog_lifecycle(client, resource, payload, patch):
    login(client)
    response = client.post(f'{B}/{resource}', json=payload)
    assert response.status_code == 201, response.text
    id = response.json()['id']
    assert client.patch(f'{B}/{resource}/{id}', json=patch).status_code == 200
    assert client.get(f'{B}/{resource}').json()['total'] == 1
    assert client.delete(f'{B}/{resource}/{id}').status_code == 204


def test_gallery_edit_and_cascade(client):
    login(client)
    hobby = client.post(B + '/hobbies', json={'nombre': 'Fotos'}).json()
    photo = client.post(f"{B}/hobbies/{hobby['id']}/fotos", json={'url': '/img/foto-1.JPG', 'alt': 'Una fotografía'}).json()
    assert client.patch(f"{B}/fotos/{photo['id']}", json={'alt': 'Descripción corregida'}).status_code == 200
    assert client.get(f"{B}/hobbies/{hobby['id']}").json()['fotos'][0]['alt'] == 'Descripción corregida'
    client.delete(f"{B}/hobbies/{hobby['id']}")
    assert client.delete(f"{B}/fotos/{photo['id']}").status_code == 404


def test_summary_and_export_are_private(client):
    for path in ['/resumen', '/exportar']:
        assert client.get(B + path).status_code == 401
    login(client)
    client.post(B + '/entradas', json={'titulo': 'Mi borrador'})
    client.post(B + '/entradas', json={'titulo': 'Publicación', 'contenido': 'Contenido', 'estado': 'publicada'})
    assert client.get(B + '/resumen').json()['estados'] == {'borrador': 1, 'publicada': 1, 'archivada': 0}
    export = client.get(B + '/exportar')
    assert len(export.json()['entradas']) == 2
    assert 'clave-de-prueba' not in export.text and 'sesiones_admin' not in export.text


def test_profile_update_and_validation(client):
    profile = client.get(B + '/sitio').json()
    assert profile['nombre'] == 'Diego Solis Ruz'
    assert client.put(B + '/sitio', json=profile).status_code == 401
    login(client)
    profile.update(titulo='Mis proyectos y aprendizajes', acento='bosque')
    assert client.put(B + '/sitio', json=profile).status_code == 200
    assert client.get(B + '/sitio').json()['acento'] == 'bosque'
    assert client.put(B + '/sitio', json={**profile, 'acento': 'css-arbitrario'}).status_code == 422


def test_cross_origin_writes_rejected(client):
    login(client)
    headers = {'Origin': 'https://otro-sitio.example'}
    assert client.post(B + '/entradas', json={'titulo': 'No autorizado'}, headers=headers).status_code == 403
    assert client.delete(B + '/sesion', headers=headers).status_code == 403


def test_upload_auth_type_limit_and_deduplication(client, tmp_path, monkeypatch):
    from app.routers import archivos
    monkeypatch.setattr(archivos, 'MEDIA_DIR', tmp_path)
    assert client.post(B + '/archivos', content=b'abc').status_code == 401
    login(client)
    assert client.post(B + '/archivos', content=b'<svg></svg>').status_code == 422
    content = b'\x89PNG\r\n\x1a\n' + b'test'
    first = client.post(B + '/archivos', content=content)
    assert first.status_code == 201
    assert client.post(B + '/archivos', content=content).json() == first.json()
    assert len(list(tmp_path.iterdir())) == 1
    assert client.post(B + '/archivos', content=b'x' * (10 * 1024 * 1024 + 1)).status_code == 413


def test_body_without_length_is_limited(client, H):
    body = json.dumps({'titulo': 'Cuerpo grande', 'contenido': 'x' * 110000}).encode()
    request = client.build_request('POST', B + '/entradas', headers={**H, 'Content-Type': 'application/json'},
                                    content=(body[i:i+4096] for i in range(0, len(body), 4096)))
    assert 'content-length' not in request.headers
    assert client.send(request).status_code == 413


def test_unicode_names_and_urls(client, H):
    assert client.post(B + '/hobbies', headers=H, json={'nombre': 'MÚSICA'}).status_code == 201
    assert client.post(B + '/hobbies', headers=H, json={'nombre': 'mu\u0301sica'}).status_code == 409
    for url in ['https://', 'https://no es valido', 'http://example.com']:
        assert client.post(B + '/contactos', headers=H, json={'nombre': 'Link', 'url': url}).status_code == 422


def test_personal_import_idempotent_and_preserves_edits(client, H):
    data = json.loads((Path(__file__).parents[1] / 'contenido_personal.json').read_text())
    generator = app.dependency_overrides[get_db]()
    db = next(generator)
    try:
        assert importar(db, data)
        first = db.scalar(select(Entrada).order_by(Entrada.id))
        first.contenido = 'Mi cambio posterior'; db.commit()
        assert not importar(db, data)
        assert db.get(Entrada, first.id).contenido == 'Mi cambio posterior'
    finally:
        generator.close()
    assert client.get(B + '/entradas', headers=H).json()['total'] == 4
    assert client.get(B + '/cursos').json()['total'] == 4
    assert client.get(B + '/aprendizajes').json()['total'] == 7
    assert len(client.get(B + '/hobbies/1').json()['fotos']) == 4
    assert client.get(B + '/contactos').json()['total'] == 5


def test_api_runs_without_frontend_directories(client):
    assert client.get('/health').json() == {'status': 'ok'}
    for path in ['/', '/admin/', '/compartido/api.js']:
        assert client.get(path).status_code == 404


def test_admin_origin_cors_and_session(client):
    origin = 'http://127.0.0.1:5501'
    preflight = client.options(B + '/sesion', headers={
        'Origin': origin, 'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'content-type',
    })
    assert preflight.status_code == 200
    assert preflight.headers['access-control-allow-origin'] == origin
    assert preflight.headers['access-control-allow-credentials'] == 'true'
    response = client.post(B + '/sesion', json={'clave': 'clave-de-prueba'}, headers={'Origin': origin})
    assert response.status_code == 200
    created = client.post(B + '/entradas', json={'titulo': 'Desde el panel separado'}, headers={'Origin': origin})
    assert created.status_code == 201
    assert created.headers['access-control-allow-origin'] == origin
    assert client.get(B + '/resumen', headers={'Origin': origin}).status_code == 200
    assert client.delete(B + '/sesion', headers={'Origin': origin}).status_code == 204
