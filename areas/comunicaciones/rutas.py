"""Pantallas de Comunicaciones."""
from __future__ import annotations

import re
from datetime import date, datetime

from flask import abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.permisos import requiere

from . import bp

AREA = "comunicaciones"

TIPOS = {
    "grafica": "Pieza gráfica",
    "redes": "Publicación en redes",
    "comunicado": "Comunicado a familias",
    "video": "Video",
}
IDIOMAS = {"es": "Español", "de": "Alemán", "fr": "Francés", "en": "Inglés"}
CANALES = ["Correo", "Correo y app", "Instagram", "Facebook", "Instagram y Facebook", "LinkedIn",
           "YouTube", "Web", "Carteleras"]

ESTADOS = {
    "solicitada": ("Solicitada", "gris"),
    "en_produccion": ("En producción", "ambar"),
    "en_revision": ("En revisión", "ambar"),
    "aprobada": ("Aprobada", "verde"),
    "publicada": ("Publicada", ""),
    "devuelta": ("Devuelta", "rojo"),
}

# A qué estados puede pasar una pieza desde cada estado.
FLUJO = {
    "solicitada": ["en_produccion", "devuelta"],
    "en_produccion": ["en_revision"],
    "en_revision": ["aprobada", "devuelta"],
    "devuelta": ["en_produccion"],
    "aprobada": ["publicada"],
    "publicada": [],
}
ACCION = {
    "en_produccion": "Pasar a producción",
    "en_revision": "Enviar a revisión",
    "aprobada": "Aprobar",
    "publicada": "Marcar como publicada",
    "devuelta": "Devolver con comentario",
}

VARIABLE = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def nivel_para(estado: str) -> str:
    """Aprobar exige nivel `aprueba`; cualquier otro cambio, `edita`."""
    return "aprueba" if estado == "aprobada" else "edita"


@bp.app_template_filter("com_estado")
def _filtro_estado(estado: str) -> str:
    return ESTADOS.get(estado, (estado, ""))[0]


@bp.app_template_filter("com_color")
def _filtro_color(estado: str) -> str:
    return ESTADOS.get(estado, ("", "gris"))[1]


def _hoy() -> str:
    return date.today().isoformat()


def _siguiente_id(conn, tabla: str) -> int:
    return conn.execute(f"SELECT COALESCE(MAX(id), 0) + 1 FROM {tabla}").fetchone()[0]


def _contexto() -> dict:
    return {"TIPOS": TIPOS, "IDIOMAS": IDIOMAS, "ESTADOS": ESTADOS}


# --- Tablero -------------------------------------------------------------------------------

@bp.get("/")
@requiere(AREA, "ve")
def tablero():
    hoy = date.today()
    mes = hoy.strftime("%Y-%m")
    cuenta = lambda sql, p=(): db.uno(sql, p)[0]  # noqa: E731
    cifras = {
        "produccion": cuenta("SELECT COUNT(*) FROM comunicaciones_piezas WHERE estado = 'en_produccion'"),
        "por_aprobar": cuenta("SELECT COUNT(*) FROM comunicaciones_piezas WHERE estado = 'en_revision'"),
        "publicadas_mes": cuenta("SELECT COUNT(*) FROM comunicaciones_piezas WHERE estado = 'publicada'"
                                 " AND substr(fecha_publicacion, 1, 7) = ?", (mes,)),
        "alcance": cuenta("SELECT COALESCE(SUM(alcance), 0) FROM comunicaciones_metricas"),
    }
    proximas = db.todos(
        "SELECT * FROM comunicaciones_piezas WHERE estado <> 'publicada' ORDER BY fecha_evento IS NULL, fecha_evento, id"
    )
    por_mes: dict[str, list] = {}
    for p in proximas:
        clave = (p["fecha_evento"] or "Sin fecha")[:7]
        por_mes.setdefault(clave, []).append(p)
    por_aprobar = [p for p in proximas if p["estado"] == "en_revision"]
    return render_template("comunicaciones/tablero.html", cifras=cifras, por_mes=por_mes,
                           por_aprobar=por_aprobar, hoy=hoy.isoformat(), nombre_mes=_nombre_mes,
                           **_contexto())


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]


def _nombre_mes(clave: str) -> str:
    try:
        anio, mes = clave.split("-")
        return f"{MESES[int(mes) - 1].capitalize()} de {anio}"
    except (ValueError, IndexError):
        return clave


# --- Piezas --------------------------------------------------------------------------------

@bp.get("/piezas")
@requiere(AREA, "ve")
def piezas():
    estado = request.args.get("estado", "")
    if estado and estado not in ESTADOS:
        estado = ""
    if estado:
        filas = db.todos("SELECT * FROM comunicaciones_piezas WHERE estado = ? ORDER BY fecha_evento, id", (estado,))
    else:
        filas = db.todos("SELECT * FROM comunicaciones_piezas ORDER BY fecha_evento, id")
    conteo = {r["estado"]: r["n"] for r in
              db.todos("SELECT estado, COUNT(*) AS n FROM comunicaciones_piezas GROUP BY estado")}
    return render_template("comunicaciones/piezas.html", piezas=filas, estado=estado, conteo=conteo,
                           hoy=_hoy(), **_contexto())


