def test_salud(client):
    assert client.get("/salud").json["estado"] == "ok"


def test_sin_sesion_va_al_ingreso(client):
    r = client.get("/")
    assert r.status_code == 302 and "/ingreso" in r.headers["Location"]


def test_correo_desconocido_no_entra(client):
    assert client.post("/ingreso", data={"correo": "nadie@ejemplo.com"}).status_code == 403


def test_inicio_muestra_solo_sus_areas(entrar):
    c = entrar("pablo.nunez")
    html = c.get("/").get_data(as_text=True)
    assert "Bóveda" not in html


def test_registro_solo_tecnologia(entrar, client):
    entrar("pablo.nunez")
    assert client.get("/registro").status_code == 403
    entrar("tomas.ibanez")
    assert client.get("/registro").status_code == 200


def test_registro_no_se_borra(app):
    import sqlite3, pytest
    from app import db
    with app.app_context():
        with db.conectar() as conn:
            db.registrar(conn, "prueba", "crear", "algo")
        with pytest.raises(sqlite3.IntegrityError):
            with db.conectar() as conn:
                conn.execute("DELETE FROM registro_cambios")
