from datetime import timedelta

from app.core.tiempo import hoy

B = "/api/v1"


def crear(client, H, **kw):
    return client.post(f"{B}/entradas", json={"titulo": "Entrada de prueba", **kw}, headers=H)


# ---- seguridad (RN-02)
def test_sin_clave_o_clave_mala_401(client):
    assert client.post(f"{B}/entradas", json={"titulo": "abc"}).status_code == 401
    assert client.delete(f"{B}/entradas/1").status_code == 401
    r = client.patch(f"{B}/cursos/1", json={"titulo": "x"}, headers={"Authorization": "Bearer mala"})
    assert r.status_code == 401 and r.json()["codigo"] == 401


# ---- POST entrada
def test_crear_borrador_sin_contenido(client, H):
    r = crear(client, H)
    assert r.status_code == 201
    d = r.json()
    assert d["estado"] == "borrador" and d["contenido"] is None
    assert d["categoria"] == "General" and d["fecha"] == hoy().isoformat()
    assert r.headers["Location"] == f"{B}/entradas/{d['id']}"


def test_reglas_de_creacion_422(client, H):
    assert crear(client, H, estado="publicada").status_code == 422                    # RN-05
    assert crear(client, H, estado="archivada", contenido="x").status_code == 422
    futura = (hoy() + timedelta(days=1)).isoformat()
    assert crear(client, H, fecha=futura).status_code == 422
    assert client.post(f"{B}/entradas", json={"titulo": "ab"}, headers=H).status_code == 422
    assert crear(client, H, categoria="x" * 21).status_code == 422
    assert crear(client, H, id=5).status_code == 422


def test_json_roto_400(client, H):
    r = client.post(f"{B}/entradas", content="{no es json",
                    headers={**H, "Content-Type": "application/json"})
    assert r.status_code == 400


def test_cuerpo_mayor_a_100kb_413(client, H):
    r = crear(client, H, contenido="x" * 120_000)
    assert r.status_code == 413 and r.json()["codigo"] == 413


# ---- PATCH entrada
def test_patch_vacio_con_id_o_inexistente(client, H):
    i = crear(client, H).json()["id"]
    assert client.patch(f"{B}/entradas/{i}", json={}, headers=H).status_code == 422
    assert client.patch(f"{B}/entradas/{i}", json={"id": 9}, headers=H).status_code == 422
    assert client.patch(f"{B}/entradas/9999", json={"titulo": "abc"}, headers=H).status_code == 404
    assert client.patch(f"{B}/entradas/abc", json={"titulo": "abc"}, headers=H).status_code == 400


def test_omitido_no_es_null(client, H):
    i = crear(client, H, contenido="hola", estado="publicada").json()["id"]
    # titulo omitido: se conserva
    r = client.patch(f"{B}/entradas/{i}", json={"categoria": "Nueva"}, headers=H)
    assert r.status_code == 200 and r.json()["titulo"] == "Entrada de prueba"
    # titulo null: 422;  contenido null en publicada: 422 (RN-05)
    assert client.patch(f"{B}/entradas/{i}", json={"titulo": None}, headers=H).status_code == 422
    assert client.patch(f"{B}/entradas/{i}", json={"contenido": None}, headers=H).status_code == 422


def test_transiciones(client, H):
    i = crear(client, H).json()["id"]
    assert client.patch(f"{B}/entradas/{i}", json={"estado": "archivada"}, headers=H).status_code == 409
    assert client.patch(f"{B}/entradas/{i}", json={"estado": "borrador"}, headers=H).status_code == 200  # igual: no es error
    assert client.patch(f"{B}/entradas/{i}", json={"estado": "publicada"}, headers=H).status_code == 422  # sin contenido


def test_publicar_asigna_fecha_de_hoy_y_acepta_contenido_en_el_mismo_patch(client, H):
    i = crear(client, H, fecha="2026-01-01").json()["id"]
    r = client.patch(f"{B}/entradas/{i}", json={"estado": "publicada", "contenido": "ya hay"}, headers=H)
    assert r.status_code == 200 and r.json()["fecha"] == hoy().isoformat()   # RN-06


def test_archivada_congelada_y_restaurable(client, H):
    i = crear(client, H, contenido="x", estado="publicada").json()["id"]
    assert client.patch(f"{B}/entradas/{i}", json={"estado": "archivada"}, headers=H).status_code == 200
    assert client.get(f"{B}/entradas/{i}").status_code == 404                  # el visitante ya no la ve
    assert client.patch(f"{B}/entradas/{i}", json={"titulo": "nuevo titulo"}, headers=H).status_code == 409
    assert client.patch(f"{B}/entradas/{i}", json={"estado": "borrador"}, headers=H).status_code == 409
    r = client.patch(f"{B}/entradas/{i}", json={"estado": "publicada"}, headers=H)
    assert r.status_code == 200 and client.get(f"{B}/entradas/{i}").status_code == 200


