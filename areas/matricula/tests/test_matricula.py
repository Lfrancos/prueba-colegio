"""Pruebas del área de Matrícula (datos inventados)."""
from app import db


def _estudiante(app, estado: str, cerrada: int = 0) -> dict:
    """Busca un estudiante sembrado en el estado pedido usando las mismas reglas de la pantalla."""
    from areas.matricula import rutas
    with app.test_request_context():
        for r in rutas._cargar():
            if r["estado"] == estado and int(r["cerrada"]) == cerrada:
                return r
    raise AssertionError(f"No hay estudiante sembrado en estado {estado}")


def _registro(app, accion: str) -> list:
    with app.app_context():
        return db.todos("SELECT * FROM registro_cambios WHERE area = 'matricula' AND accion = ?", (accion,))


def test_datos_sembrados(app):
    with app.app_context():
        assert db.uno("SELECT COUNT(*) AS n FROM matricula_estudiantes")["n"] == 40
        assert db.uno("SELECT COUNT(DISTINCT familia) AS n FROM matricula_estudiantes")["n"] == 25
        tipos = {r["codigo"] for r in db.todos("SELECT codigo FROM matricula_tipos")}
        assert tipos == {"ANT", "NUE", "REI"}
        correos = {r["correo_responsable"] for r in db.todos("SELECT correo_responsable FROM matricula_estudiantes")}
        assert all(c.endswith("@ejemplo.com") for c in correos)


def test_sin_permiso_no_entra(entrar, client):
    entrar("carolina.mejia")
    assert client.get("/matricula/").status_code == 403
    assert client.get("/matricula/familias").status_code == 403


def test_tablero_muestra_cifras_y_filtra(entrar, client):
    entrar("rosa.villamil")
    html = client.get("/matricula/").get_data(as_text=True)
    assert "Matrícula 2027" in html
    assert "Bloqueados por un documento imprescindible" in html
    assert "Avance por grado" in html
    html = client.get("/matricula/?tipo=NUE&estado=bloqueada").get_data(as_text=True)
    assert "Bloqueada" in html
    assert "Antiguos</td>" not in html


def test_ficha_marca_imprescindibles_en_rojo(app, entrar, client):
    est = _estudiante(app, "bloqueada")
    entrar("rosa.villamil")
    html = client.get(f"/matricula/estudiante/{est['codigo']}").get_data(as_text=True)
    assert "Imprescindible · bloquea" in html
    assert "Todavía no se puede cerrar" in html
    assert "Aceptar</button>" not in html  # quien solo ve no revisa documentos
    assert client.get("/matricula/estudiante/EST-0000").status_code == 404


def test_ve_no_puede_aceptar(app, entrar, client):
    est = _estudiante(app, "bloqueada")
    doc = est["bloqueando"][0]["codigo"]
    entrar("rosa.villamil")
    r = client.post(f"/matricula/estudiante/{est['codigo']}/documento/{doc}", data={"accion": "aceptar"})
    assert r.status_code == 403


def test_edita_acepta_y_rechaza_con_motivo(app, entrar, client):
    est = _estudiante(app, "bloqueada")
    doc = est["bloqueando"][0]
    entrar("martin.quintero")
    url = f"/matricula/estudiante/{est['codigo']}/documento/{doc['codigo']}"

    r = client.post(url, data={"accion": "rechazar", "motivo": ""}, follow_redirects=True)
    assert "escribe el motivo" in r.get_data(as_text=True)
    assert not _registro(app, "rechazar_documento")

    client.post(url, data={"accion": "rechazar", "motivo": "Documento borroso"})
    with app.app_context():
        fila = db.uno("SELECT * FROM matricula_entregas WHERE estudiante = ? AND documento = ?",
                      (est["codigo"], doc["codigo"]))
    assert fila["estado"] == "rechazado" and fila["motivo"] == "Documento borroso"
    assert len(_registro(app, "rechazar_documento")) == 1

    client.post(url, data={"accion": "aceptar"})
    with app.app_context():
        fila = db.uno("SELECT * FROM matricula_entregas WHERE estudiante = ? AND documento = ?",
                      (est["codigo"], doc["codigo"]))
    assert fila["estado"] == "aceptado" and fila["motivo"] == ""
    assert len(_registro(app, "aceptar_documento")) == 1


def test_edita_no_puede_cerrar(app, entrar, client):
    est = _estudiante(app, "completa")
    entrar("martin.quintero")
    assert client.post(f"/matricula/estudiante/{est['codigo']}/cerrar").status_code == 403


def test_no_cierra_con_imprescindibles_pendientes(app, entrar, client):
    est = _estudiante(app, "bloqueada")
    entrar("mariana.lopez")
    r = client.post(f"/matricula/estudiante/{est['codigo']}/cerrar", follow_redirects=True)
    assert "No se puede cerrar la matrícula" in r.get_data(as_text=True)
    with app.app_context():
        assert db.uno("SELECT cerrada FROM matricula_estudiantes WHERE codigo = ?", (est["codigo"],))["cerrada"] == 0
    assert not _registro(app, "cerrar_matricula")


def test_aprueba_cierra_cuando_esta_completa(app, entrar, client):
    est = _estudiante(app, "completa")
    entrar("mariana.lopez")
    r = client.post(f"/matricula/estudiante/{est['codigo']}/cerrar", follow_redirects=True)
    assert "cerrada" in r.get_data(as_text=True)
    with app.app_context():
        fila = db.uno("SELECT * FROM matricula_estudiantes WHERE codigo = ?", (est["codigo"],))
    assert fila["cerrada"] == 1 and fila["cerrada_por"] == "mariana.lopez@prueba-colegio.test"
    assert len(_registro(app, "cerrar_matricula")) == 1
    # Cerrada, ya no se pueden cambiar sus documentos
    entrar("martin.quintero")
    doc = est["docs"][0]["codigo"]
    client.post(f"/matricula/estudiante/{est['codigo']}/documento/{doc}", data={"accion": "rechazar", "motivo": "x"})
    assert not _registro(app, "rechazar_documento")


def test_aceptar_lo_imprescindible_desbloquea_el_cierre(app, entrar, client):
    est = _estudiante(app, "bloqueada")
    entrar("tomas.ibanez")  # Tecnología aprueba en todo
    for d in est["bloqueando"]:
        client.post(f"/matricula/estudiante/{est['codigo']}/documento/{d['codigo']}", data={"accion": "aceptar"})
    html = client.get(f"/matricula/estudiante/{est['codigo']}").get_data(as_text=True)
    assert "Todavía no se puede cerrar" not in html
    assert "Cerrar matrícula</button>" in html


def test_familias_genera_recordatorio(entrar, client):
    entrar("rosa.villamil")
    html = client.get("/matricula/familias").get_data(as_text=True)
    assert "Qué le falta a cada familia" in html
    assert "Asunto: Matrícula 2027" in html
    assert "Colegio de Prueba" in html
    assert "@ejemplo.com" in html
    solo = client.get("/matricula/familias?solo=imprescindibles").get_data(as_text=True)
    assert "(imprescindible)" in solo


def test_solo_tres_tipos_de_matricula(app):
    with app.app_context():
        nombres = {r["nombre"] for r in db.todos("SELECT nombre FROM matricula_tipos")}
        tipos_docs = {r["tipo"] for r in db.todos("SELECT DISTINCT tipo FROM matricula_documentos")}
    assert nombres == {"Antiguos", "Nuevos", "Reintegro"}
    assert tipos_docs == {"ANT", "NUE", "REI"}
