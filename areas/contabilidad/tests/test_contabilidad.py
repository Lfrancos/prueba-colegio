"""Pruebas de la conciliación bancaria: reglas de cruce (dinero), permisos y flujo completo."""
import csv
import io

import pytest

from app import db
from areas.contabilidad import logica
from areas.contabilidad.rutas import estado_periodo


# ---------- reglas de cruce (sin base de datos) ----------

def E(id, fecha, valor, ref="", desc="MOV"):
    return {"id": id, "fecha": f"2026-11-{fecha:02d}", "valor": valor, "referencia": ref, "descripcion": desc}


def L(id, fecha, valor, ref="", comp="RC"):
    return {"id": id, "fecha": f"2026-11-{fecha:02d}", "valor": valor, "referencia": ref, "comprobante": comp}


def test_referencia_exacta_y_mismo_valor_cruza():
    assert logica.cruzar([E(1, 2, 2850000, "F1001-2611")], [L(10, 20, 2850000, "F1001-2611")]) == [(1, 10, "referencia")]


def test_referencia_ignora_mayusculas_y_espacios():
    assert logica.cruzar([E(1, 2, 100, " f1001-2611 ")], [L(10, 2, 100, "F1001-2611")]) == [(1, 10, "referencia")]


def test_misma_referencia_distinto_valor_no_cruza():
    assert logica.cruzar([E(1, 2, 2850000, "F1001-2611")], [L(10, 2, 2580000, "F1001-2611")]) == []


def test_mismo_valor_con_signo_contrario_no_cruza():
    assert logica.cruzar([E(1, 2, -500000, "X1")], [L(10, 2, 500000, "X1")]) == []


def test_valor_y_fecha_dentro_de_tres_dias_cruza():
    assert logica.cruzar([E(1, 10, 1425000)], [L(10, 13, 1425000, "F1037-2611")]) == [(1, 10, "valor_fecha")]
    assert logica.cruzar([E(1, 13, 1425000)], [L(10, 10, 1425000)]) == [(1, 10, "valor_fecha")]


def test_valor_y_fecha_a_cuatro_dias_no_cruza():
    assert logica.cruzar([E(1, 10, 1425000)], [L(10, 14, 1425000)]) == []


def test_valor_y_fecha_ambiguo_queda_para_revision():
    # Dos movimientos de libros del mismo valor dentro de la ventana: no se cruza a la fuerza.
    assert logica.cruzar([E(1, 10, 980000)], [L(10, 9, 980000), L(11, 11, 980000)]) == []
    # Y al revés: dos líneas del banco para un solo movimiento de libros.
    assert logica.cruzar([E(1, 9, 980000), E(2, 11, 980000)], [L(10, 10, 980000)]) == []


def test_referencia_gana_antes_que_valor_y_fecha():
    ext = [E(1, 10, 500000, "CE-0450"), E(2, 10, 500000)]
    lib = [L(10, 10, 500000, "CE-0450"), L(11, 11, 500000, "CE-0999")]
    assert sorted(logica.cruzar(ext, lib)) == [(1, 10, "referencia"), (2, 11, "valor_fecha")]


def test_cada_linea_entra_en_un_solo_cruce():
    ext = [E(1, 5, 300, "R1"), E(2, 5, 300, "R1")]
    lib = [L(10, 5, 300, "R1")]
    parejas = logica.cruzar(ext, lib)
    assert len(parejas) == 1
    assert len({p[0] for p in parejas}) == len({p[1] for p in parejas}) == 1


def test_cuadre_explica_la_diferencia():
    # Banco = libros + lo del banco sin libros − lo de libros sin banco.
    pb = [{"valor": -35700}, {"valor": 1900000}]
    pl = [{"valor": -4200000}]
    cq = logica.cuadre(saldo_banco=10_000_000 - 35700 + 1900000 + 4200000, saldo_libro=10_000_000,
                       pendientes_banco=pb, pendientes_libro=pl)
    assert cq["explicada"] == 1900000 - 35700 + 4200000
    assert cq["sin_explicar"] == 0
    cq2 = logica.cuadre(saldo_banco=10_000_001, saldo_libro=10_000_000, pendientes_banco=[], pendientes_libro=[])
    assert cq2["sin_explicar"] == 1


