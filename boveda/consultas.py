"""Consultas de solo lectura sobre la bóveda, para que las áreas las usen.

Regla: las herramientas leen la bóveda y NUNCA la escriben (la escribe solo `boveda/carga.py`).
Por eso aquí la conexión se abre en modo solo lectura: cualquier INSERT/UPDATE/DELETE falla.
En PostgreSQL esto equivale a usar un rol lector (`lector_<fuente>`) con solo SELECT.

Todas devuelven `dict` o `list[dict]` y requieren contexto de app (usan `DB_PATH`).
Cuando muestres datos de la bóveda, muestra también la fecha: `datos_al("academico")`.

Ejemplo en un área:
    from boveda import consultas
    for e in consultas.estudiantes_activos(grado="05A"):
        ...
"""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from app import db


def _leer(sql: str, params: tuple = ()) -> list[dict]:
    ruta = Path(db.ruta_base()).resolve().as_uri()
    with closing(sqlite3.connect(f"{ruta}?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(f) for f in conn.execute(sql, params).fetchall()]


def _uno(sql: str, params: tuple = ()) -> dict | None:
    filas = _leer(sql, params)
    return filas[0] if filas else None


# ---------- Control ----------

def datos_al(fuente: str) -> str | None:
    """Fecha y hora de la última carga correcta de la fuente («datos al …»), o None si nunca cargó."""
    fila = _uno("SELECT MAX(fin) AS fin FROM boveda_cargas WHERE fuente = ? AND estado = 'ok'", (fuente,))
    return fila["fin"] if fila else None


# ---------- academico ----------

def estudiantes_activos(grado: str | None = None) -> list[dict]:
    """Estudiantes con estado 'activo', opcionalmente de un grado (ej. '05A'), por grado y apellidos."""
    sql = "SELECT * FROM boveda_academico_estudiantes WHERE estado = 'activo'"
    params: tuple = ()
    if grado:
        sql += " AND grado = ?"
        params = (grado,)
    return _leer(sql + " ORDER BY grado, apellidos, nombres", params)


def estudiante(codigo: str) -> dict | None:
    """Un estudiante por su código (ej. 'EST-0001'), con el nombre de su grado y su acudiente."""
    return _uno(
        "SELECT e.*, g.nombre AS nombre_grado, f.acudiente, f.correo AS correo_familia"
        " FROM boveda_academico_estudiantes e"
        " LEFT JOIN boveda_academico_grados g ON g.codigo = e.grado"
        " LEFT JOIN boveda_academico_familias f ON f.codigo_familia = e.codigo_familia"
        " WHERE e.codigo = ?",
        (codigo,),
    )


def familia(codigo_familia: str) -> dict | None:
    """Una familia por su código (ej. 'FAM-001'), con la lista de sus estudiantes en 'estudiantes'."""
    fam = _uno("SELECT * FROM boveda_academico_familias WHERE codigo_familia = ?", (codigo_familia,))
    if fam:
        fam["estudiantes"] = _leer(
            "SELECT * FROM boveda_academico_estudiantes WHERE codigo_familia = ? ORDER BY nombres",
            (codigo_familia,))
    return fam


def grados() -> list[dict]:
    """Todos los grados con su director de grupo."""
    return _leer("SELECT * FROM boveda_academico_grados ORDER BY codigo")


def facturas_pendientes(codigo_familia: str | None = None) -> list[dict]:
    """Facturas de pensión no pagadas (pendientes o vencidas), opcionalmente de una familia."""
    sql = "SELECT * FROM boveda_academico_facturacion WHERE estado <> 'pagada'"
    params: tuple = ()
    if codigo_familia:
        sql += " AND codigo_familia = ?"
        params = (codigo_familia,)
    return _leer(sql + " ORDER BY fecha_vencimiento, factura", params)


# ---------- contable ----------

def terceros(tipo: str | None = None, solo_activos: bool = True) -> list[dict]:
    """Terceros del sistema contable; `tipo` = 'proveedor' o 'cliente'."""
    sql = "SELECT * FROM boveda_contable_terceros WHERE 1 = 1"
    params: list = []
    if tipo:
        sql += " AND tipo = ?"
        params.append(tipo)
    if solo_activos:
        sql += " AND activo = 1"
    return _leer(sql + " ORDER BY razon_social", tuple(params))


def tercero(nit: str) -> dict | None:
    """Un tercero por NIT o documento (sin dígito de verificación)."""
    return _uno("SELECT * FROM boveda_contable_terceros WHERE nit = ?", (nit,))


def movimientos(nit: str | None = None, desde: str | None = None, hasta: str | None = None) -> list[dict]:
    """Movimientos contables, filtrables por tercero y por fechas 'AAAA-MM-DD' (incluidas)."""
    sql = "SELECT * FROM boveda_contable_movimientos WHERE 1 = 1"
    params: list = []
    if nit:
        sql += " AND nit_tercero = ?"
        params.append(nit)
    if desde:
        sql += " AND fecha >= ?"
        params.append(desde)
    if hasta:
        sql += " AND fecha <= ?"
        params.append(hasta)
    return _leer(sql + " ORDER BY fecha, comprobante", tuple(params))


# ---------- transporte ----------

def rutas() -> list[dict]:
    """Rutas con conductor, monitor y capacidad."""
    return _leer("SELECT * FROM boveda_transporte_rutas ORDER BY ruta")


def paraderos(ruta: str) -> list[dict]:
    """Paraderos de una ruta en orden de recorrido, con el estudiante que recoge."""
    return _leer("SELECT * FROM boveda_transporte_paraderos WHERE ruta = ? ORDER BY orden", (ruta,))


def ruta_de_estudiante(codigo_estudiante: str) -> dict | None:
    """Ruta y paradero de un estudiante, o None si no usa transporte."""
    return _uno(
        "SELECT p.*, r.nombre AS nombre_ruta, r.conductor, r.placa, r.monitor"
        " FROM boveda_transporte_paraderos p JOIN boveda_transporte_rutas r ON r.ruta = p.ruta"
        " WHERE p.codigo_estudiante = ?",
        (codigo_estudiante,),
    )


# ---------- m365 ----------

def persona_por_correo(correo: str) -> dict | None:
    """Cuenta del personal en el directorio (nombre, cargo, departamento, habilitada…)."""
    return _uno("SELECT * FROM boveda_m365_cuentas WHERE correo = ?", (correo.strip().lower(),))


def cuentas_habilitadas(area: str | None = None) -> list[dict]:
    """Cuentas habilitadas del personal, opcionalmente de un área (ej. 'academico')."""
    sql = "SELECT * FROM boveda_m365_cuentas WHERE habilitada = 1"
    params: tuple = ()
    if area:
        sql += " AND area = ?"
        params = (area,)
    return _leer(sql + " ORDER BY nombre", params)


def miembros_de_grupo(correo_grupo: str) -> list[dict]:
    """Miembros de un grupo (ej. 'directivos@prueba-colegio.test') con su nombre y cargo."""
    return _leer(
        "SELECT g.miembro AS correo, c.nombre, c.cargo FROM boveda_m365_grupos g"
        " LEFT JOIN boveda_m365_cuentas c ON c.correo = g.miembro"
        " WHERE g.correo_grupo = ? ORDER BY c.nombre",
        (correo_grupo,),
    )


# ---------- crm ----------

def prospectos(etapa: str | None = None, anio_ingreso: str | None = None) -> list[dict]:
    """Prospectos de admisiones, filtrables por etapa y año de ingreso."""
    sql = "SELECT * FROM boveda_crm_prospectos WHERE 1 = 1"
    params: list = []
    if etapa:
        sql += " AND etapa = ?"
        params.append(etapa)
    if anio_ingreso:
        sql += " AND anio_ingreso = ?"
        params.append(anio_ingreso)
    return _leer(sql + " ORDER BY fecha_creacion DESC", tuple(params))
