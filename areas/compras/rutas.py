"""Pantallas de Compras.

Flujo: Por aprobar -> Aprobado -> Orden emitida -> Recibido (o Recibido parcial) -> Facturado
(o Factura con novedad si no cruza). Fuera del flujo: Rechazado (con motivo) y Anulado (con motivo).
Cada cambio de estado queda en `compras_historial` y en el registro de cambios del portal.
"""
from __future__ import annotations

from datetime import date, datetime

from flask import abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.permisos import requiere

from . import bp

AREA = "compras"

ESTADOS = ["Por aprobar", "Aprobado", "Orden emitida", "Recibido parcial", "Recibido",
           "Facturado", "Factura con novedad", "Rechazado", "Anulado"]
CERRADOS = {"Facturado", "Rechazado", "Anulado"}
COLOR_ESTADO = {
    "Por aprobar": "ambar", "Aprobado": "", "Orden emitida": "", "Recibido parcial": "ambar",
    "Recibido": "verde", "Facturado": "verde", "Factura con novedad": "rojo",
    "Rechazado": "rojo", "Anulado": "gris",
    # estados de la orden
    "Enviada": "", "Recibida parcial": "ambar", "Recibida": "verde", "Facturada": "verde",
    "Con novedad": "rojo", "Cruza": "verde", "No cruza": "rojo",
    "Activo": "verde", "Bloqueado": "rojo",
}
AREAS_SOLICITANTES = ["Preescolar", "Primaria", "Bachillerato", "Deportes", "Biblioteca", "Tecnología",
                      "Mantenimiento", "Contabilidad", "Comunicaciones", "Matrícula", "Rectoría"]
CENTROS_COSTO = {
    "CC-10": "Rectoría", "CC-13": "Preescolar", "CC-21": "Primaria", "CC-29": "Deportes",
    "CC-32": "Bachillerato", "CC-37": "Tecnología", "CC-40": "Mantenimiento",
    "CC-45": "Biblioteca", "CC-50": "Administración",
}
NIVELES_APROBACION = [
    ("N1", "Menos de $1.000.000", "Líder de Compras"),
    ("N2", "Desde $1.000.000 y menos de $5.000.000", "Líder de Compras con visto bueno financiero"),
    ("N3", "Desde $5.000.000", "Rectoría"),
]


# ---------- utilidades ----------

def nivel_por_monto(monto: int) -> str:
    """N1 < 1.000.000 <= N2 < 5.000.000 <= N3."""
    if monto < 1_000_000:
        return "N1"
    if monto < 5_000_000:
        return "N2"
    return "N3"


def cop(valor) -> str:
    """1440000 -> "$1.440.000"."""
    if valor is None or valor == "":
        return "—"
    return "$" + f"{int(valor):,}".replace(",", ".")


def leer_entero(texto: str | None) -> int | None:
    """Acepta "1.200.000", "$ 1200000" o "1200000". Devuelve None si no es un entero positivo."""
    limpio = (texto or "").replace("$", "").replace(".", "").replace(",", "").replace(" ", "").strip()
    if not limpio.isdigit():
        return None
    n = int(limpio)
    return n if n > 0 else None


def ahora() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def a_fecha(texto: str) -> datetime:
    return datetime.fromisoformat(texto)


