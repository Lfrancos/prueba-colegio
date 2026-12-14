"""Pantallas de la conciliación bancaria."""
from __future__ import annotations

import csv
import io
from datetime import datetime

from flask import Response, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.permisos import requiere

from . import bp
from .logica import REGLAS, clasificar_banco, clasificar_libro, cop, cruzar, cuadre

AREA = "contabilidad"


@bp.app_template_filter("cop_contabilidad")
def _filtro_cop(valor):
    return cop(valor)


# ---------- lectura ----------

def _periodo(conn, pid: int):
    p = conn.execute("SELECT * FROM contabilidad_periodos WHERE id = ?", (pid,)).fetchone()
    if p is None:
        abort(404)
    return p


def estado_periodo(conn, pid: int) -> dict:
    """Todo lo que la pantalla necesita de un período: líneas, cruces, pendientes y cuadre."""
    p = _periodo(conn, pid)
    extracto = [dict(r) for r in conn.execute(
        "SELECT * FROM contabilidad_extracto WHERE periodo_id = ? ORDER BY fecha, id", (pid,))]
    libro = [dict(r) for r in conn.execute(
        "SELECT * FROM contabilidad_libro WHERE periodo_id = ? ORDER BY fecha, id", (pid,))]
    cruces = [dict(r) for r in conn.execute(
        "SELECT * FROM contabilidad_cruces WHERE periodo_id = ? ORDER BY id", (pid,))]
    ext_por_id = {e["id"]: e for e in extracto}
    lib_por_id = {m["id"]: m for m in libro}
    for c in cruces:
        c["extracto"] = ext_por_id[c["extracto_id"]]
        c["libro"] = lib_por_id[c["libro_id"]]
        c["regla_texto"] = REGLAS[c["regla"]]
    cruzados_ext = {c["extracto_id"] for c in cruces}
    cruzados_lib = {c["libro_id"] for c in cruces}
    pend_banco = [dict(e, tipo=clasificar_banco(e["descripcion"], e["valor"]))
                  for e in extracto if e["id"] not in cruzados_ext]
    pend_libro = [dict(m, tipo=clasificar_libro(m["comprobante"], m["valor"]))
                  for m in libro if m["id"] not in cruzados_lib]
    por_regla = {r: sum(1 for c in cruces if c["regla"] == r) for r in REGLAS}
    return {
        "periodo": p,
        "abierto": p["estado"] == "abierto",
        "extracto": extracto,
        "libro": libro,
        "cruces": cruces,
        "por_regla": por_regla,
        "pend_banco": pend_banco,
        "pend_libro": pend_libro,
        "cuadre": cuadre(p["saldo_final_banco"], p["saldo_final_libro"], pend_banco, pend_libro),
    }


def _exigir_abierto(est: dict) -> bool:
    if not est["abierto"]:
        flash("El período está cerrado y queda en solo lectura.", "error")
        return False
    return True


# ---------- pantallas ----------

@bp.get("/")
@requiere(AREA, "ve")
def inicio():
    with db.conectar() as conn:
        ids = [r["id"] for r in conn.execute("SELECT id FROM contabilidad_periodos ORDER BY fecha_inicio DESC")]
        periodos = [estado_periodo(conn, i) for i in ids]
    return render_template("contabilidad/inicio.html", periodos=periodos)


@bp.get("/periodos/<int:pid>")
@requiere(AREA, "ve")
def periodo(pid: int):
    regla = request.args.get("regla", "")
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
    cruces = [c for c in est["cruces"] if not regla or c["regla"] == regla]
    return render_template("contabilidad/periodo.html", est=est, cruces=cruces, regla=regla, reglas=REGLAS)


@bp.get("/periodos/<int:pid>/pendientes")
@requiere(AREA, "ve")
def pendientes(pid: int):
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
    return render_template("contabilidad/pendientes.html", est=est)


# ---------- acciones ----------

@bp.post("/periodos/<int:pid>/cruzar")
@requiere(AREA, "edita")
def cruzar_automatico(pid: int):
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
        if not _exigir_abierto(est):
            return redirect(url_for(".periodo", pid=pid))
        parejas = cruzar(est["pend_banco"], est["pend_libro"])
        for ext_id, lib_id, regla in parejas:
            conn.execute(
                "INSERT INTO contabilidad_cruces (periodo_id, extracto_id, libro_id, regla, creado_por) VALUES (?,?,?,?,?)",
                (pid, ext_id, lib_id, regla, g.usuario.correo))
        n_ref = sum(1 for p in parejas if p[2] == "referencia")
        n_vf = len(parejas) - n_ref
        if parejas:
            db.registrar(conn, AREA, "cruce_automatico",
                         f"{est['periodo']['nombre']}: {len(parejas)} cruces ({n_ref} por referencia, {n_vf} por valor y fecha)")
    if parejas:
        flash(f"Se cruzaron {len(parejas)} partidas: {n_ref} por referencia y {n_vf} por valor y fecha.", "exito")
    else:
        flash("No hay partidas nuevas que se puedan cruzar automáticamente.")
    return redirect(url_for(".periodo", pid=pid))