@bp.route("/piezas/nueva", methods=["GET", "POST"])
@requiere(AREA, "edita")
def nueva_pieza():
    datos = {"titulo": "", "tipo": "grafica", "fecha_evento": "", "publico": "", "idiomas": ["es"],
             "canal": CANALES[0], "descripcion": ""}
    errores = []
    if request.method == "POST":
        f = request.form
        datos = {
            "titulo": f.get("titulo", "").strip(),
            "tipo": f.get("tipo", ""),
            "fecha_evento": f.get("fecha_evento", "").strip(),
            "publico": f.get("publico", "").strip(),
            "idiomas": [i for i in f.getlist("idiomas") if i in IDIOMAS],
            "canal": f.get("canal", "").strip(),
            "descripcion": f.get("descripcion", "").strip(),
        }
        if not datos["titulo"]:
            errores.append("Escribe un título para la pieza.")
        if datos["tipo"] not in TIPOS:
            errores.append("Elige un tipo de pieza válido.")
        if datos["fecha_evento"]:
            try:
                date.fromisoformat(datos["fecha_evento"])
            except ValueError:
                errores.append("La fecha del evento no es válida.")
        if not datos["publico"]:
            errores.append("Indica a quién va dirigida la pieza.")
        if not datos["idiomas"]:
            errores.append("Elige al menos un idioma.")
        if not datos["canal"]:
            errores.append("Indica el canal de publicación.")
        if not errores:
            ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
            with db.conectar() as conn:
                nuevo = _siguiente_id(conn, "comunicaciones_piezas")
                conn.execute(
                    "INSERT INTO comunicaciones_piezas (id, titulo, tipo, fecha_evento, publico, idiomas, canal,"
                    " estado, solicitante, descripcion, creada_en) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (nuevo, datos["titulo"], datos["tipo"], datos["fecha_evento"] or None, datos["publico"],
                     ",".join(datos["idiomas"]), datos["canal"], "solicitada", g.usuario.nombre,
                     datos["descripcion"], _hoy()),
                )
                conn.execute(
                    "INSERT INTO comunicaciones_historial (id, pieza_id, estado_anterior, estado_nuevo, comentario,"
                    " quien, momento) VALUES (?,?,?,?,?,?,?)",
                    (_siguiente_id(conn, "comunicaciones_historial"), nuevo, None, "solicitada",
                     "Solicitud registrada.", g.usuario.nombre, ahora),
                )
                db.registrar(conn, AREA, "crear pieza", f"Pieza {nuevo}: {datos['titulo']}")
            flash("Solicitud registrada. El equipo de Comunicaciones la verá en el tablero.", "exito")
            return redirect(url_for("comunicaciones.pieza", pieza_id=nuevo))
    return render_template("comunicaciones/pieza_nueva.html", datos=datos, errores=errores,
                           canales=CANALES, **_contexto())


@bp.get("/piezas/<int:pieza_id>")
@requiere(AREA, "ve")
def pieza(pieza_id: int):
    fila = db.uno("SELECT * FROM comunicaciones_piezas WHERE id = ?", (pieza_id,))
    if fila is None:
        abort(404)
    historial = db.todos("SELECT * FROM comunicaciones_historial WHERE pieza_id = ? ORDER BY momento DESC, id DESC",
                         (pieza_id,))
    siguientes = [(e, ACCION[e], g.usuario.puede(AREA, nivel_para(e))) for e in FLUJO[fila["estado"]]]
    return render_template("comunicaciones/pieza.html", p=fila, historial=historial, siguientes=siguientes,
                           **_contexto())