def duracion(segundos: float) -> str:
    horas = int(segundos // 3600)
    if horas < 1:
        return "menos de 1 h"
    dias, horas = divmod(horas, 24)
    if dias and horas:
        return f"{dias} d {horas} h"
    return f"{dias} d" if dias else f"{horas} h"


def codigo_req(id_: int) -> str:
    return f"REQ-{int(id_):04d}"


def codigo_oc(id_: int) -> str:
    return f"OC-{int(id_):04d}"


def fecha_corta(texto: str | None) -> str:
    if not texto:
        return "—"
    return str(texto)[:16]


@bp.context_processor
def _ayudas():
    return {"cop": cop, "color_estado": lambda e: COLOR_ESTADO.get(e, "gris"),
            "codigo_req": codigo_req, "codigo_oc": codigo_oc, "fecha_corta": fecha_corta}


def cambiar_estado(conn, req_id: int, estado: str, nota: str, accion: str, motivo: str | None = None) -> None:
    """Un cambio de estado = actualizar el requerimiento + historial + registro, en la misma conexión."""
    if motivo is not None:
        conn.execute("UPDATE compras_requerimientos SET estado = ?, motivo = ? WHERE id = ?", (estado, motivo, req_id))
    else:
        conn.execute("UPDATE compras_requerimientos SET estado = ? WHERE id = ?", (estado, req_id))
    conn.execute(
        "INSERT INTO compras_historial (requerimiento_id, momento, estado, quien, nota) VALUES (?, ?, ?, ?, ?)",
        (req_id, ahora(), estado, g.usuario.nombre, nota),
    )
    db.registrar(conn, AREA, accion, f"{codigo_req(req_id)}: {nota}")


def traer_requerimiento(req_id: int):
    req = db.uno("SELECT * FROM compras_requerimientos WHERE id = ?", (req_id,))
    if req is None:
        abort(404)
    return req


def traer_orden(req_id: int):
    return db.uno(
        "SELECT o.*, p.nombre AS proveedor FROM compras_ordenes o "
        "JOIN compras_proveedores p ON p.nit = o.nit_proveedor WHERE o.requerimiento_id = ?",
        (req_id,),
    )


def volver(req_id: int):
    return redirect(url_for("compras.detalle", req_id=req_id))


# ---------- tablero ----------

@bp.get("/")
@requiere(AREA, "ve")
def tablero():
    estado = request.args.get("estado", "")
    if estado and estado not in ESTADOS:
        estado = ""
    sql = "SELECT * FROM compras_requerimientos"
    params: tuple = ()
    if estado:
        sql += " WHERE estado = ?"
        params = (estado,)
    filas = db.todos(sql + " ORDER BY fecha_solicitud DESC", params)

    marcadores = ", ".join("?" for _ in CERRADOS)
    mes = date.today().strftime("%Y-%m")
    cifras = {
        "abiertos": db.uno(f"SELECT COUNT(*) AS n FROM compras_requerimientos WHERE estado NOT IN ({marcadores})",
                           tuple(CERRADOS))["n"],
        "por_aprobar": db.uno("SELECT COUNT(*) AS n FROM compras_requerimientos WHERE estado = 'Por aprobar'")["n"],
        "ordenes_curso": db.uno("SELECT COUNT(*) AS n FROM compras_ordenes "
                                "WHERE estado IN ('Enviada', 'Recibida parcial', 'Recibida')")["n"],
        "valor_mes": db.uno("SELECT COALESCE(SUM(total), 0) AS v FROM compras_ordenes WHERE fecha_orden LIKE ?",
                            (mes + "%",))["v"],
    }
    conteo = {r["estado"]: r["n"] for r in
              db.todos("SELECT estado, COUNT(*) AS n FROM compras_requerimientos GROUP BY estado")}
    return render_template("compras/tablero.html", filas=filas, cifras=cifras, estados=ESTADOS,
                           estado=estado, conteo=conteo, total=sum(conteo.values()),
                           nombre_mes=MESES[date.today().month - 1])


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


# ---------- nuevo requerimiento ----------

@bp.route("/nuevo", methods=["GET", "POST"])
@requiere(AREA, "ve")
def nuevo():
    datos = request.form.to_dict() if request.method == "POST" else {}
    if request.method == "GET":
        return render_template("compras/nuevo.html", datos=datos, areas_sol=AREAS_SOLICITANTES,
                               centros=CENTROS_COSTO, niveles=NIVELES_APROBACION)

    errores = []
    descripcion = datos.get("descripcion", "").strip()
    cantidad = leer_entero(datos.get("cantidad"))
    monto = leer_entero(datos.get("monto_estimado"))
    centro = datos.get("centro_costo", "").strip()
    area_sol = datos.get("area_solicitante", "").strip()
    fecha_necesaria = datos.get("fecha_necesaria", "").strip()
    if len(descripcion) < 3:
        errores.append("Describe qué necesitas comprar.")
    if cantidad is None:
        errores.append("La cantidad debe ser un número entero mayor que cero.")
    if monto is None:
        errores.append("El monto estimado debe ser un valor en pesos mayor que cero.")
    if centro not in CENTROS_COSTO:
        errores.append("Elige un centro de costo de la lista.")
    if area_sol not in AREAS_SOLICITANTES:
        errores.append("Elige el área que solicita.")
    try:
        if date.fromisoformat(fecha_necesaria) < date.today():
            errores.append("La fecha en que lo necesitas no puede estar en el pasado.")
    except ValueError:
        errores.append("Indica la fecha en que lo necesitas.")
    if errores:
        for e in errores:
            flash(e, "error")
        return render_template("compras/nuevo.html", datos=datos, areas_sol=AREAS_SOLICITANTES,
                               centros=CENTROS_COSTO, niveles=NIVELES_APROBACION), 400

    nivel = nivel_por_monto(monto)
    momento = ahora()
    with db.conectar() as conn:
        cur = conn.execute(
            "INSERT INTO compras_requerimientos (fecha_solicitud, solicitante, correo_solicitante, area_solicitante,"
            " centro_costo, descripcion, cantidad, monto_estimado, fecha_necesaria, nivel, estado)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Por aprobar')",
            (momento, g.usuario.nombre, g.usuario.correo, area_sol, centro, descripcion, cantidad, monto,
             fecha_necesaria, nivel),
        )
        req_id = cur.lastrowid
        conn.execute(
            "INSERT INTO compras_historial (requerimiento_id, momento, estado, quien, nota) VALUES (?, ?, ?, ?, ?)",
            (req_id, momento, "Por aprobar", g.usuario.nombre, "Requerimiento creado"),
        )
        db.registrar(conn, AREA, "crear requerimiento",
                     f"{codigo_req(req_id)}: {descripcion} ({cantidad}) por {cop(monto)}, nivel {nivel}")
    flash(f"Requerimiento {codigo_req(req_id)} creado. Queda por aprobar en nivel {nivel}.", "exito")
    return volver(req_id)


# ---------- detalle ----------

@bp.get("/requerimientos/<int:req_id>")
@requiere(AREA, "ve")
def detalle(req_id: int):
    req = traer_requerimiento(req_id)
    orden = traer_orden(req_id)
    eventos = db.todos("SELECT * FROM compras_historial WHERE requerimiento_id = ? ORDER BY momento, id", (req_id,))
    historial = []
    for i, ev in enumerate(eventos):
        if i + 1 < len(eventos):
            fin, en_curso = a_fecha(eventos[i + 1]["momento"]), False
        elif ev["estado"] in CERRADOS:
            fin, en_curso = None, False
        else:
            fin, en_curso = datetime.now(), True
        tiempo = duracion((fin - a_fecha(ev["momento"])).total_seconds()) if fin else "—"
        historial.append({"ev": ev, "tiempo": tiempo, "en_curso": en_curso})
    total = "—"
    if eventos:
        fin = a_fecha(eventos[-1]["momento"]) if req["estado"] in CERRADOS else datetime.now()
        total = duracion((fin - a_fecha(eventos[0]["momento"])).total_seconds())
    proveedores = db.todos("SELECT * FROM compras_proveedores WHERE estado = 'Activo' ORDER BY nombre")
    u = g.usuario
    puede_aprobar = u.puede(AREA, "aprueba") and req["estado"] == "Por aprobar"
    propio = (req["correo_solicitante"] or "") == u.correo
    return render_template(
        "compras/detalle.html", req=req, orden=orden, historial=historial, total=total,
        proveedores=proveedores, puede_aprobar=puede_aprobar, propio=propio,
        puede_editar=u.puede(AREA, "edita"), hoy=date.today().isoformat(),
    )


# ---------- aprobar, rechazar, anular ----------

@bp.post("/requerimientos/<int:req_id>/aprobar")
@requiere(AREA, "aprueba")
def aprobar(req_id: int):
    req = traer_requerimiento(req_id)
    if req["estado"] != "Por aprobar":
        flash("Este requerimiento ya no está por aprobar.", "error")
        return volver(req_id)
    if (req["correo_solicitante"] or "") == g.usuario.correo:
        flash("No puedes aprobar un requerimiento que tú mismo pediste. Debe aprobarlo otra persona.", "error")
        return volver(req_id)
    nota = request.form.get("nota", "").strip()
    with db.conectar() as conn:
        cambiar_estado(conn, req_id, "Aprobado", f"Aprobado nivel {req['nivel']}" + (f". {nota}" if nota else ""),
                       "aprobar requerimiento")
    flash(f"{codigo_req(req_id)} aprobado. Ya se puede emitir la orden de compra.", "exito")
    return volver(req_id)


@bp.post("/requerimientos/<int:req_id>/rechazar")
@requiere(AREA, "aprueba")
def rechazar(req_id: int):
    req = traer_requerimiento(req_id)
    motivo = request.form.get("motivo", "").strip()
    if req["estado"] != "Por aprobar":
        flash("Este requerimiento ya no está por aprobar.", "error")
        return volver(req_id)
    if len(motivo) < 5:
        flash("Para rechazar, escribe el motivo. El solicitante lo verá en el historial.", "error")
        return volver(req_id)
    with db.conectar() as conn:
        cambiar_estado(conn, req_id, "Rechazado", motivo, "rechazar requerimiento", motivo=motivo)
    flash(f"{codigo_req(req_id)} rechazado.", "exito")
    return volver(req_id)


@bp.post("/requerimientos/<int:req_id>/anular")
@requiere(AREA, "edita")
def anular(req_id: int):
    req = traer_requerimiento(req_id)
    motivo = request.form.get("motivo", "").strip()
    if req["estado"] not in ("Por aprobar", "Aprobado"):
        flash("Solo se anula un requerimiento antes de emitir la orden de compra.", "error")
        return volver(req_id)
    if len(motivo) < 5:
        flash("Para anular, escribe el motivo.", "error")
        return volver(req_id)
    with db.conectar() as conn:
        cambiar_estado(conn, req_id, "Anulado", motivo, "anular requerimiento", motivo=motivo)
    flash(f"{codigo_req(req_id)} anulado.", "exito")
    return volver(req_id)


# ---------- orden, recepción y factura ----------

@bp.post("/requerimientos/<int:req_id>/orden")
@requiere(AREA, "edita")
def emitir_orden(req_id: int):
    req = traer_requerimiento(req_id)
    if req["estado"] != "Aprobado":
        flash("Solo se emite orden de compra para requerimientos aprobados.", "error")
        return volver(req_id)
    nit = request.form.get("nit_proveedor", "")
    proveedor = db.uno("SELECT * FROM compras_proveedores WHERE nit = ?", (nit,))
    unitario = leer_entero(request.form.get("valor_unitario"))
    prometida = request.form.get("fecha_prometida", "").strip()
    errores = []
    if proveedor is None:
        errores.append("Elige un proveedor de la lista.")
    elif proveedor["estado"] != "Activo":
        errores.append(f"{proveedor['nombre']} está bloqueado y no puede recibir órdenes.")
    if unitario is None:
        errores.append("El valor unitario debe ser un valor en pesos mayor que cero.")
    try:
        date.fromisoformat(prometida)
    except ValueError:
        errores.append("Indica la fecha de entrega prometida por el proveedor.")
    if errores:
        for e in errores:
            flash(e, "error")
        return volver(req_id)
    total = unitario * req["cantidad"]
    with db.conectar() as conn:
        cur = conn.execute(
            "INSERT INTO compras_ordenes (requerimiento_id, nit_proveedor, fecha_orden, fecha_prometida, cantidad,"
            " valor_unitario, total, estado) VALUES (?, ?, ?, ?, ?, ?, ?, 'Enviada')",
            (req_id, nit, date.today().isoformat(), prometida, req["cantidad"], unitario, total),
        )
        oc = codigo_oc(cur.lastrowid)
        cambiar_estado(conn, req_id, "Orden emitida", f"{oc} a {proveedor['nombre']} por {cop(total)}",
                       "emitir orden de compra")
    aviso = ""
    if nivel_por_monto(total) > req["nivel"]:
        aviso = f" Atención: el total sube a nivel {nivel_por_monto(total)}; confírmalo con quien aprueba."
    flash(f"Orden {oc} emitida a {proveedor['nombre']}.{aviso}", "exito")
    return volver(req_id)


@bp.post("/requerimientos/<int:req_id>/recepcion")
@requiere(AREA, "edita")
def recepcion(req_id: int):
    req = traer_requerimiento(req_id)
    orden = traer_orden(req_id)
    if orden is None or req["estado"] not in ("Orden emitida", "Recibido parcial"):
        flash("Solo se registra la recepción de una orden emitida.", "error")
        return volver(req_id)
    llegaron = leer_entero(request.form.get("cantidad_recibida"))
    if llegaron is None:
        flash("Indica cuántas unidades llegaron.", "error")
        return volver(req_id)
    acumulado = (orden["cantidad_recibida"] or 0) + llegaron
    if acumulado > orden["cantidad"]:
        flash(f"Llegaron más unidades de las pedidas ({acumulado} de {orden['cantidad']}). Revisa la cantidad.",
              "error")
        return volver(req_id)
    completo = acumulado == orden["cantidad"]
    with db.conectar() as conn:
        conn.execute(
            "UPDATE compras_ordenes SET cantidad_recibida = ?, fecha_recepcion = ?, estado = ? WHERE id = ?",
            (acumulado, date.today().isoformat(), "Recibida" if completo else "Recibida parcial", orden["id"]),
        )
        cambiar_estado(conn, req_id, "Recibido" if completo else "Recibido parcial",
                       f"Llegaron {llegaron}; van {acumulado} de {orden['cantidad']}", "registrar recepción")
    flash("Recepción registrada." + ("" if completo else " La orden sigue abierta por el saldo."), "exito")
    return volver(req_id)


@bp.post("/requerimientos/<int:req_id>/factura")
@requiere(AREA, "edita")
def factura(req_id: int):
    req = traer_requerimiento(req_id)
    orden = traer_orden(req_id)
    if orden is None or req["estado"] not in ("Recibido", "Recibido parcial"):
        flash("La factura se cruza después de registrar la recepción.", "error")
        return volver(req_id)
    numero = request.form.get("factura", "").strip().upper()
    valor = leer_entero(request.form.get("valor_factura"))
    if not numero or valor is None:
        flash("Escribe el número de la factura y su valor total.", "error")
        return volver(req_id)
    # Cruce de tres vías: lo pedido (orden), lo recibido y lo facturado.
    cruza = valor == orden["total"] and orden["cantidad_recibida"] == orden["cantidad"]
    resultado = "Cruza" if cruza else "No cruza"
    diferencias = []
    if valor != orden["total"]:
        diferencias.append(f"factura {cop(valor)} vs. orden {cop(orden['total'])}")
    if orden["cantidad_recibida"] != orden["cantidad"]:
        diferencias.append(f"recibido {orden['cantidad_recibida']} de {orden['cantidad']}")
    nota = f"Factura {numero}: {resultado}" + (f" ({'; '.join(diferencias)})" if diferencias else "")
    with db.conectar() as conn:
        conn.execute(
            "UPDATE compras_ordenes SET factura = ?, valor_factura = ?, resultado_cruce = ?, estado = ? WHERE id = ?",
            (numero, valor, resultado, "Facturada" if cruza else "Con novedad", orden["id"]),
        )
        cambiar_estado(conn, req_id, "Facturado" if cruza else "Factura con novedad", nota, "cruzar factura")
    flash(nota, "exito" if cruza else "error")
    return volver(req_id)


# ---------- órdenes y proveedores ----------

@bp.get("/ordenes")
@requiere(AREA, "ve")
def ordenes():
    filas = db.todos(
        "SELECT o.*, p.nombre AS proveedor, r.descripcion, r.area_solicitante FROM compras_ordenes o"
        " JOIN compras_proveedores p ON p.nit = o.nit_proveedor"
        " JOIN compras_requerimientos r ON r.id = o.requerimiento_id ORDER BY o.fecha_orden DESC, o.id DESC"
    )
    return render_template("compras/ordenes.html", filas=filas, hoy=date.today().isoformat())


@bp.get("/proveedores")
@requiere(AREA, "ve")
def proveedores():
    filas = db.todos(
        "SELECT p.*, COUNT(o.id) AS ordenes, COALESCE(SUM(o.total), 0) AS comprado FROM compras_proveedores p"
        " LEFT JOIN compras_ordenes o ON o.nit_proveedor = p.nit"
        " GROUP BY p.nit, p.nombre, p.categoria, p.correo, p.estado, p.nota ORDER BY p.nombre"
    )
    return render_template("compras/proveedores.html", filas=filas)
