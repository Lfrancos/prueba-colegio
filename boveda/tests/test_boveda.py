"""Pruebas de la bóveda: carga nocturna, protección de la copia anterior, consultas y permisos."""
import csv
import shutil
import sqlite3

import pytest

from app import db
from boveda import consultas
from boveda.carga import CARPETA_FUENTES, FUENTES, carga_nocturna, nombre_tabla


def _filas_csv(fuente, tabla):
    with open(CARPETA_FUENTES / fuente / f"{tabla}.csv", encoding="utf-8") as f:
        return len(list(csv.DictReader(f, delimiter=";")))


def _contar(fuente, tabla):
    return db.uno(f"SELECT COUNT(*) AS n FROM {nombre_tabla(fuente, tabla)}")["n"]


@pytest.fixture
def copia_fuentes(tmp_path):
    destino = tmp_path / "fuentes"
    shutil.copytree(CARPETA_FUENTES, destino)
    return destino


def test_carga_correcta(app):
    with app.app_context():
        resultados = carga_nocturna()
        assert len(resultados) == sum(len(f["tablas"]) for f in FUENTES.values())
        assert all(r["estado"] == "ok" for r in resultados), resultados
        for fuente, datos in FUENTES.items():
            for tabla in datos["tablas"]:
                esperadas = _filas_csv(fuente, tabla)
                assert 10 <= esperadas <= 70
                assert _contar(fuente, tabla) == esperadas
        ultima = db.uno("SELECT * FROM boveda_cargas WHERE archivo = 'estudiantes.csv' ORDER BY id DESC")
        assert ultima["estado"] == "ok" and ultima["filas"] == _filas_csv("academico", "estudiantes")
        assert db.uno("SELECT COUNT(*) AS n FROM registro_cambios WHERE area = 'boveda' AND accion = 'carga'")["n"] > 0


def test_cargar_dos_veces_no_duplica(app):
    with app.app_context():
        carga_nocturna("academico")
        carga_nocturna("academico")
        assert _contar("academico", "estudiantes") == _filas_csv("academico", "estudiantes")


def test_archivo_corrupto_no_borra_la_copia_anterior(app, copia_fuentes):
    with app.app_context():
        carga_nocturna()
        antes = [dict(f) for f in db.todos("SELECT * FROM boveda_academico_estudiantes ORDER BY codigo")]
        terceros_antes = _contar("contable", "terceros")

        # 1) le falta una columna
        (copia_fuentes / "academico" / "estudiantes.csv").write_text(
            "codigo;nombres\nEST-9999;Fantasma\n", encoding="utf-8")
        # 2) una fila rota a mitad de archivo
        ruta = copia_fuentes / "contable" / "terceros.csv"
        lineas = ruta.read_text(encoding="utf-8").splitlines()
        lineas.insert(5, "900999999;campo suelto")
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        # 3) columnas bien pero clave repetida: falla en la base, a mitad de la transacción
        ruta = copia_fuentes / "transporte" / "rutas.csv"
        lineas = ruta.read_text(encoding="utf-8").splitlines()
        ruta.write_text("\n".join(lineas + [lineas[1]]) + "\n", encoding="utf-8")
        rutas_antes = _contar("transporte", "rutas")

        resultados = {r["archivo"]: r for r in carga_nocturna(carpeta=copia_fuentes)}

        assert resultados["estudiantes.csv"]["estado"] == "error"
        assert "Faltan columnas" in resultados["estudiantes.csv"]["mensaje"]
        assert resultados["terceros.csv"]["estado"] == "error"
        assert resultados["rutas.csv"]["estado"] == "error"
        # lo que estaba bien sí se cargó
        assert resultados["familias.csv"]["estado"] == "ok"
        assert resultados["cuentas.csv"]["estado"] == "ok"
        # y la copia anterior quedó intacta
        assert [dict(f) for f in db.todos("SELECT * FROM boveda_academico_estudiantes ORDER BY codigo")] == antes
        assert _contar("contable", "terceros") == terceros_antes
        assert _contar("transporte", "rutas") == rutas_antes
        fallida = db.uno("SELECT * FROM boveda_cargas WHERE archivo = 'estudiantes.csv' ORDER BY id DESC")
        assert fallida["estado"] == "error" and fallida["filas"] == 0
        assert db.uno("SELECT COUNT(*) AS n FROM registro_cambios WHERE area = 'boveda'"
                      " AND accion = 'carga_fallida'")["n"] == 3


def test_archivo_que_no_llega(app, copia_fuentes):
    with app.app_context():
        (copia_fuentes / "crm" / "prospectos.csv").unlink()
        antes = _contar("crm", "prospectos")
        [r] = carga_nocturna("crm", carpeta=copia_fuentes)
        assert r["estado"] == "error" and "No llegó" in r["mensaje"]
        assert _contar("crm", "prospectos") == antes > 0


def test_fuente_desconocida(app):
    with app.app_context(), pytest.raises(ValueError):
        carga_nocturna(["inventada"])


def test_m365_coincide_con_personas(app):
    with app.app_context():
        for p in db.todos("SELECT * FROM personas"):
            cuenta = consultas.persona_por_correo(p["correo"])
            assert cuenta is not None, p["correo"]
            assert (cuenta["nombre"], cuenta["cargo"], cuenta["area"]) == (p["nombre"], p["cargo"], p["area"])


def test_consultas(app):
    with app.app_context():
        activos = consultas.estudiantes_activos()
        assert activos and all(e["estado"] == "activo" for e in activos)
        e = consultas.estudiante(activos[0]["codigo"])
        assert e["nombre_grado"] and e["acudiente"]
        assert consultas.familia(e["codigo_familia"])["estudiantes"]
        assert all(t["tipo"] == "proveedor" for t in consultas.terceros("proveedor"))
        assert consultas.tercero("900000001")["razon_social"]
        assert consultas.movimientos(desde="2026-11-01", hasta="2026-11-30")
        assert consultas.paraderos("R01")
        assert consultas.miembros_de_grupo("directivos@prueba-colegio.test")
        assert consultas.prospectos()
        assert consultas.facturas_pendientes()
        assert consultas.datos_al("academico")


def test_consultas_son_de_solo_lectura(app):
    with app.app_context(), pytest.raises(sqlite3.OperationalError):
        consultas._leer("DELETE FROM boveda_academico_estudiantes")


def test_tecnologia_ve_la_boveda(entrar):
    c = entrar("tomas.ibanez")
    r = c.get("/boveda/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Cargar ahora" in html and "Sistema académico" in html and "etiqueta verde" in html
    r = c.get("/boveda/academico")
    assert r.status_code == 200 and "boveda_academico_estudiantes" in r.get_data(as_text=True)
    assert c.get("/boveda/inventada").status_code == 404


def test_cargar_ahora(app, entrar):
    c = entrar("tomas.ibanez")
    with app.app_context():
        antes = db.uno("SELECT COUNT(*) AS n FROM boveda_cargas")["n"]
    r = c.post("/boveda/cargar", data={"fuente": "transporte"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/boveda/transporte")
    with app.app_context():
        assert db.uno("SELECT COUNT(*) AS n FROM boveda_cargas")["n"] == antes + 2
        assert db.uno("SELECT correo FROM registro_cambios WHERE area = 'boveda' ORDER BY id DESC")["correo"] \
            == "tomas.ibanez@prueba-colegio.test"


def test_otras_areas_no_ven_la_boveda(entrar):
    c = entrar("pablo.nunez")
    assert c.get("/boveda/").status_code == 403
    assert c.get("/boveda/academico").status_code == 403
    assert c.post("/boveda/cargar").status_code == 403