def test_clasificacion_de_partidas():
    assert logica.clasificar_banco("GMF 4X1000 NOV", -840052) == "GMF 4x1000 sin registrar"
    assert logica.clasificar_banco("COMISION MANEJO CUENTA", -35700) == "Comisión bancaria sin registrar"
    assert logica.clasificar_banco("CONSIGNACION NO IDENTIFICADA", 1900000) == "Consignación sin identificar"
    assert logica.clasificar_libro("CH", -4200000) == "Cheque en tránsito"


def test_formato_cop():
    assert logica.cop(1234567) == "$ 1.234.567"
    assert logica.cop(-35700) == "-$ 35.700"
    assert logica.cop(0) == "$ 0"


# ---------- datos sembrados ----------

def _estado(app):
    with app.app_context():
        with db.conectar() as conn:
            pid = conn.execute("SELECT id FROM contabilidad_periodos WHERE clave = '2026-11'").fetchone()["id"]
            return pid, estado_periodo(conn, pid)


def test_datos_sembrados_son_coherentes(app):
    pid, est = _estado(app)
    p = est["periodo"]
    assert len(est["extracto"]) == 61 and len(est["libro"]) == 59
    assert p["saldo_inicial_banco"] + sum(e["valor"] for e in est["extracto"]) == p["saldo_final_banco"]
    assert p["saldo_inicial_libro"] + sum(m["valor"] for m in est["libro"]) == p["saldo_final_libro"]
    assert est["extracto"][-1]["saldo"] is not None
    assert est["cruces"] == []


def test_cruce_automatico_sobre_noviembre(app):
    _, est = _estado(app)
    parejas = logica.cruzar(est["extracto"], est["libro"])
    reglas = [r for *_, r in parejas]
    assert reglas.count("referencia") == 51
    assert reglas.count("valor_fecha") == 5
    ext = {e["id"]: e for e in est["extracto"]}
    lib = {m["id"]: m for m in est["libro"]}
    assert all(ext[a]["valor"] == lib[b]["valor"] for a, b, _ in parejas)


# ---------- pantallas y permisos ----------

def test_ve_puede_mirar_pero_no_cruzar(app, entrar):
    pid, _ = _estado(app)
    c = entrar("rosa.villamil")
    html = c.get("/contabilidad/").get_data(as_text=True)
    assert "Noviembre 2026" in html and "Corriente ****0001" in html
    html = c.get(f"/contabilidad/periodos/{pid}").get_data(as_text=True)
    assert "Cruzar automáticamente" not in html
    assert c.post(f"/contabilidad/periodos/{pid}/cruzar").status_code == 403
    assert c.post(f"/contabilidad/periodos/{pid}/cruce-manual", data={"extracto_id": 1, "libro_id": 1}).status_code == 403
    assert c.post(f"/contabilidad/periodos/{pid}/cerrar").status_code == 403
    assert c.get(f"/contabilidad/periodos/{pid}/pendientes").status_code == 200


def test_sin_permiso_no_entra(entrar):
    c = entrar("pablo.nunez")
    assert c.get("/contabilidad/").status_code == 403


