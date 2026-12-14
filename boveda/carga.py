"""Carga nocturna de la bóveda.

Cada noche cada sistema del colegio deja sus exportes en `boveda/fuentes/<fuente>/<tabla>.csv`
(separados por punto y coma). Esta tarea los copia a las tablas `boveda_<fuente>_<tabla>`.

Por cada archivo:
1. Lee el CSV y valida que traiga las columnas esperadas (`esquema.FUENTES`) y que ninguna fila esté rota.
2. Reemplaza el contenido de su tabla en UNA transacción. Si algo falla, la transacción se
   deshace y la copia anterior queda intacta: las herramientas siguen leyendo los datos de ayer.
3. Anota la carga en `boveda_cargas` y deja huella en `registro_cambios` (área "boveda").

Uso nocturno (cron):  python -m boveda.carga            # todas las fuentes
                      python -m boveda.carga academico  # solo una
"""
from __future__ import annotations

import csv
import sys
from datetime import datetime
from pathlib import Path

from flask import current_app

from app import db

from .esquema import FUENTES, nombre_tabla  # noqa: F401  (se reexportan)

CARPETA_FUENTES = Path(__file__).resolve().parent / "fuentes"


class ArchivoInvalido(Exception):
    """El exporte no trae lo que esperamos: no se carga y la copia anterior se queda."""


def _ahora() -> str:
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def leer_archivo(ruta: Path, columnas: list[str]) -> list[tuple]:
    """Lee y valida un exporte. Devuelve las filas en el orden de `columnas` (vacío -> NULL)."""
    if not ruta.exists():
        raise ArchivoInvalido(f"No llegó el archivo {ruta.name}")
    try:
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            lector = csv.reader(f, delimiter=";")
            encabezado = [c.strip().lower() for c in next(lector, [])]
            faltan = [c for c in columnas if c not in encabezado]
            if faltan:
                raise ArchivoInvalido(f"Faltan columnas: {', '.join(faltan)}")
            posiciones = [encabezado.index(c) for c in columnas]
            filas = []
            for campos in lector:
                if not campos or all(not c.strip() for c in campos):
                    continue  # línea en blanco
                if len(campos) != len(encabezado):
                    raise ArchivoInvalido(
                        f"Línea {lector.line_num}: trae {len(campos)} campos y se esperaban {len(encabezado)}")
                filas.append(tuple((campos[i].strip() or None) for i in posiciones))
    except UnicodeDecodeError as e:
        raise ArchivoInvalido(f"El archivo no está en UTF-8 ({e.reason})") from e
    except csv.Error as e:
        raise ArchivoInvalido(f"CSV ilegible: {e}") from e
    if not filas:
        raise ArchivoInvalido("El archivo llegó vacío")
    return filas


def cargar_tabla(fuente: str, tabla: str, carpeta: Path) -> dict:
    """Carga un archivo en su tabla. Nunca lanza: devuelve el resultado y lo deja anotado."""
    columnas = FUENTES[fuente]["tablas"][tabla]
    archivo = f"{tabla}.csv"
    destino = nombre_tabla(fuente, tabla)
    resultado = {"fuente": fuente, "tabla": tabla, "archivo": archivo, "filas": 0,
                 "inicio": _ahora(), "fin": None, "estado": "ok", "mensaje": ""}
    try:
        filas = leer_archivo(carpeta / fuente / archivo, columnas)
        marcas = ", ".join("?" for _ in columnas)
        with db.conectar() as conn:  # una transacción: o queda todo lo nuevo o todo lo de antes
            conn.execute(f"DELETE FROM {destino}")
            conn.executemany(f"INSERT INTO {destino} ({', '.join(columnas)}) VALUES ({marcas})", filas)
            resultado.update(filas=len(filas), fin=_ahora(), mensaje=f"{len(filas)} filas copiadas")
            _anotar(conn, resultado)
            db.registrar(conn, "boveda", "carga", f"{fuente}/{archivo}: {len(filas)} filas")
    except Exception as e:  # noqa: BLE001  una fuente rota no detiene las demás
        resultado.update(filas=0, fin=_ahora(), estado="error", mensaje=str(e) or e.__class__.__name__)
        with db.conectar() as conn:
            _anotar(conn, resultado)
            db.registrar(conn, "boveda", "carga_fallida",
                         f"{fuente}/{archivo}: {resultado['mensaje']} (se conserva la copia anterior)")
    return resultado


def _anotar(conn, r: dict) -> None:
    conn.execute(
        "INSERT INTO boveda_cargas (fuente, tabla, archivo, filas, inicio, fin, estado, mensaje)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (r["fuente"], r["tabla"], r["archivo"], r["filas"], r["inicio"], r["fin"], r["estado"], r["mensaje"]),
    )


def carga_nocturna(fuentes: list[str] | str | None = None, carpeta: Path | str | None = None) -> list[dict]:
    """Copia las fuentes pedidas (todas si `fuentes` es None). Requiere contexto de app.

    `carpeta` permite leer los exportes de otro lado (pruebas, o la carpeta donde el servidor
    deja los archivos); si no se da, se usa `BOVEDA_FUENTES` de la configuración o `boveda/fuentes`.
    Devuelve un dict por archivo: fuente, tabla, archivo, filas, inicio, fin, estado, mensaje.
    """
    if isinstance(fuentes, str):
        fuentes = [fuentes]
    pedidas = list(fuentes) if fuentes else list(FUENTES)
    desconocidas = [f for f in pedidas if f not in FUENTES]
    if desconocidas:
        raise ValueError(f"Fuentes desconocidas: {', '.join(desconocidas)}")
    carpeta = Path(carpeta or current_app.config.get("BOVEDA_FUENTES") or CARPETA_FUENTES)
    return [cargar_tabla(fuente, tabla, carpeta)
            for fuente in pedidas for tabla in FUENTES[fuente]["tablas"]]


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        resultados = carga_nocturna(sys.argv[1:] or None)
    for r in resultados:
        print(f"{r['estado'].upper():5} {r['fuente']}/{r['archivo']}: {r['mensaje']}")
    sys.exit(1 if any(r["estado"] == "error" for r in resultados) else 0)
