"""Carga los datos inventados: personas, permisos, cada área y una primera carga de la bóveda.

Uso: python -m scripts.sembrar   (borra la base local y la vuelve a crear)
"""
from __future__ import annotations

import csv
import os
from pathlib import Path

from flask import current_app

from app import db

RAIZ = db.RAIZ


def leer_csv(ruta: Path) -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sembrar_todo() -> None:
    with db.conectar() as conn:
        for p in leer_csv(RAIZ / "datos" / "personas.csv"):
            conn.execute("INSERT OR REPLACE INTO personas (correo, nombre, cargo, area, es_ti) VALUES (?,?,?,?,?)",
                         (p["correo"], p["nombre"], p["cargo"], p["area"], int(p["es_ti"])))
        for p in leer_csv(RAIZ / "datos" / "permisos.csv"):
            conn.execute("INSERT OR REPLACE INTO permisos (correo, area, nivel) VALUES (?,?,?)",
                         (p["correo"], p["area"], p["nivel"]))
        for area in current_app.config["AREAS"]:
            if area.sembrar:
                area.sembrar(conn)
    from boveda.carga import carga_nocturna
    carga_nocturna()


if __name__ == "__main__":
    from app import create_app
    ruta = os.environ.get("DB_PATH", str(RAIZ / "instancia" / "colegio.db"))
    if os.path.exists(ruta):
        os.remove(ruta)
    create_app()  # migra y siembra porque la base quedó vacía
    print(f"Base creada con datos inventados en {ruta}")
