"""Pruebas del área de Comunicaciones (datos inventados)."""
from app import db


def _estado(app, pieza_id):
    with app.app_context():
        return db.uno("SELECT estado FROM comunicaciones_piezas WHERE id = ?", (pieza_id,))["estado"]


def _pieza_en(app, estado):
    with app.app_context():
        return db.uno("SELECT id FROM comunicaciones_piezas WHERE estado = ? ORDER BY id", (estado,))["id"]


def test_siembra(app):
    with app.app_context():
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_piezas")[0] == 15
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_plantillas")[0] == 6
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_preguntas")[0] == 8
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_metricas")[0] == 20
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_historial")[0] >= 15


def test_sin_permiso_no_entra(entrar, client):
    entrar("pablo.nunez")
    assert client.get("/comunicaciones/").status_code == 403


def test_pantallas_de_consulta(entrar, client):
    entrar("rosa.villamil")
    for ruta in ["/comunicaciones/", "/comunicaciones/piezas", "/comunicaciones/piezas?estado=en_revision",
                 "/comunicaciones/piezas/1", "/comunicaciones/plantillas", "/comunicaciones/plantillas/PL-01",
                 "/comunicaciones/preguntas", "/comunicaciones/metricas", "/comunicaciones/metricas?red=Instagram"]:
        r = client.get(ruta)
        assert r.status_code == 200, ruta
    html = client.get("/comunicaciones/").get_data(as_text=True)
    assert "Piezas en producción" in html and "Alcance total en redes" in html


def test_tablero_cuenta_alcance(entrar, client, app):
    entrar("daniela.rueda")
    with app.app_context():
        total = db.uno("SELECT SUM(alcance) FROM comunicaciones_metricas")[0]
    html = client.get("/comunicaciones/").get_data(as_text=True)
    assert f"{total:,}".replace(",", ".") in html


def test_quien_ve_no_crea_ni_cambia(entrar, client, app):
    entrar("rosa.villamil")
    assert client.get("/comunicaciones/piezas/nueva").status_code == 403
    pid = _pieza_en(app, "solicitada")
    assert client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "en_produccion"}).status_code == 403
    assert _estado(app, pid) == "solicitada"


def test_crear_solicitud_deja_historial_y_registro(entrar, client, app):
    entrar("diego.salas")
    r = client.post("/comunicaciones/piezas/nueva", data={
        "titulo": "Feria del libro", "tipo": "grafica", "fecha_evento": "2027-04-20",
        "publico": "Familias de Primaria", "idiomas": ["es", "en"], "canal": "Carteleras", "descripcion": "Afiche",
    })
    assert r.status_code == 302
    with app.app_context():
        p = db.uno("SELECT * FROM comunicaciones_piezas WHERE titulo = 'Feria del libro'")
        assert p["estado"] == "solicitada" and p["idiomas"] == "es,en" and p["solicitante"] == "Diego Salas"
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_historial WHERE pieza_id = ?", (p["id"],))[0] == 1
        assert db.uno("SELECT COUNT(*) FROM registro_cambios WHERE area = 'comunicaciones' AND accion = 'crear pieza'")[0] == 1
    assert "Feria del libro" in client.get(r.headers["Location"]).get_data(as_text=True)


def test_solicitud_incompleta_no_se_guarda(entrar, client, app):
    entrar("diana.paredes")
    r = client.post("/comunicaciones/piezas/nueva", data={"titulo": "", "tipo": "otro", "publico": "", "canal": ""})
    assert r.status_code == 200
    assert "Escribe un título" in r.get_data(as_text=True)
    with app.app_context():
        assert db.uno("SELECT COUNT(*) FROM comunicaciones_piezas")[0] == 15


def test_flujo_completo(entrar, client, app):
    pid = _pieza_en(app, "solicitada")
    entrar("diego.salas")
    for estado in ["en_produccion", "en_revision"]:
        assert client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": estado}).status_code == 302
        assert _estado(app, pid) == estado
    # Quien edita no puede aprobar.
    assert client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "aprobada"}).status_code == 403
    assert _estado(app, pid) == "en_revision"
    entrar("daniela.rueda")
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "aprobada"})
    assert _estado(app, pid) == "aprobada"
    entrar("diana.paredes")
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "publicada"})
    assert _estado(app, pid) == "publicada"
    with app.app_context():
        assert db.uno("SELECT fecha_publicacion FROM comunicaciones_piezas WHERE id = ?", (pid,))[0]
        cambios = db.todos("SELECT estado_nuevo FROM comunicaciones_historial WHERE pieza_id = ? ORDER BY id", (pid,))
        assert [c[0] for c in cambios][-4:] == ["en_produccion", "en_revision", "aprobada", "publicada"]
        assert db.uno("SELECT COUNT(*) FROM registro_cambios WHERE accion = 'cambiar estado'")[0] == 4


def test_tecnologia_puede_aprobar(entrar, client, app):
    pid = _pieza_en(app, "en_revision")
    entrar("tomas.ibanez")
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "aprobada"})
    assert _estado(app, pid) == "aprobada"


def test_no_se_salta_pasos(entrar, client, app):
    pid = _pieza_en(app, "solicitada")
    entrar("daniela.rueda")
    r = client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "publicada"}, follow_redirects=True)
    assert "no puede pasar" in r.get_data(as_text=True)
    assert _estado(app, pid) == "solicitada"


def test_devolver_exige_comentario(entrar, client, app):
    pid = _pieza_en(app, "en_revision")
    entrar("daniela.rueda")
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "devuelta"})
    assert _estado(app, pid) == "en_revision"
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "devuelta", "comentario": "Ajustar el logo"})
    assert _estado(app, pid) == "devuelta"
    html = client.get(f"/comunicaciones/piezas/{pid}").get_data(as_text=True)
    assert "Ajustar el logo" in html
    # Una pieza devuelta vuelve a producción.
    entrar("diego.salas")
    client.post(f"/comunicaciones/piezas/{pid}/estado", data={"estado": "en_produccion"})
    assert _estado(app, pid) == "en_produccion"


def test_pieza_inexistente(entrar, client):
    entrar("daniela.rueda")
    assert client.get("/comunicaciones/piezas/9999").status_code == 404
    assert client.get("/comunicaciones/plantillas/NO-EXISTE").status_code == 404


def test_vista_previa_de_plantilla(entrar, client):
    entrar("rosa.villamil")
    r = client.get("/comunicaciones/plantillas/PL-01",
                   query_string={"previa": "1", "ruta": "7", "fecha": "15 de enero", "hora_estimada": "7:20",
                                 "motivo": "obras en la vía"})
    html = r.get_data(as_text=True)
    assert "Novedad en la ruta 7 · 15 de enero" in html
    assert "llegará aproximadamente a las 7:20 por obras en la vía" in html
    assert "listo para copiar" in html


def test_vista_previa_marca_faltantes_y_escapa(entrar, client):
    entrar("rosa.villamil")
    html = client.get("/comunicaciones/plantillas/PL-01",
                      query_string={"previa": "1", "ruta": "<script>x</script>"}).get_data(as_text=True)
    assert "[hora_estimada]" in html and "Faltan datos" in html
    assert "<script>x</script>" not in html


def test_preguntas_vencidas(entrar, client, app):
    from datetime import date
    entrar("rosa.villamil")
    with app.app_context():
        vencidas = db.uno("SELECT COUNT(*) FROM comunicaciones_preguntas WHERE proxima_revision < ?",
                          (date.today().isoformat(),))[0]
    html = client.get("/comunicaciones/preguntas").get_data(as_text=True)
    assert html.count('etiqueta rojo">Vencida') == vencidas