@bp.post("/periodos/<int:pid>/cruce-manual")
@requiere(AREA, "edita")
def cruce_manual(pid: int):
    try:
        ext_id = int(request.form.get("extracto_id", ""))
        lib_id = int(request.form.get("libro_id", ""))
    except ValueError:
        flash("Elige una línea del banco y un movimiento de libros para cruzarlos.", "error")
        return redirect(url_for(".pendientes", pid=pid))
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
        if not _exigir_abierto(est):
            return redirect(url_for(".pendientes", pid=pid))
        e = next((x for x in est["pend_banco"] if x["id"] == ext_id), None)
        m = next((x for x in est["pend_libro"] if x["id"] == lib_id), None)
        if e is None or m is None:
            flash("Alguna de las dos partidas ya no está pendiente. Actualiza la página.", "error")
            return redirect(url_for(".pendientes", pid=pid))
        if e["valor"] != m["valor"]:
            flash(f"No se cruzaron: el banco dice {cop(e['valor'])} y libros {cop(m['valor'])}. "
                  "Un cruce solo une partidas del mismo valor.", "error")
            return redirect(url_for(".pendientes", pid=pid))
        conn.execute(
            "INSERT INTO contabilidad_cruces (periodo_id, extracto_id, libro_id, regla, creado_por) VALUES (?,?,?,?,?)",
            (pid, ext_id, lib_id, "manual", g.usuario.correo))
        db.registrar(conn, AREA, "cruce_manual",
                     f"{est['periodo']['nombre']}: banco #{ext_id} «{e['descripcion']}» con libros "
                     f"{m['comprobante']}-{m['numero']} por {cop(e['valor'])}")
    flash(f"Cruce manual guardado por {cop(e['valor'])}.", "exito")
    return redirect(url_for(".pendientes", pid=pid))


@bp.post("/cruces/<int:cid>/deshacer")
@requiere(AREA, "edita")
def deshacer(cid: int):
    with db.conectar() as conn:
        c = conn.execute("SELECT * FROM contabilidad_cruces WHERE id = ?", (cid,)).fetchone()
        if c is None:
            abort(404)
        p = _periodo(conn, c["periodo_id"])
        if p["estado"] != "abierto":
            flash("El período está cerrado y queda en solo lectura.", "error")
            return redirect(url_for(".periodo", pid=p["id"]))
        conn.execute("DELETE FROM contabilidad_cruces WHERE id = ?", (cid,))
        db.registrar(conn, AREA, "deshacer_cruce",
                     f"{p['nombre']}: cruce #{cid} ({REGLAS[c['regla']]}) banco #{c['extracto_id']} / libros #{c['libro_id']}")
    flash("Cruce deshecho. Las dos partidas volvieron a pendientes.", "exito")
    destino = request.form.get("volver", "")
    if destino == "pendientes":
        return redirect(url_for(".pendientes", pid=p["id"]))
    return redirect(url_for(".periodo", pid=p["id"]))


@bp.post("/periodos/<int:pid>/cerrar")
@requiere(AREA, "aprueba")
def cerrar(pid: int):
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
        if not _exigir_abierto(est):
            return redirect(url_for(".periodo", pid=pid))
        cq = est["cuadre"]
        if cq["sin_explicar"] != 0:
            flash(f"No se puede cerrar: quedan {cop(cq['sin_explicar'])} sin explicar entre banco y libros.", "error")
            return redirect(url_for(".periodo", pid=pid))
        pr = est["por_regla"]
        resumen = (
            f"Saldo según banco {cop(cq['saldo_banco'])}; saldo según libros {cop(cq['saldo_libro'])}. "
            f"{len(est['cruces'])} cruces ({pr['referencia']} por referencia, {pr['valor_fecha']} por valor y fecha, "
            f"{pr['manual']} manuales). Partidas conciliatorias: {len(est['pend_banco'])} en banco sin libros "
            f"({cop(cq['suma_pendientes_banco'])}) y {len(est['pend_libro'])} en libros sin banco "
            f"({cop(cq['suma_pendientes_libro'])}). Diferencia explicada en su totalidad."
        )
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute(
            "UPDATE contabilidad_periodos SET estado = 'cerrado', cerrado_por = ?, cerrado_en = ?, resumen_cierre = ?"
            " WHERE id = ? AND estado = 'abierto'",
            (g.usuario.nombre, ahora, resumen, pid))
        db.registrar(conn, AREA, "cerrar_periodo", f"{est['periodo']['nombre']} · {est['periodo']['cuenta']}: {resumen}")
    flash("Conciliación cerrada. El período queda en solo lectura.", "exito")
    return redirect(url_for(".periodo", pid=pid))


@bp.get("/periodos/<int:pid>/partidas.csv")
@requiere(AREA, "ve")
def exportar(pid: int):
    with db.conectar() as conn:
        est = estado_periodo(conn, pid)
    p = est["periodo"]
    salida = io.StringIO()
    w = csv.writer(salida, delimiter=";")
    w.writerow(["periodo", "cuenta", "lado", "tipo", "fecha", "documento", "descripcion", "referencia", "tercero_nit", "valor"])
    for e in est["pend_banco"]:
        w.writerow([p["clave"], p["cuenta"], "En banco, no en libros", e["tipo"], e["fecha"], "",
                    e["descripcion"], e["referencia"], "", e["valor"]])
    for m in est["pend_libro"]:
        w.writerow([p["clave"], p["cuenta"], "En libros, no en banco", m["tipo"], m["fecha"],
                    f"{m['comprobante']}-{m['numero']}", m["detalle"], m["referencia"], m["tercero_nit"], m["valor"]])
    cq = est["cuadre"]
    w.writerow([])
    w.writerow(["cuadre", "saldo_banco", cq["saldo_banco"]])
    w.writerow(["cuadre", "saldo_libros", cq["saldo_libro"]])
    w.writerow(["cuadre", "diferencia", cq["diferencia"]])
    w.writerow(["cuadre", "sin_explicar", cq["sin_explicar"]])
    nombre = f"partidas-conciliatorias-{p['clave']}.csv"
    return Response("﻿" + salida.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={nombre}"})
