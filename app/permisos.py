"""Quién puede qué. Una sola reja de permisos para todas las áreas."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import wraps

from flask import abort, g

from . import db

NIVELES = {"ve": 1, "edita": 2, "aprueba": 3}


@dataclass(frozen=True)
class Usuario:
    correo: str
    nombre: str
    cargo: str
    area: str
    es_ti: bool
    niveles: dict = field(default_factory=dict)  # {"compras": "aprueba", ...}

    def nivel_en(self, area: str) -> str | None:
        """Nivel de la persona en un área. Tecnología aprueba en todo."""
        if self.es_ti:
            return "aprueba"
        return self.niveles.get(area)

    def puede(self, area: str, nivel_minimo: str = "ve") -> bool:
        nivel = self.nivel_en(area)
        return nivel is not None and NIVELES[nivel] >= NIVELES[nivel_minimo]

    @property
    def iniciales(self) -> str:
        partes = self.nombre.split()
        return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else "")).upper()


def cargar_usuario(correo: str) -> Usuario | None:
    fila = db.uno("SELECT * FROM personas WHERE correo = ? AND activa = 1", (correo,))
    if fila is None:
        return None
    niveles = {r["area"]: r["nivel"] for r in db.todos("SELECT area, nivel FROM permisos WHERE correo = ?", (correo,))}
    return Usuario(correo=fila["correo"], nombre=fila["nombre"], cargo=fila["cargo"],
                   area=fila["area"], es_ti=bool(fila["es_ti"]), niveles=niveles)


def requiere(area: str, nivel: str = "ve"):
    """Decorador para rutas: `@requiere("compras", "aprueba")`."""
    def decorador(vista):
        @wraps(vista)
        def envuelta(*args, **kwargs):
            if not g.get("usuario") or not g.usuario.puede(area, nivel):
                abort(403)
            return vista(*args, **kwargs)
        return envuelta
    return decorador
