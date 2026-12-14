"""Bóveda: copia nocturna, de solo lectura para las herramientas, de los sistemas del colegio.

- `carga.py`     la tarea nocturna que copia los exportes a las tablas `boveda_<fuente>_<tabla>`.
- `consultas.py` funciones de solo lectura para que las áreas lean la bóveda.
- Pantallas (solo Tecnología): estado de cada fuente y una muestra de lo copiado.
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.permisos import requiere

from .esquema import FUENTES, nombre_tabla

bp = Blueprint("boveda", __name__, template_folder="templates")

MUESTRA = 20


def _ultimas_por_tabla(fuente: str) -> list:
    """La carga más reciente de cada tabla de la fuente."""
    return db.todos(
        "SELECT * FROM boveda_cargas WHERE id IN ("
        " SELECT MAX(id) FROM boveda_cargas WHERE fuente = ? GROUP BY tabla)"
        " ORDER BY tabla",
        (fuente,),
    )


def _resumen(fuente: str) -> dict:
    ultimas = _ultimas_por_tabla(fuente)
    tablas = FUENTES[fuente]["tablas"]
    if not ultimas:
        estado = "sin carga"
    elif any(c["estado"] == "error" for c in ultimas) or len(ultimas) < len(tablas):
        estado = "error"
    else:
        estado = "ok"
    filas = {t: db.uno(f"SELECT COUNT(*) AS n FROM {nombre_tabla(fuente, t)}")["n"] for t in tablas}
    return {
        "clave": fuente,
        "nombre": FUENTES[fuente]["nombre"],
        "descripcion": FUENTES[fuente]["descripcion"],
        "ultima": max((c["fin"] or c["inicio"] for c in ultimas), default=None),
        "filas": sum(filas.values()),
        "tablas": len(tablas),
        "estado": estado,
        "errores": [c for c in ultimas if c["estado"] == "error"],
    }


@bp.get("/")
@requiere("tecnologia", "aprueba")
def inicio():
    return render_template("boveda/inicio.html", fuentes=[_resumen(f) for f in FUENTES])


@bp.post("/cargar")
@requiere("tecnologia", "aprueba")
def cargar():
    fuente = request.form.get("fuente") or None
    if fuente and fuente not in FUENTES:
        abort(404)
    from .carga import carga_nocturna  # import tardío: permite `python -m boveda.carga` sin aviso

    resultados = carga_nocturna(fuente)
    malos = [r for r in resultados if r["estado"] == "error"]
    if malos:
        flash(f"Carga con {len(malos)} archivo(s) con error; se conservó su copia anterior: "
              + "; ".join(f"{r['fuente']}/{r['archivo']}: {r['mensaje']}" for r in malos), "error")
    else:
        flash(f"Carga completa: {len(resultados)} archivos, {sum(r['filas'] for r in resultados)} filas.", "exito")
    return redirect(url_for("boveda.fuente", fuente=fuente) if fuente else url_for("boveda.inicio"))


@bp.get("/<fuente>")
@requiere("tecnologia", "aprueba")
def fuente(fuente: str):
    if fuente not in FUENTES:
        abort(404)
    cargas = db.todos("SELECT * FROM boveda_cargas WHERE fuente = ? ORDER BY id DESC LIMIT 30", (fuente,))
    tablas = []
    for tabla, columnas in FUENTES[fuente]["tablas"].items():
        nombre = nombre_tabla(fuente, tabla)
        tablas.append({
            "tabla": tabla,
            "nombre": nombre,
            "columnas": columnas,
            "total": db.uno(f"SELECT COUNT(*) AS n FROM {nombre}")["n"],
            "filas": db.todos(f"SELECT {', '.join(columnas)} FROM {nombre} LIMIT {MUESTRA}"),
        })
    return render_template("boveda/fuente.html", resumen=_resumen(fuente), cargas=cargas,
                           tablas=tablas, muestra=MUESTRA)
