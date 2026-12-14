"""Bóveda: copia nocturna de los sistemas del colegio (versión inventada). Lo construye el módulo de bóveda."""
from flask import Blueprint, render_template

from app.permisos import requiere

bp = Blueprint("boveda", __name__, template_folder="templates")


@bp.get("/")
@requiere("tecnologia", "aprueba")
def inicio():
    return render_template("boveda/inicio.html")
