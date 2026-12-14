"""Pantallas de Matrícula: tablero, ficha del estudiante, cierre y pendientes por familia."""
from __future__ import annotations

from collections import OrderedDict

from flask import abort, current_app, flash, g, redirect, render_template, request, url_for

from app import db
from app.permisos import requiere

from . import bp

AREA = "matricula"
TEMPORADA = "2027"
GRADOS = ["K3", "K4", "K5"] + [str(i) for i in range(1, 12)]

# Estado de un documento: (texto, color de etiqueta)
ESTADOS_DOC = {
    "pendiente": ("Pendiente", "ambar"),
    "enviado": ("Enviado, por revisar", ""),
    "entregado": ("Entregado, por revisar", ""),
    "aceptado": ("Aceptado", "verde"),
    "rechazado": ("Rechazado", "rojo"),
    "no_aplica": ("No aplica", "gris"),
}

# Estado de la matrícula de un estudiante según sus documentos
ESTADOS_EST = {
    "completa": ("Completa", "verde"),
    "pendientes": ("Con pendientes", "ambar"),
    "bloqueada": ("Bloqueada", "rojo"),
}

# Lo que la familia tiene que hacer (lo enviado o entregado ya está en manos del colegio)
A_CARGO_DE_LA_FAMILIA = {"pendiente", "rechazado"}


def grado_texto(grado: str) -> str:
    return grado if grado.startswith("K") else f"{grado}.°"


def _orden_grado(grado: str) -> int:
    return GRADOS.index(grado) if grado in GRADOS else 99


# ---------------------------------------------------------------- lectura y reglas

def _aplica(doc, est) -> bool:
    if doc["servicio"] == "transporte":
        return bool(est["usa_transporte"])
    if doc["servicio"] == "alimentacion":
        return bool(est["usa_alimentacion"])
    return True


def _documentos(est, catalogo, entregas) -> list[dict]:
    """Documentos del tipo del estudiante, con su estado. Los de servicios que no usa quedan en 'no aplica'."""
    filas = []
    for doc in catalogo.get(est["tipo"], []):
        if _aplica(doc, est):
            entrega = entregas.get((est["codigo"], doc["codigo"]))
            estado = entrega["estado"] if entrega else "pendiente"
            motivo = entrega["motivo"] if entrega else ""
        else:
            estado, motivo = "no_aplica", ""
        falta = estado not in ("aceptado", "no_aplica")
        filas.append({
            "codigo": doc["codigo"], "nombre": doc["nombre"], "clase": doc["clase"],
            "bloquea": bool(doc["bloquea"]), "quien_valida": doc["quien_valida"], "servicio": doc["servicio"],
            "estado": estado, "motivo": motivo, "falta": falta,
            "bloqueando": bool(doc["bloquea"]) and falta,
        })
    return filas


def _resumen(est, docs) -> dict:
    bloqueando = [d for d in docs if d["bloqueando"]]
    faltan = [d for d in docs if d["falta"]]
    aplican = [d for d in docs if d["estado"] != "no_aplica"]
    if bloqueando:
        estado = "bloqueada"
    elif faltan:
        estado = "pendientes"
    else:
        estado = "completa"
    return {
        "codigo": est["codigo"], "nombre": est["nombre"], "grado": est["grado"], "tipo": est["tipo"],
        "familia": est["familia"], "correo_responsable": est["correo_responsable"],
        "usa_transporte": bool(est["usa_transporte"]), "usa_alimentacion": bool(est["usa_alimentacion"]),
        "cerrada": bool(est["cerrada"]), "cerrada_por": est["cerrada_por"], "cerrada_en": est["cerrada_en"],
        "estado": estado, "docs": docs, "bloqueando": bloqueando, "faltan": faltan,
        "aplican": len(aplican), "aceptados": sum(1 for d in aplican if d["estado"] == "aceptado"),
    }


def _cargar(codigo: str | None = None) -> list[dict]:
    """Lee estudiantes (todos o uno), catálogo y entregas, y arma el resumen de cada uno."""
    if codigo:
        estudiantes = db.todos("SELECT * FROM matricula_estudiantes WHERE codigo = ?", (codigo,))
        entregas_filas = db.todos("SELECT * FROM matricula_entregas WHERE estudiante = ?", (codigo,))
    else:
        estudiantes = db.todos("SELECT * FROM matricula_estudiantes WHERE temporada = ?", (TEMPORADA,))
        entregas_filas = db.todos("SELECT * FROM matricula_entregas")
    catalogo: dict[str, list] = {}
    for d in db.todos("SELECT * FROM matricula_documentos ORDER BY tipo, orden"):
        catalogo.setdefault(d["tipo"], []).append(d)
    entregas = {(e["estudiante"], e["documento"]): e for e in entregas_filas}
    resumenes = [_resumen(e, _documentos(e, catalogo, entregas)) for e in estudiantes]
    return sorted(resumenes, key=lambda r: (_orden_grado(r["grado"]), r["nombre"]))


