"""Compras: del requerimiento a la factura, con aprobación por monto e historial de estados."""
from __future__ import annotations

import csv
from pathlib import Path

from flask import Blueprint

AREA = {
    "clave": "compras",
    "nombre": "Compras",
    "descripcion": "Requerimientos, aprobaciones por monto, órdenes de compra, recepción y cruce con factura.",
    "lider": "Carolina Mejía",
    "orden": 1,
}

bp = Blueprint("compras", __name__, template_folder="templates")

from . import rutas  # noqa: E402,F401  (registra las vistas en bp)

DATOS = Path(__file__).resolve().parent / "datos"
# Orden de carga: primero lo que otras tablas referencian.
TABLAS = ["compras_proveedores", "compras_requerimientos", "compras_ordenes", "compras_historial"]


def sembrar(conn) -> None:
    """Carga los datos inventados de `datos/<tabla>.csv` (separados por punto y coma)."""
    for tabla in TABLAS:
        ruta = DATOS / f"{tabla}.csv"
        if not ruta.exists():
            continue
        with open(ruta, encoding="utf-8") as f:
            filas = list(csv.DictReader(f, delimiter=";"))
        for fila in filas:
            columnas = list(fila)
            valores = [v if v != "" else None for v in fila.values()]
            conn.execute(
                f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES ({', '.join('?' for _ in columnas)})",
                valores,
            )