@bp.post("/piezas/<int:pieza_id>/estado")
@requiere(AREA, "edita")
def cambiar_estado(pieza_id: int):
    nuevo = request.form.get("estado", "")
    comentario = request.form.get("comentario", "").strip()
    with db.conectar() as conn:
        fila = conn.execute("SELECT * FROM comunicaciones_piezas WHERE id = ?", (pieza_id,)).fetchone()
        if fila is None:
            abort(404)
        if nuevo not in FLUJO[fila["estado"]]:
            flash(f"Una pieza {ESTADOS[fila['estado']][0].lower()} no puede pasar a ese estado.", "error")
            return redirect(url_for("comunicaciones.pieza", pieza_id=pieza_id))
        if not g.usuario.puede(AREA, nivel_para(nuevo)):
            abort(403)
        if nuevo == "devuelta" and not comentario:
            flash("Para devolver una pieza escribe un comentario que explique qué hay que ajustar.", "error")
            return redirect(url_for("comunicaciones.pieza", pieza_id=pieza_id))
        conn.execute(
            "UPDATE comunicaciones_piezas SET estado = ?, ultimo_comentario = ?,"
            " fecha_publicacion = CASE WHEN ? = 'publicada' THEN ? ELSE fecha_publicacion END WHERE id = ?",
            (nuevo, comentario or fila["ultimo_comentario"], nuevo, _hoy(), pieza_id),
        )
        conn.execute(
            "INSERT INTO comunicaciones_historial (id, pieza_id, estado_anterior, estado_nuevo, comentario, quien, momento)"
            " VALUES (?,?,?,?,?,?,?)",
            (_siguiente_id(conn, "comunicaciones_historial"), pieza_id, fila["estado"], nuevo, comentario,
             g.usuario.nombre, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        db.registrar(conn, AREA, "cambiar estado",
                     f"Pieza {pieza_id}: {ESTADOS[fila['estado']][0]} → {ESTADOS[nuevo][0]}"
                     + (f" ({comentario})" if comentario else ""))
    flash(f"La pieza quedó en estado «{ESTADOS[nuevo][0]}».", "exito")
    return redirect(url_for("comunicaciones.pieza", pieza_id=pieza_id))


# --- Plantillas ------------------------------------------------------------------------------

def variables_de(*textos: str) -> list[str]:
    vistas: list[str] = []
    for t in textos:
        for v in VARIABLE.findall(t or ""):
            if v not in vistas:
                vistas.append(v)
    return vistas


def rellenar(texto: str, valores: dict) -> str:
    """Reemplaza {{variable}} por el valor escrito; si falta, deja [variable] para que se note."""
    return VARIABLE.sub(lambda m: valores.get(m.group(1)) or f"[{m.group(1)}]", texto or "")


@bp.get("/plantillas")
@requiere(AREA, "ve")
def plantillas():
    filas = db.todos("SELECT * FROM comunicaciones_plantillas ORDER BY tema, nombre")
    return render_template("comunicaciones/plantillas.html", plantillas=filas, variables_de=variables_de)


@bp.get("/plantillas/<plantilla_id>")
@requiere(AREA, "ve")
def plantilla(plantilla_id: str):
    fila = db.uno("SELECT * FROM comunicaciones_plantillas WHERE id = ?", (plantilla_id,))
    if fila is None:
        abort(404)
    variables = variables_de(fila["asunto"], fila["cuerpo"])
    valores = {v: request.args.get(v, "").strip() for v in variables}
    previa = None
    if request.args.get("previa"):
        previa = {"asunto": rellenar(fila["asunto"], valores), "cuerpo": rellenar(fila["cuerpo"], valores),
                  "faltan": [v for v in variables if not valores[v]]}
    return render_template("comunicaciones/plantilla.html", t=fila, variables=variables, valores=valores,
                           previa=previa)


# --- Preguntas frecuentes --------------------------------------------------------------------

@bp.get("/preguntas")
@requiere(AREA, "ve")
def preguntas():
    filas = db.todos("SELECT * FROM comunicaciones_preguntas ORDER BY id")
    hoy = _hoy()
    vencidas = sum(1 for q in filas if q["proxima_revision"] and q["proxima_revision"] < hoy)
    return render_template("comunicaciones/preguntas.html", preguntas=filas, hoy=hoy, vencidas=vencidas)


# --- Métricas --------------------------------------------------------------------------------

@bp.get("/metricas")
@requiere(AREA, "ve")
def metricas():
    red = request.args.get("red", "")
    redes = [r["red"] for r in db.todos("SELECT DISTINCT red FROM comunicaciones_metricas ORDER BY red")]
    if red not in redes:
        red = ""
    filtro, params = ("WHERE red = ?", (red,)) if red else ("", ())
    filas = db.todos(f"SELECT * FROM comunicaciones_metricas {filtro} ORDER BY fecha DESC, red, pieza", params)
    por_red = db.todos(
        "SELECT red, COUNT(*) AS publicaciones, SUM(alcance) AS alcance, SUM(interacciones) AS interacciones"
        " FROM comunicaciones_metricas GROUP BY red ORDER BY SUM(alcance) DESC"
    )
    por_pieza = db.todos(
        f"SELECT pieza, SUM(alcance) AS alcance, SUM(interacciones) AS interacciones"
        f" FROM comunicaciones_metricas {filtro} GROUP BY pieza ORDER BY SUM(alcance) DESC", params
    )
    total_alcance = sum(f["alcance"] for f in filas)
    total_inter = sum(f["interacciones"] for f in filas)
    return render_template("comunicaciones/metricas.html", filas=filas, por_red=por_red, por_pieza=por_pieza,
                           redes=redes, red=red, total_alcance=total_alcance, total_inter=total_inter)
