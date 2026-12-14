"""Pruebas del área de Compras (datos inventados, base nueva en cada prueba)."""
from datetime import date, timedelta

import pytest

from app import db
from areas.compras.rutas import cop, leer_entero, nivel_por_monto

MANANA = (date.today() + timedelta(days=10)).isoformat()


def uno(app, sql, params=()):
    with app.app_context():
        return db.uno(sql, params)


def crear(client, **cambios):
    datos = {"descripcion": "Marcadores borrables", "cantidad": "10", "monto_estimado": "1.500.000",
             "fecha_necesaria": MANANA, "area_solicitante": "Primaria", "centro_costo": "CC-21"}
    datos.update(cambios)
    return client.post("/compras/nuevo", data=datos)


def ultimo_req(app):
    return uno(app, "SELECT * FROM compras_requerimientos ORDER BY id DESC LIMIT 1")


# ---------- reglas puras ----------

@pytest.mark.parametrize("monto,nivel", [(1, "N1"), (999_999, "N1"), (1_000_000, "N2"),
                                         (4_999_999, "N2"), (5_000_000, "N3"), (18_500_000, "N3")])
def test_nivel_por_monto(monto, nivel):
    assert nivel_por_monto(monto) == nivel


def test_formato_cop_y_lectura():
    assert cop(1440000) == "$1.440.000"
    assert cop(0) == "$0"
    assert leer_entero("$ 1.200.000") == 1200000
    assert leer_entero("abc") is None and leer_entero("0") is None


# ---------- datos y permisos ----------

def test_datos_sembrados(app):
    assert uno(app, "SELECT COUNT(*) AS n FROM compras_requerimientos")["n"] == 20
    assert uno(app, "SELECT COUNT(*) AS n FROM compras_ordenes")["n"] == 10
    assert uno(app, "SELECT COUNT(*) AS n FROM compras_proveedores WHERE nit LIKE '900000%'")["n"] == 8
    # cada requerimiento tiene historial
    sin = uno(app, "SELECT COUNT(*) AS n FROM compras_requerimientos r WHERE NOT EXISTS"
                   " (SELECT 1 FROM compras_historial h WHERE h.requerimiento_id = r.id)")
    assert sin["n"] == 0


def test_sin_permiso_no_entra(entrar):
    c = entrar("diego.salas")  # comunicaciones, sin nivel en compras
    assert c.get("/compras/").status_code == 403
    assert c.get("/compras/proveedores").status_code == 403


def test_tablero_con_cifras(entrar):
    html = entrar("pablo.nunez").get("/compras/").get_data(as_text=True)
    for texto in ("Requerimientos abiertos", "Por aprobar", "Órdenes en curso", "REQ-0001", "Colegio de Prueba"):
        assert texto in html


def test_tablero_filtra_por_estado(entrar):
    c = entrar("rosa.villamil")
    html = c.get("/compras/?estado=Rechazado").get_data(as_text=True)
    assert "Microscopios para laboratorio" in html
    assert "Balones de fútbol" not in html


def test_detalle_y_404(entrar):
    c = entrar("lucia.herrera")
    html = c.get("/compras/requerimientos/1").get_data(as_text=True)
    assert "Historial de estados" in html and "Tiempo en la etapa" in html and "$1.300.000" in html
    assert "Aprobar nivel" not in html  # solo ve
    assert c.get("/compras/requerimientos/9999").status_code == 404


def test_ordenes_y_proveedores(entrar):
    c = entrar("pablo.nunez")
    html = c.get("/compras/ordenes").get_data(as_text=True)
    assert "OC-0001" in html and "Cruza" in html
    html = c.get("/compras/proveedores").get_data(as_text=True)
    assert "900000101" in html and "Bloqueado" in html


# ---------- nuevo requerimiento ----------

def test_cualquiera_con_ve_solicita(app, entrar):
    c = entrar("pablo.nunez")
    r = crear(c)
    assert r.status_code == 302
    req = ultimo_req(app)
    assert (req["estado"], req["nivel"], req["monto_estimado"], req["solicitante"]) == \
        ("Por aprobar", "N2", 1500000, "Pablo Núñez")
    h = uno(app, "SELECT * FROM compras_historial WHERE requerimiento_id = ?", (req["id"],))
    assert h["estado"] == "Por aprobar"
    reg = uno(app, "SELECT * FROM registro_cambios WHERE area = 'compras' ORDER BY id DESC LIMIT 1")
    assert reg["accion"] == "crear requerimiento" and reg["correo"] == "pablo.nunez@prueba-colegio.test"


def test_nuevo_valida_datos(app, entrar):
    c = entrar("pablo.nunez")
    r = crear(c, descripcion="", monto_estimado="mucho", fecha_necesaria="2000-01-01")
    assert r.status_code == 400
    html = r.get_data(as_text=True)
    assert "monto estimado" in html and "pasado" in html
    assert uno(app, "SELECT COUNT(*) AS n FROM compras_requerimientos")["n"] == 20


