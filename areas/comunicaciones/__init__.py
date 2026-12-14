"""Comunicaciones: solicitudes de piezas, plantillas para familias, preguntas frecuentes y métricas de redes."""
from __future__ import annotations

import csv
from pathlib import Path

from flask import Blueprint

AREA = {
    "clave": "comunicaciones",
    "nombre": "Comunicaciones",
    "descripcion": "Solicitudes de piezas y su aprobación, plantillas de mensajes a familias, "
                   "preguntas frecuentes oficiales y métricas de redes.",
    "lider": "Daniela Rueda",
    "orden": 2,
}

bp = Blueprint("comunicaciones", __name__, template_folder="templates")

DATOS = Path(__file__).resolve().parent / "datos"

from . import rutas  # noqa: E402,F401  (registra las vistas en bp)


def _leer(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def _camino(estado: str) -> list[str]:
    """Estados por los que pasó una pieza sembrada hasta llegar a `estado`."""
    if estado == "devuelta":
        return ["solicitada", "en_produccion", "en_revision", "devuelta"]
    orden = ["solicitada", "en_produccion", "en_revision", "aprobada", "publicada"]
    return orden[: orden.index(estado) + 1]


def sembrar(conn) -> None:
    hist_id = 1
    for p in _leer("piezas.csv"):
        comentario = "Falta confirmar el costo y la hora de regreso antes de enviar." if p["estado"] == "devuelta" else ""
        conn.execute(
            "INSERT INTO comunicaciones_piezas (id, titulo, tipo, fecha_evento, publico, idiomas, canal, estado,"
            " solicitante, descripcion, ultimo_comentario, creada_en, fecha_publicacion)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (int(p["id"]), p["titulo"], p["tipo"], p["fecha_evento"] or None, p["publico"], p["idiomas"],
             p["canal"], p["estado"], p["solicitante"], p["descripcion"], comentario, p["creada_en"],
             p["fecha_publicacion"] or None),
        )
        anterior = None
        for estado in _camino(p["estado"]):
            nota = "Solicitud registrada." if estado == "solicitada" else (comentario if estado == "devuelta" else "")
            quien = p["solicitante"] if estado == "solicitada" else "Equipo de Comunicaciones"
            conn.execute(
                "INSERT INTO comunicaciones_historial (id, pieza_id, estado_anterior, estado_nuevo, comentario, quien, momento)"
                " VALUES (?,?,?,?,?,?,?)",
                (hist_id, int(p["id"]), anterior, estado, nota, quien,
                 (p["fecha_publicacion"] if estado == "publicada" and p["fecha_publicacion"] else p["creada_en"]) + " 08:00"),
            )
            hist_id += 1
            anterior = estado
    for t in _leer("plantillas.csv"):
        conn.execute(
            "INSERT INTO comunicaciones_plantillas (id, nombre, tema, canal, audiencia, asunto, cuerpo, aprobador, version, ultima_revision)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (t["id"], t["nombre"], t["tema"], t["canal"], t["audiencia"], t["asunto"], t["cuerpo"],
             t["aprobador"], int(t["version"]), t["ultima_revision"] or None),
        )
    for q in _leer("preguntas.csv"):
        conn.execute(
            "INSERT INTO comunicaciones_preguntas (id, pregunta, tema, respuesta, quien_certifica, publicable, proxima_revision)"
            " VALUES (?,?,?,?,?,?,?)",
            (q["id"], q["pregunta"], q["tema"], q["respuesta"], q["quien_certifica"], int(q["publicable"]),
             q["proxima_revision"] or None),
        )
    for i, m in enumerate(_leer("metricas.csv"), start=1):
        conn.execute(
            "INSERT INTO comunicaciones_metricas (id, fecha, red, pieza, formato, idioma, alcance, interacciones)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (i, m["fecha"], m["red"], m["pieza"], m["formato"], m["idioma"], int(m["alcance"]), int(m["interacciones"])),
        )
