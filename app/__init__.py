"""Portal de la plataforma de prueba del colegio.

Qué hace el núcleo (lo mantiene Tecnología):
- Ingreso: en esta versión de prueba eliges una persona inventada. En el colegio se cambia
  por el ingreso con Microsoft 365 (Entra), sin tocar las áreas: ellas solo leen `g.usuario`.
- Permisos: cada persona tiene un nivel por área (ve < edita < aprueba). Tecnología aprueba en todo.
- Áreas: cada carpeta de `areas/` es una herramienta. El portal las descubre solas y les da
  una tarjeta en la página de inicio. Ver `areas/LEEME.md` para el contrato.
- Bóveda: copia nocturna de los sistemas del colegio (inventados aquí). Ver `boveda/`.
"""
from __future__ import annotations

import os
import secrets

from flask import Flask, abort, g, redirect, render_template, request, session, url_for

from . import db
from .areas import cargar_areas
from .permisos import Usuario, cargar_usuario, requiere  # noqa: F401  (las áreas importan de aquí)

RUTAS_PUBLICAS = {"salud", "static", "ingreso", "entrar"}


def _clave_por_defecto(en_vercel: bool) -> str:
    """En Vercel hay varias instancias: todas necesitan la misma clave o la sesión se pierde.
    Para la demo se deriva del proyecto; en el colegio se configura SECRET_KEY de verdad."""
    if en_vercel:
        base = os.environ.get("VERCEL_PROJECT_ID") or os.environ.get("VERCEL_GIT_REPO_SLUG") or "demo"
        return "demo-" + base
    return secrets.token_urlsafe(32)


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    en_vercel = bool(os.environ.get("VERCEL"))
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or _clave_por_defecto(en_vercel),
        # En Vercel solo se puede escribir en /tmp: la base se crea ahí con los datos inventados
        # y se reinicia cuando Vercel recicla la instancia. Es una demo, no guarda nada real.
        DB_PATH=os.environ.get("DB_PATH") or ("/tmp/colegio.db" if en_vercel
                                               else str(db.RAIZ / "instancia" / "colegio.db")),
        NOMBRE_COLEGIO="Colegio de Prueba",
        VERSION=os.environ.get("APP_VERSION", "desarrollo"),
    )
    if config:
        app.config.update(config)

    areas = cargar_areas()
    app.config["AREAS"] = areas
    for area in areas:
        app.register_blueprint(area.bp, url_prefix=f"/{area.clave}")

    from boveda import bp as boveda_bp
    app.register_blueprint(boveda_bp, url_prefix="/boveda")

    with app.app_context():
        db.migrar()
        if db.base_vacia():
            from scripts.sembrar import sembrar_todo
            sembrar_todo()

    @app.before_request
    def _porteria():
        if request.endpoint in RUTAS_PUBLICAS or request.endpoint is None:
            return None
        correo = session.get("correo")
        usuario = cargar_usuario(correo) if correo else None
        if usuario is None:
            session.clear()
            return redirect(url_for("ingreso", siguiente=request.path))
        g.usuario = usuario
        return None

    @app.context_processor
    def _contexto():
        return {
            "usuario": g.get("usuario"),
            "areas": app.config["AREAS"],
            "colegio": app.config["NOMBRE_COLEGIO"],
            "version": app.config["VERSION"],
        }

    @app.get("/salud")
    def salud():
        return {"estado": "ok", "version": app.config["VERSION"]}

    @app.get("/ingreso")
    def ingreso():
        personas = db.todos("SELECT * FROM personas WHERE activa = 1 ORDER BY area, nombre")
        return render_template("ingreso.html", personas=personas,
                               siguiente=request.args.get("siguiente", "/"))

    @app.post("/ingreso")
    def entrar():
        correo = request.form.get("correo", "").strip().lower()
        if cargar_usuario(correo) is None:
            abort(403)
        session.clear()
        session["correo"] = correo
        siguiente = request.form.get("siguiente", "/")
        if not siguiente.startswith("/") or siguiente.startswith("//"):
            siguiente = "/"
        return redirect(siguiente)

    @app.post("/salir")
    def salir():
        session.clear()
        return redirect(url_for("ingreso"))

    @app.get("/")
    def inicio():
        visibles = [a for a in app.config["AREAS"] if g.usuario.nivel_en(a.clave)]
        return render_template("inicio.html", visibles=visibles)

    @app.get("/registro")
    @requiere("tecnologia", "aprueba")
    def registro():
        filas = db.todos("SELECT * FROM registro_cambios ORDER BY id DESC LIMIT 200")
        return render_template("registro.html", filas=filas)

    @app.errorhandler(403)
    def _prohibido(_e):
        return render_template("error.html", titulo="No tienes permiso",
                               mensaje="Tu usuario no tiene acceso a esta pantalla. Si lo necesitas, pídeselo al líder de tu área."), 403

    @app.errorhandler(404)
    def _no_existe(_e):
        return render_template("error.html", titulo="No encontramos esta página",
                               mensaje="Revisa el enlace o vuelve al inicio."), 404

    return app