def test_flujo_completo_cruce_manual_deshacer_cierre_y_csv(app, entrar):
    pid, _ = _estado(app)
    c = entrar("luis.cardenas")
    r = c.post(f"/contabilidad/periodos/{pid}/cruzar", follow_redirects=True)
    assert "Se cruzaron 56 partidas: 51 por referencia y 5 por valor y fecha." in r.get_data(as_text=True)
    _, est = _estado(app)
    assert len(est["pend_banco"]) == 5 and len(est["pend_libro"]) == 3
    tipos_banco = sorted(e["tipo"] for e in est["pend_banco"])
    assert tipos_banco.count("Comisión bancaria sin registrar") == 2
    assert "GMF 4x1000 sin registrar" in tipos_banco and "Consignación sin identificar" in tipos_banco
    assert sum(1 for m in est["pend_libro"] if m["tipo"] == "Cheque en tránsito") == 2
    assert est["cuadre"]["sin_explicar"] == 0

    # Volver a cruzar no duplica nada.
    r = c.post(f"/contabilidad/periodos/{pid}/cruzar", follow_redirects=True)
    assert "No hay partidas nuevas" in r.get_data(as_text=True)

    # Cruce manual: la transferencia de 3.570.000 a 6 días del comprobante.
    e = next(x for x in est["pend_banco"] if x["valor"] == -3570000)
    m = next(x for x in est["pend_libro"] if x["valor"] == -3570000)
    cheque = next(x for x in est["pend_libro"] if x["valor"] == -4200000)
    r = c.post(f"/contabilidad/periodos/{pid}/cruce-manual", data={"extracto_id": e["id"], "libro_id": cheque["id"]},
               follow_redirects=True)
    assert "No se cruzaron" in r.get_data(as_text=True)
    r = c.post(f"/contabilidad/periodos/{pid}/cruce-manual", data={"extracto_id": e["id"], "libro_id": m["id"]},
               follow_redirects=True)
    assert "Cruce manual guardado por -$ 3.570.000" in r.get_data(as_text=True)
    _, est = _estado(app)
    assert est["por_regla"]["manual"] == 1 and len(est["pend_libro"]) == 2

    # Deshacer y rehacer.
    manual = next(x for x in est["cruces"] if x["regla"] == "manual")
    c.post(f"/contabilidad/cruces/{manual['id']}/deshacer")
    _, est = _estado(app)
    assert est["por_regla"]["manual"] == 0 and len(est["pend_libro"]) == 3
    c.post(f"/contabilidad/periodos/{pid}/cruce-manual", data={"extracto_id": e["id"], "libro_id": m["id"]})

    # Quien edita no cierra.
    assert c.post(f"/contabilidad/periodos/{pid}/cerrar").status_code == 403

    # CSV de partidas conciliatorias.
    r = c.get(f"/contabilidad/periodos/{pid}/partidas.csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    filas = list(csv.reader(io.StringIO(r.get_data(as_text=True).lstrip("﻿")), delimiter=";"))
    partidas = [f for f in filas[1:] if f and f[0] == "2026-11"]
    assert len(partidas) == 4 + 2
    assert ["cuadre", "sin_explicar", "0"] in filas

    # La contadora cierra.
    c = entrar("lucia.herrera")
    r = c.post(f"/contabilidad/periodos/{pid}/cerrar", follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "Conciliación cerrada" in html and "Lucía Herrera" in html
    _, est = _estado(app)
    assert est["periodo"]["estado"] == "cerrado" and "57 cruces" in est["periodo"]["resumen_cierre"]

    # Cerrado = solo lectura.
    c = entrar("luis.cardenas")
    cruce = est["cruces"][0]
    r = c.post(f"/contabilidad/cruces/{cruce['id']}/deshacer", follow_redirects=True)
    assert "solo lectura" in r.get_data(as_text=True)
    _, est2 = _estado(app)
    assert len(est2["cruces"]) == 57

    with app.app_context():
        acciones = [r["accion"] for r in db.todos("SELECT accion FROM registro_cambios WHERE area = 'contabilidad'")]
    assert {"cruce_automatico", "cruce_manual", "deshacer_cruce", "cerrar_periodo"} <= set(acciones)


def test_no_cierra_si_la_diferencia_no_cuadra(app, entrar):
    pid, _ = _estado(app)
    with app.app_context():
        with db.conectar() as conn:
            conn.execute("UPDATE contabilidad_periodos SET saldo_final_banco = saldo_final_banco + 1000 WHERE id = ?", (pid,))
    c = entrar("lucia.herrera")
    c.post(f"/contabilidad/periodos/{pid}/cruzar")
    r = c.post(f"/contabilidad/periodos/{pid}/cerrar", follow_redirects=True)
    assert "No se puede cerrar" in r.get_data(as_text=True)
    _, est = _estado(app)
    assert est["periodo"]["estado"] == "abierto" and est["cuadre"]["sin_explicar"] == 1000


@pytest.mark.parametrize("usuario", ["tomas.ibanez", "lina.vargas"])
def test_tecnologia_y_edita_ven_el_boton_de_cruce(app, entrar, usuario):
    pid, _ = _estado(app)
    html = entrar(usuario).get(f"/contabilidad/periodos/{pid}").get_data(as_text=True)
    assert "Cruzar automáticamente" in html
