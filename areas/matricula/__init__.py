"""Matrícula 2027: qué le falta a cada estudiante y a cada familia para terminar la matrícula.

Datos inventados. En el colegio, el estado de cada documento vendría del sistema de matrícula
(copiado a la bóveda); aquí se carga desde `datos/`.
"""
from __future__ import annotations

import csv
from pathlib import Path

from flask import Blueprint

AREA = {
    "clave": "matricula",
    "nombre": "Matrícula",
    "descripcion": "Temporada de matrícula 2027: documentos por estudiante, bloqueos por lo imprescindible "
                   "y recordatorios listos para cada familia.",
    "lider": "Mariana López",
    "orden": 3,
}

bp = Blueprint("matricula", __name__, template_folder="templates")

DATOS = Path(__file__).resolve().parent / "datos"


def _leer(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sembrar(conn) -> None:
    """Carga los datos inventados de la temporada 2027."""
    for t in _leer("tipos.csv"):
        conn.execute("INSERT INTO matricula_tipos (codigo, nombre, descripcion, orden) VALUES (?,?,?,?)",
                     (t["codigo"], t["nombre"], t["descripcion"], int(t["orden"])))
    for d in _leer("documentos.csv"):
        conn.execute(
            "INSERT INTO matricula_documentos (codigo, tipo, nombre, clase, bloquea, quien_valida, servicio, orden)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (d["codigo"], d["tipo"], d["nombre"], d["clase"], int(d["bloquea"]), d["quien_valida"],
             d["servicio"], int(d["orden"])))
    for e in _leer("estudiantes.csv"):
        conn.execute(
            "INSERT INTO matricula_estudiantes (codigo, nombre, grado, tipo, familia, correo_responsable,"
            " usa_transporte, usa_alimentacion, cerrada, cerrada_por, cerrada_en) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (e["codigo"], e["nombre"], e["grado"], e["tipo"], e["familia"], e["correo_responsable"],
             int(e["usa_transporte"]), int(e["usa_alimentacion"]), int(e["cerrada"]),
             e["cerrada_por"] or None, e["cerrada_en"] or None))
    for x in _leer("entregas.csv"):
        conn.execute("INSERT INTO matricula_entregas (estudiante, documento, estado, motivo) VALUES (?,?,?,?)",
                     (x["estudiante"], x["documento"], x["estado"], x["motivo"]))


from . import rutas  # noqa: E402,F401  (registra las pantallas en bp)
