"""Reglas de la conciliación bancaria, sin Flask ni base de datos (fáciles de probar).

Convención de signos: positivo = entra dinero a la cuenta, negativo = sale.
- Extracto: crédito del banco (+), débito del banco (-).
- Libro: débito a la cuenta de bancos (+), crédito (-).
"""
from __future__ import annotations

from datetime import date

VENTANA_DIAS = 3

REGLAS = {
    "referencia": "Referencia exacta y mismo valor",
    "valor_fecha": f"Mismo valor y fecha a ±{VENTANA_DIAS} días",
    "manual": "Cruce manual",
}


def _ref(texto: str | None) -> str:
    return (texto or "").strip().upper()


def _dias(a: str, b: str) -> int:
    return abs((date.fromisoformat(a) - date.fromisoformat(b)).days)


def cruzar(extracto: list[dict], libro: list[dict], ventana: int = VENTANA_DIAS) -> list[tuple[int, int, str]]:
    """Propone parejas (id_extracto, id_libro, regla) entre líneas pendientes.

    Regla 1 · referencia: misma referencia (no vacía) y mismo valor.
    Regla 2 · valor_fecha: mismo valor y fechas a `ventana` días o menos, solo si hay un único
    candidato en cada lado. Si hay dos o más, queda para revisión: nunca se cruza a la fuerza.
    Cada línea entra en una sola pareja.
    """
    parejas: list[tuple[int, int, str]] = []
    libres_libro = {m["id"]: m for m in libro}
    libres_ext = {e["id"]: e for e in extracto}

    # Regla 1: referencia exacta y valor.
    for e in sorted(extracto, key=lambda x: (x["fecha"], x["id"])):
        ref = _ref(e.get("referencia"))
        if not ref:
            continue
        candidatos = [m for m in libres_libro.values()
                      if _ref(m.get("referencia")) == ref and m["valor"] == e["valor"]]
        if candidatos:
            m = min(candidatos, key=lambda x: (_dias(x["fecha"], e["fecha"]), x["id"]))
            parejas.append((e["id"], m["id"], "referencia"))
            del libres_libro[m["id"]]
            del libres_ext[e["id"]]

    # Regla 2: valor y fecha con ventana, sin ambigüedad.
    def candidatos_de(linea, lado):
        return [x for x in lado.values()
                if x["valor"] == linea["valor"] and _dias(x["fecha"], linea["fecha"]) <= ventana]

    for e in sorted(libres_ext.values(), key=lambda x: (x["fecha"], x["id"])):
        candidatos = candidatos_de(e, libres_libro)
        if len(candidatos) != 1:
            continue
        m = candidatos[0]
        if len(candidatos_de(m, libres_ext)) != 1:
            continue
        parejas.append((e["id"], m["id"], "valor_fecha"))
        del libres_libro[m["id"]]
        del libres_ext[e["id"]]
    return parejas


def clasificar_banco(descripcion: str, valor: int) -> str:
    """Tipo de partida conciliatoria para una línea del banco que no está en libros."""
    d = (descripcion or "").upper()
    if "GMF" in d or "4X1000" in d or "GRAVAMEN" in d:
        return "GMF 4x1000 sin registrar"
    if "COMISION" in d or "COMISIÓN" in d:
        return "Comisión bancaria sin registrar"
    if "INTERES" in d:
        return "Intereses sin registrar"
    if valor > 0:
        return "Consignación sin identificar"
    return "Débito del banco por revisar"


def clasificar_libro(comprobante: str, valor: int) -> str:
    """Tipo de partida conciliatoria para un movimiento de libros que el banco no muestra."""
    if (comprobante or "").upper() == "CH" and valor < 0:
        return "Cheque en tránsito"
    if valor > 0:
        return "Consignación en tránsito"
    return "Pago registrado no cobrado por el banco"


def cuadre(saldo_banco: int, saldo_libro: int, pendientes_banco: list[dict], pendientes_libro: list[dict]) -> dict:
    """Saldo en libros + lo que el banco tiene y libros no − lo que libros tiene y el banco no = saldo del banco.

    `sin_explicar` debe ser 0 para poder cerrar.
    """
    suma_banco = sum(p["valor"] for p in pendientes_banco)
    suma_libro = sum(p["valor"] for p in pendientes_libro)
    diferencia = saldo_banco - saldo_libro
    explicada = suma_banco - suma_libro
    return {
        "saldo_banco": saldo_banco,
        "saldo_libro": saldo_libro,
        "diferencia": diferencia,
        "suma_pendientes_banco": suma_banco,
        "suma_pendientes_libro": suma_libro,
        "explicada": explicada,
        "sin_explicar": diferencia - explicada,
    }


def cop(valor: int | None) -> str:
    """1234567 -> '$ 1.234.567'; -35700 -> '-$ 35.700'."""
    if valor is None:
        return ""
    signo = "-" if valor < 0 else ""
    return f"{signo}$ {abs(int(valor)):,}".replace(",", ".")
