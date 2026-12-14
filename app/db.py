"""Base de datos de la app de prueba.

En el computador se usa SQLite (un archivo, sin instalar nada) para que cualquiera pueda
correr la app con datos inventados. En el servidor del colegio la meta es PostgreSQL, como
propone el kit 00; por eso todo el SQL de las migraciones es estándar y sencillo.

Reglas:
- Una conexión por operación (`conectar()` como contexto).
- Toda escritura importante deja huella en `registro_cambios` en la misma transacción.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import current_app, g, has_request_context

RAIZ = Path(__file__).resolve().parent.parent


def ruta_base() -> str:
    return current_app.config["DB_PATH"]


@contextmanager
def conectar():
    conn = sqlite3.connect(ruta_base())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def todos(sql: str, params: tuple | dict = ()) -> list[sqlite3.Row]:
    with conectar() as conn:
        return conn.execute(sql, params).fetchall()


def uno(sql: str, params: tuple | dict = ()) -> sqlite3.Row | None:
    with conectar() as conn:
        return conn.execute(sql, params).fetchone()


def registrar(conn: sqlite3.Connection, area: str, accion: str, detalle: str) -> None:
    """Deja huella de un cambio. Usar dentro de la misma conexión que hizo el cambio."""
    correo = "sistema"
    if has_request_context() and g.get("usuario"):
        correo = g.usuario.correo
    conn.execute(
        "INSERT INTO registro_cambios (area, accion, detalle, correo) VALUES (?, ?, ?, ?)",
        (area, accion, detalle, correo),
    )


def area_activa(nombre: str) -> bool:
    """AREAS_SOLO=compras,matricula carga solo esas áreas (útil para probar una sola)."""
    solo = os.environ.get("AREAS_SOLO", "").strip()
    return not solo or nombre in {a.strip() for a in solo.split(",")}


def archivos_de_migracion() -> list[Path]:
    """Migraciones del núcleo primero; luego bóveda y áreas, en orden alfabético."""
    rutas = sorted((RAIZ / "app" / "migraciones").glob("*.sql"))
    rutas += sorted((RAIZ / "boveda" / "migraciones").glob("*.sql"))
    for carpeta in sorted((RAIZ / "areas").iterdir()):
        if carpeta.is_dir() and area_activa(carpeta.name):
            rutas += sorted((carpeta / "migraciones").glob("*.sql"))
    return rutas


def migrar() -> list[str]:
    """Aplica cada migración una sola vez. Devuelve las que aplicó."""
    Path(ruta_base()).parent.mkdir(parents=True, exist_ok=True)
    aplicadas = []
    with conectar() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS migraciones_aplicadas ("
            " nombre TEXT PRIMARY KEY, aplicada_en TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        hechas = {r["nombre"] for r in conn.execute("SELECT nombre FROM migraciones_aplicadas")}
        for ruta in archivos_de_migracion():
            nombre = str(ruta.relative_to(RAIZ))
            if nombre in hechas:
                continue
            conn.executescript(ruta.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO migraciones_aplicadas (nombre) VALUES (?)", (nombre,))
            aplicadas.append(nombre)
    return aplicadas


def base_vacia() -> bool:
    if not os.path.exists(ruta_base()):
        return True
    fila = uno("SELECT name FROM sqlite_master WHERE type='table' AND name='personas'")
    if not fila:
        return True
    return uno("SELECT COUNT(*) AS n FROM personas")["n"] == 0
