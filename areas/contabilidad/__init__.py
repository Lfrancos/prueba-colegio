"""Contabilidad: conciliación bancaria del extracto contra los movimientos de libros."""
from __future__ import annotations

import csv
from pathlib import Path

from flask import Blueprint

AREA = {
    "clave": "contabilidad",
    "nombre": "Contabilidad",
    "descripcion": "Conciliación bancaria: cruce automático del extracto con los libros, partidas pendientes y cierre del mes.",
    "lider": "Lucía Herrera",
    "orden": 4,
}

bp = Blueprint("contabilidad", __name__, template_folder="templates")

DATOS = Path(__file__).resolve().parent / "datos"


def _leer(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sembrar(conn) -> None:
    """Carga los períodos, el extracto y los movimientos de libros inventados."""
    ids = {}
    for p in _leer("periodos.csv"):
        cur = conn.execute(
            "INSERT INTO contabilidad_periodos (clave, nombre, banco, cuenta, cuenta_contable, fecha_inicio, fecha_fin,"
            " saldo_inicial_banco, saldo_final_banco, saldo_inicial_libro, saldo_final_libro)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (p["clave"], p["nombre"], p["banco"], p["cuenta"], p["cuenta_contable"], p["fecha_inicio"], p["fecha_fin"],
             int(p["saldo_inicial_banco"]), int(p["saldo_final_banco"]),
             int(p["saldo_inicial_libro"]), int(p["saldo_final_libro"])))
        ids[p["clave"]] = cur.lastrowid
    for e in _leer("extracto.csv"):
        conn.execute(
            "INSERT INTO contabilidad_extracto (periodo_id, fecha, descripcion, referencia, valor, saldo) VALUES (?,?,?,?,?,?)",
            (ids[e["periodo"]], e["fecha"], e["descripcion"], e["referencia"],
             int(e["credito"]) - int(e["debito"]), int(e["saldo"])))
    for m in _leer("libro.csv"):
        conn.execute(
            "INSERT INTO contabilidad_libro (periodo_id, fecha, comprobante, numero, tercero_nit, tercero_nombre,"
            " detalle, referencia, valor) VALUES (?,?,?,?,?,?,?,?,?)",
            (ids[m["periodo"]], m["fecha"], m["comprobante"], m["numero"], m["tercero_nit"], m["tercero_nombre"],
             m["detalle"], m["referencia"], int(m["debito"]) - int(m["credito"])))


from . import rutas  # noqa: E402,F401  (registra las vistas en bp)
