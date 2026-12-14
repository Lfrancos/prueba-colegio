"""Revisa que el repositorio no lleve secretos ni datos reales. Corre en cada PR.

Uso: python scripts/revisar_repo.py
Palabras extra prohibidas (por ejemplo el nombre real del colegio) van en la variable
PALABRAS_PROHIBIDAS, separadas por coma, para que no queden escritas en el repositorio.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

PATRONES = {
    "clave o token": re.compile(r"(?i)(password|contrase[ñn]a|secret|token|api[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}"),
    "llave privada": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "correo real": re.compile(r"[\w.+-]+@(?!ejemplo\.com|users\.noreply\.github\.com)[\w-]+(?:\.[\w-]+)*\.(?!test\b)[a-z]{2,}\b"),
    "celular colombiano": re.compile(r"\b3\d{2}[ -]?(?!000)\d{3}[ -]?\d{4}\b"),
}
EXTENSIONES = {".py", ".sql", ".csv", ".html", ".md", ".txt", ".yml", ".yaml", ".toml", ".json", ".env"}


def archivos() -> list[str]:
    salida = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
    return [a for a in salida.splitlines() if os.path.splitext(a)[1] in EXTENSIONES]


def main() -> int:
    extras = [p.strip().lower() for p in os.environ.get("PALABRAS_PROHIBIDAS", "").split(",") if p.strip()]
    hallazgos = []
    for ruta in archivos():
        if ruta == "scripts/revisar_repo.py":
            continue
        with open(ruta, encoding="utf-8", errors="ignore") as f:
            for n, linea in enumerate(f, 1):
                for nombre, patron in PATRONES.items():
                    if patron.search(linea):
                        hallazgos.append(f"{ruta}:{n}: posible {nombre}")
                for palabra in extras:
                    if palabra in linea.lower():
                        hallazgos.append(f"{ruta}:{n}: palabra prohibida")
    if hallazgos:
        print("Se encontraron posibles datos sensibles:\n" + "\n".join(hallazgos))
        return 1
    print("Revisión limpia: sin secretos ni datos reales detectados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