# ---------- aprobación ----------

def test_aprobar_requiere_nivel_aprueba(app, entrar):
    c = entrar("camilo.restrepo")  # edita
    assert c.post("/compras/requerimientos/14/aprobar").status_code == 403
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 14")["estado"] == "Por aprobar"


def test_aprobar(app, entrar):
    c = entrar("carolina.mejia")
    assert c.post("/compras/requerimientos/14/aprobar").status_code == 302
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 14")["estado"] == "Aprobado"
    h = uno(app, "SELECT * FROM compras_historial WHERE requerimiento_id = 14 ORDER BY id DESC LIMIT 1")
    assert h["estado"] == "Aprobado" and h["quien"] == "Carolina Mejía"


def test_tecnologia_aprueba(app, entrar):
    entrar("tomas.ibanez").post("/compras/requerimientos/15/aprobar")
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 15")["estado"] == "Aprobado"


def test_no_aprueba_lo_propio(app, entrar):
    c = entrar("carolina.mejia")
    crear(c)
    req = ultimo_req(app)
    c.post(f"/compras/requerimientos/{req['id']}/aprobar")
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = ?", (req["id"],))["estado"] == "Por aprobar"


def test_rechazo_exige_motivo(app, entrar):
    c = entrar("carolina.mejia")
    c.post("/compras/requerimientos/16/rechazar", data={"motivo": ""})
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 16")["estado"] == "Por aprobar"
    c.post("/compras/requerimientos/16/rechazar", data={"motivo": "Hay tóner en almacén"})
    req = uno(app, "SELECT * FROM compras_requerimientos WHERE id = 16")
    assert req["estado"] == "Rechazado" and req["motivo"] == "Hay tóner en almacén"


# ---------- orden, recepción y factura ----------

def emitir(c, req_id=11, nit="900000106", unitario="620.000"):
    return c.post(f"/compras/requerimientos/{req_id}/orden",
                  data={"nit_proveedor": nit, "valor_unitario": unitario, "fecha_prometida": MANANA})


def test_emitir_orden_requiere_edita(app, entrar):
    assert emitir(entrar("pablo.nunez")).status_code == 403
    assert uno(app, "SELECT COUNT(*) AS n FROM compras_ordenes")["n"] == 10


def test_no_emite_a_proveedor_bloqueado(app, entrar):
    emitir(entrar("camilo.restrepo"), nit="900000108")
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 11")["estado"] == "Aprobado"


def test_flujo_completo_cruza(app, entrar):
    c = entrar("camilo.restrepo")
    assert emitir(c).status_code == 302
    orden = uno(app, "SELECT * FROM compras_ordenes WHERE requerimiento_id = 11")
    assert orden["total"] == 4 * 620000 and orden["estado"] == "Enviada"
    c.post("/compras/requerimientos/11/recepcion", data={"cantidad_recibida": "3"})
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 11")["estado"] == "Recibido parcial"
    c.post("/compras/requerimientos/11/recepcion", data={"cantidad_recibida": "1"})
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 11")["estado"] == "Recibido"
    c.post("/compras/requerimientos/11/factura", data={"factura": "fe-555", "valor_factura": "2.480.000"})
    orden = uno(app, "SELECT * FROM compras_ordenes WHERE requerimiento_id = 11")
    assert (orden["factura"], orden["resultado_cruce"], orden["estado"]) == ("FE-555", "Cruza", "Facturada")
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 11")["estado"] == "Facturado"
    estados = [r["estado"] for r in db_todos(app, "SELECT estado FROM compras_historial WHERE requerimiento_id = 11 ORDER BY id")]
    assert estados == ["Por aprobar", "Aprobado", "Orden emitida", "Recibido parcial", "Recibido", "Facturado"]
    html = c.get("/compras/requerimientos/11").get_data(as_text=True)
    assert "OC-0011" in html and "Cruza" in html


def test_factura_que_no_cruza(app, entrar):
    c = entrar("camilo.restrepo")
    c.post("/compras/requerimientos/5/factura", data={"factura": "FE-1", "valor_factura": "900000"})
    orden = uno(app, "SELECT * FROM compras_ordenes WHERE requerimiento_id = 5")
    assert orden["resultado_cruce"] == "No cruza" and orden["estado"] == "Con novedad"
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 5")["estado"] == "Factura con novedad"


def test_no_recibe_mas_de_lo_pedido(app, entrar):
    c = entrar("camilo.restrepo")
    c.post("/compras/requerimientos/7/recepcion", data={"cantidad_recibida": "99"})
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 7")["estado"] == "Orden emitida"


def test_anular_con_motivo(app, entrar):
    c = entrar("camilo.restrepo")
    c.post("/compras/requerimientos/12/anular", data={"motivo": "Se pidió por otro canal"})
    assert uno(app, "SELECT estado FROM compras_requerimientos WHERE id = 12")["estado"] == "Anulado"


def db_todos(app, sql, params=()):
    with app.app_context():
        return db.todos(sql, params)