def _tipos() -> dict:
    return {t["codigo"]: t["nombre"] for t in db.todos("SELECT * FROM matricula_tipos ORDER BY orden")}


def _uno_o_404(codigo: str) -> dict:
    filas = _cargar(codigo)
    if not filas:
        abort(404)
    return filas[0]


@bp.app_template_filter("matricula_grado")
def _filtro_grado(grado: str) -> str:
    return grado_texto(grado)


def _contexto_comun() -> dict:
    return {"ESTADOS_DOC": ESTADOS_DOC, "ESTADOS_EST": ESTADOS_EST, "tipos": _tipos(), "temporada": TEMPORADA}


# ---------------------------------------------------------------- tablero

@bp.get("/")
@requiere(AREA, "ve")
def tablero():
    todos = _cargar()
    tipo = request.args.get("tipo", "")
    grado = request.args.get("grado", "")
    estado = request.args.get("estado", "")

    filtrados = todos
    if tipo:
        filtrados = [r for r in filtrados if r["tipo"] == tipo]
    if grado:
        filtrados = [r for r in filtrados if r["grado"] == grado]
    if estado == "cerrada":
        filtrados = [r for r in filtrados if r["cerrada"]]
    elif estado == "por_cerrar":
        filtrados = [r for r in filtrados if not r["cerrada"] and r["estado"] != "bloqueada"]
    elif estado in ESTADOS_EST:
        filtrados = [r for r in filtrados if r["estado"] == estado]

    def contar(filas):
        return {
            "total": len(filas),
            "completa": sum(1 for r in filas if r["estado"] == "completa"),
            "pendientes": sum(1 for r in filas if r["estado"] == "pendientes"),
            "bloqueada": sum(1 for r in filas if r["estado"] == "bloqueada"),
            "cerrada": sum(1 for r in filas if r["cerrada"]),
            "aplican": sum(r["aplican"] for r in filas),
            "aceptados": sum(r["aceptados"] for r in filas),
        }

    # Las cifras y el avance por grado respetan el filtro de tipo, para comparar Antiguos con Nuevos.
    base = [r for r in todos if not tipo or r["tipo"] == tipo]
    por_grado = []
    for gr in GRADOS:
        filas = [r for r in base if r["grado"] == gr]
        if filas:
            c = contar(filas)
            c["grado"] = gr
            c["avance"] = round(100 * c["aceptados"] / c["aplican"]) if c["aplican"] else 100
            por_grado.append(c)

    return render_template("matricula/tablero.html", cifras=contar(base), por_grado=por_grado,
                           estudiantes=filtrados, filtro={"tipo": tipo, "grado": grado, "estado": estado},
                           grados=GRADOS, **_contexto_comun())


# ---------------------------------------------------------------- ficha del estudiante

@bp.get("/estudiante/<codigo>")
@requiere(AREA, "ve")
def ficha(codigo):
    est = _uno_o_404(codigo)
    hermanos = [r for r in db.todos(
        "SELECT codigo, nombre, grado FROM matricula_estudiantes WHERE familia = ? AND codigo <> ? ORDER BY nombre",
        (est["familia"], codigo))]
    return render_template("matricula/ficha.html", est=est, hermanos=hermanos, **_contexto_comun())


@bp.post("/estudiante/<codigo>/documento/<doc>")
@requiere(AREA, "edita")
def revisar_documento(codigo, doc):
    est = _uno_o_404(codigo)
    documento = next((d for d in est["docs"] if d["codigo"] == doc), None)
    if documento is None:
        abort(404)
    accion = request.form.get("accion", "")
    motivo = request.form.get("motivo", "").strip()
    volver = redirect(url_for("matricula.ficha", codigo=codigo))

    if est["cerrada"]:
        flash("La matrícula de este estudiante ya está cerrada; no se pueden cambiar sus documentos.", "error")
        return volver
    if documento["estado"] == "no_aplica":
        flash(f"«{documento['nombre']}» no aplica para este estudiante.", "error")
        return volver
    if accion == "aceptar":
        nuevo, motivo = "aceptado", ""
    elif accion == "rechazar":
        if not motivo:
            flash("Para rechazar un documento escribe el motivo: la familia lo verá en el recordatorio.", "error")
            return volver
        nuevo = "rechazado"
    else:
        abort(400)

    with db.conectar() as conn:
        cur = conn.execute(
            "UPDATE matricula_entregas SET estado = ?, motivo = ?, actualizado_por = ?, actualizado_en = CURRENT_TIMESTAMP"
            " WHERE estudiante = ? AND documento = ?",
            (nuevo, motivo, g.usuario.correo, codigo, doc))
        if cur.rowcount == 0:
            conn.execute(
                "INSERT INTO matricula_entregas (estudiante, documento, estado, motivo, actualizado_por, actualizado_en)"
                " VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
                (codigo, doc, nuevo, motivo, g.usuario.correo))
        detalle = f"{codigo} · {documento['nombre']}"
        if nuevo == "rechazado":
            detalle += f" · motivo: {motivo}"
        db.registrar(conn, AREA, "aceptar_documento" if nuevo == "aceptado" else "rechazar_documento", detalle)

    if nuevo == "aceptado":
        flash(f"«{documento['nombre']}» quedó aceptado.", "exito")
    else:
        flash(f"«{documento['nombre']}» quedó rechazado. El motivo aparecerá en el recordatorio de la familia.", "exito")
    return volver