# ---- DELETE
def test_delete_en_cualquier_estado(client, H):
    i = crear(client, H).json()["id"]
    assert client.delete(f"{B}/entradas/{i}", headers=H).status_code == 204
    assert client.delete(f"{B}/entradas/{i}", headers=H).status_code == 404


def test_ids_no_se_reutilizan(client, H):
    a = crear(client, H).json()["id"]
    client.delete(f"{B}/entradas/{a}", headers=H)
    assert crear(client, H).json()["id"] > a


# ---- otros recursos
def test_curso_validaciones(client, H):
    base = {"titulo": "Curso", "emisor": "AWS"}
    for fecha in ("2026-13", "2026-8", "2999-01", "agosto"):
        assert client.post(f"{B}/cursos", json={**base, "fecha": fecha}, headers=H).status_code == 422
    r = client.post(f"{B}/cursos", json={**base, "fecha": "2026-08", "imagenUrl": "images/m.png"}, headers=H)
    assert r.status_code == 201 and r.json()["imagenUrl"] == "images/m.png"
    r = client.patch(f"{B}/cursos/1", json={"descripcion": "nueva"}, headers=H)
    assert r.status_code == 200 and r.json()["imagenUrl"] == "images/m.png"
    assert client.post(f"{B}/cursos", json={**base, "fecha": "2026-08", "imagen_url": "x"},
                       headers=H).status_code == 422                    # solo camelCase


def test_aprendizaje_etiquetas(client, H):
    base = {"titulo": "Kotlin", "descripcion": "algo"}
    assert client.post(f"{B}/aprendizajes", json={**base, "etiquetas": ["a", "A"]}, headers=H).status_code == 422
    assert client.post(f"{B}/aprendizajes", json={**base, "etiquetas": list("abcdef")}, headers=H).status_code == 422
    r = client.post(f"{B}/aprendizajes", json={**base, "etiquetas": ["Kotlin", "Android"]}, headers=H)
    assert r.status_code == 201 and r.json()["etiquetas"] == ["Kotlin", "Android"]


def test_contacto_https(client, H):
    assert client.post(f"{B}/contactos", json={"nombre": "GH", "url": "http://x.com/a"}, headers=H).status_code == 422
    assert client.post(f"{B}/contactos", json={"nombre": "GH", "url": "https://github.com/u"}, headers=H).status_code == 201


def test_hobby_duplicado_409_sin_distinguir_mayusculas(client, H):
    assert client.post(f"{B}/hobbies", json={"nombre": "Fotografía"}, headers=H).status_code == 201
    assert client.post(f"{B}/hobbies", json={"nombre": "fotografía"}, headers=H).status_code == 409
    j = client.post(f"{B}/hobbies", json={"nombre": "Música"}, headers=H).json()["id"]
    assert client.patch(f"{B}/hobbies/{j}", json={"nombre": "FOTOGRAFÍA"}, headers=H).status_code == 409
    assert client.patch(f"{B}/hobbies/{j}", json={"nombre": "MÚSICA"}, headers=H).status_code == 200  # él mismo


def test_fotos_hobbyid_inmutable_y_cascada(client, H):
    hid = client.post(f"{B}/hobbies", json={"nombre": "Fotografía"}, headers=H).json()["id"]
    assert client.post(f"{B}/hobbies/9999/fotos", json={"url": "x", "alt": "y"}, headers=H).status_code == 404
    assert client.post(f"{B}/hobbies/{hid}/fotos", json={"url": "x", "alt": "y", "hobbyId": hid},
                       headers=H).status_code == 422
    f = client.post(f"{B}/hobbies/{hid}/fotos", json={"url": "images/a.jpg", "alt": "Atardecer"}, headers=H)
    assert f.status_code == 201 and f.json()["hobbyId"] == hid
    fid = f.json()["id"]
    assert client.patch(f"{B}/fotos/{fid}", json={"hobbyId": 2}, headers=H).status_code == 422   # RN-08
    assert client.patch(f"{B}/fotos/{fid}", json={"alt": "Otro"}, headers=H).json()["alt"] == "Otro"
    assert client.delete(f"{B}/hobbies/{hid}", headers=H).status_code == 204
    assert client.delete(f"{B}/fotos/{fid}", headers=H).status_code == 404                        # RN-07 cascada
