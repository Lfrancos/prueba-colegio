"""Descubre las herramientas de área en la carpeta `areas/`.

Cada área es un paquete Python con:
- `AREA`: dict con clave, nombre, descripcion, lider (texto) y orden (número).
- `bp`: un Blueprint de Flask. El portal lo monta en /<clave>.
- `sembrar(conn)`: carga sus datos inventados (de `areas/<clave>/datos/`).
- `migraciones/*.sql`: sus tablas, con prefijo `<clave>_`.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any, Callable

from .db import RAIZ, area_activa


@dataclass
class Area:
    clave: str
    nombre: str
    descripcion: str
    lider: str
    orden: int
    bp: Any
    sembrar: Callable | None


def cargar_areas() -> list[Area]:
    areas = []
    for carpeta in sorted((RAIZ / "areas").iterdir()):
        if not (carpeta / "__init__.py").exists() or not area_activa(carpeta.name):
            continue
        modulo = importlib.import_module(f"areas.{carpeta.name}")
        info = modulo.AREA
        areas.append(Area(clave=info["clave"], nombre=info["nombre"], descripcion=info["descripcion"],
                          lider=info.get("lider", ""), orden=info.get("orden", 99),
                          bp=modulo.bp, sembrar=getattr(modulo, "sembrar", None)))
    return sorted(areas, key=lambda a: a.orden)
