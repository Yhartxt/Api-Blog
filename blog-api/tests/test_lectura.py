B = "/api/v1"


def nueva(client, H, **kw):
    cuerpo = {"titulo": "Entrada de prueba", "contenido": "texto", "estado": "publicada", **kw}
    r = client.post(f"{B}/entradas", json=cuerpo, headers=H)
    assert r.status_code == 201, r.text
    return r.json()


def test_lista_vacia_con_forma_paginada(client):
    r = client.get(f"{B}/entradas")
    assert r.status_code == 200
    assert r.json() == {"datos": [], "pagina": 1, "limite": 10, "total": 0}


def test_visitante_solo_ve_publicadas_admin_ve_todas(client, H):
    nueva(client, H, titulo="pública")
    nueva(client, H, titulo="borrador", estado="borrador")
    assert [e["titulo"] for e in client.get(f"{B}/entradas").json()["datos"]] == ["pública"]
    assert client.get(f"{B}/entradas", headers=H).json()["total"] == 2


def test_estado_distinto_de_publicada_sin_clave_401(client, H):
    assert client.get(f"{B}/entradas?estado=borrador").status_code == 401
    assert client.get(f"{B}/entradas?estado=publicada").status_code == 200
    nueva(client, H, titulo="borrador", estado="borrador")
    r = client.get(f"{B}/entradas?estado=borrador", headers=H)
    assert r.status_code == 200 and r.json()["total"] == 1


def test_clave_mala_en_get_es_visitante(client, H):
    nueva(client, H, titulo="borrador", estado="borrador")
    r = client.get(f"{B}/entradas", headers={"Authorization": "Bearer mala"})
    assert r.status_code == 200 and r.json()["total"] == 0


def test_entrada_no_publicada_da_404_a_visitante_y_200_a_admin(client, H):
    i = nueva(client, H, estado="borrador", contenido=None)["id"]
    assert client.get(f"{B}/entradas/{i}").status_code == 404
    r = client.get(f"{B}/entradas/{i}", headers=H)
    assert r.status_code == 200 and r.json()["contenido"] is None


def test_parametros_invalidos_400(client):
    for q in ("pagina=0", "limite=0", "limite=51", "pagina=abc", "estado=hola"):
        r = client.get(f"{B}/entradas?{q}")
        assert r.status_code == 400, q
        assert set(r.json()) == {"error", "codigo"}
    assert client.get(f"{B}/entradas/abc").status_code == 400
    assert client.get(f"{B}/cursos?limite=51").status_code == 400


def test_pagina_fuera_de_rango_200_vacia(client, H):
    nueva(client, H)
    r = client.get(f"{B}/entradas?pagina=9")
    assert r.status_code == 200 and r.json()["datos"] == [] and r.json()["total"] == 1


def test_orden_fecha_desc_luego_id_desc(client, H):
    a = nueva(client, H, titulo="aaa", fecha="2026-01-01")["id"]
    b = nueva(client, H, titulo="bbb", fecha="2026-03-01")["id"]
    c = nueva(client, H, titulo="ccc", fecha="2026-03-01")["id"]
    assert [e["id"] for e in client.get(f"{B}/entradas").json()["datos"]] == [c, b, a]


def test_busqueda_categoria_y_comodines(client, H):
    nueva(client, H, titulo="Aprendiendo Kotlin", categoria="Kotlin")
    nueva(client, H, titulo="Receta", contenido="100% casera", categoria="Cocina")
    assert client.get(f"{B}/entradas?busqueda=kotlin").json()["total"] == 1
    assert client.get(f"{B}/entradas?categoria=Cocina").json()["total"] == 1
    assert client.get(f"{B}/entradas?categoria=cocina").json()["total"] == 0   # exacta
    assert client.get(f"{B}/entradas?busqueda=%25").json()["total"] == 1       # % literal, no comodín


def test_ruta_desconocida_y_metodo_no_permitido_con_formato_unico(client):
    r = client.get(f"{B}/nada")
    assert r.status_code == 404 and r.json()["codigo"] == 404
    r = client.put(f"{B}/entradas")
    assert r.status_code == 405 and set(r.json()) == {"error", "codigo"}


def test_catalogos_son_publicos_y_hobby_trae_fotos(client, H):
    h = client.post(f"{B}/hobbies", json={"nombre": "Fotografía"}, headers=H).json()["id"]
    client.post(f"{B}/hobbies/{h}/fotos", json={"url": "images/a.jpg", "alt": "Atardecer"}, headers=H)
    client.post(f"{B}/cursos", json={"titulo": "C", "emisor": "AWS", "fecha": "2026-08",
                                     "imagenUrl": "images/m.png"}, headers=H)
    r = client.get(f"{B}/hobbies/{h}")
    assert r.status_code == 200
    assert r.json()["fotos"] == [{"id": 1, "hobbyId": h, "url": "images/a.jpg", "alt": "Atardecer"}]
    assert client.get(f"{B}/cursos/1").json()["imagenUrl"] == "images/m.png"
    for ruta in ("aprendizajes", "contactos", "hobbies", "cursos"):
        assert client.get(f"{B}/{ruta}").status_code == 200
    assert client.get(f"{B}/cursos/999").status_code == 404