@bp.post("/estudiante/<codigo>/cerrar")
@requiere(AREA, "aprueba")
def cerrar(codigo):
    est = _uno_o_404(codigo)
    volver = redirect(url_for("matricula.ficha", codigo=codigo))
    if est["cerrada"]:
        flash("Esta matrícula ya estaba cerrada.", "error")
        return volver
    if est["bloqueando"]:
        faltan = ", ".join(d["nombre"] for d in est["bloqueando"])
        flash(f"No se puede cerrar la matrícula: faltan documentos imprescindibles ({faltan}).", "error")
        return volver
    with db.conectar() as conn:
        conn.execute(
            "UPDATE matricula_estudiantes SET cerrada = 1, cerrada_por = ?, cerrada_en = CURRENT_TIMESTAMP"
            " WHERE codigo = ? AND cerrada = 0",
            (g.usuario.correo, codigo))
        pend = len(est["faltan"])
        db.registrar(conn, AREA, "cerrar_matricula",
                     f"{codigo} · temporada {TEMPORADA}" + (f" · {pend} complementario(s) pendiente(s)" if pend else ""))
    flash(f"Matrícula {TEMPORADA} de {est['nombre']} cerrada.", "exito")
    return volver


# ---------------------------------------------------------------- qué le falta a cada familia

def _recordatorio(familia: str, correo: str, estudiantes: list[dict]) -> str:
    colegio = current_app.config.get("NOMBRE_COLEGIO", "el colegio")
    lineas = [
        f"Para: {correo}",
        f"Asunto: Matrícula {TEMPORADA} · documentos pendientes ({familia})",
        "",
        "Hola, familia:",
        "",
        f"Para terminar la matrícula {TEMPORADA} en el {colegio} nos falta lo siguiente:",
    ]
    hay_imprescindibles = False
    for e in estudiantes:
        lineas += ["", f"{e['nombre']} ({grado_texto(e['grado'])}):"]
        for d in e["pendientes"]:
            texto = f"- {d['nombre']}"
            if d["bloquea"]:
                texto += " (imprescindible)"
                hay_imprescindibles = True
            if d["estado"] == "rechazado":
                texto += f". Lo recibimos, pero no pudimos aceptarlo: {d['motivo'] or 'por favor envíenlo de nuevo'}"
            lineas.append(texto)
    lineas.append("")
    if hay_imprescindibles:
        lineas.append("Los documentos marcados como imprescindibles son necesarios para cerrar la matrícula.")
    lineas += [
        "Pueden enviarlos respondiendo este correo o entregarlos en la oficina de Matrícula.",
        "Si los enviaron en los últimos días, no tienen que hacer nada más: los estamos revisando.",
        "",
        "Gracias,",
        f"Matrícula · {colegio}",
    ]
    return "\n".join(lineas)


@bp.get("/familias")
@requiere(AREA, "ve")
def familias():
    solo_imprescindibles = request.args.get("solo") == "imprescindibles"
    grupos: "OrderedDict[str, dict]" = OrderedDict()
    for r in sorted(_cargar(), key=lambda r: (r["familia"], _orden_grado(r["grado"]))):
        pendientes = [d for d in r["docs"] if d["estado"] in A_CARGO_DE_LA_FAMILIA
                      and (d["bloquea"] or not solo_imprescindibles)]
        en_revision = [d for d in r["docs"] if d["estado"] in ("enviado", "entregado")]
        fam = grupos.setdefault(r["familia"], {"familia": r["familia"], "correo": r["correo_responsable"],
                                               "estudiantes": [], "total": 0, "imprescindibles": 0, "en_revision": 0})
        fam["en_revision"] += len(en_revision)
        if pendientes:
            fam["estudiantes"].append({**r, "pendientes": pendientes})
            fam["total"] += len(pendientes)
            fam["imprescindibles"] += sum(1 for d in pendientes if d["bloquea"])

    con_pendientes = [f for f in grupos.values() if f["total"]]
    for f in con_pendientes:
        f["texto"] = _recordatorio(f["familia"], f["correo"], f["estudiantes"])
    con_pendientes.sort(key=lambda f: (-f["imprescindibles"], -f["total"], f["familia"]))
    return render_template("matricula/familias.html", familias=con_pendientes,
                           sin_pendientes=len(grupos) - len(con_pendientes), total_familias=len(grupos),
                           solo_imprescindibles=solo_imprescindibles, **_contexto_comun())
