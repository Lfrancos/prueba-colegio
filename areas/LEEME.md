# Áreas

Cada carpeta es la herramienta de un área. El portal la descubre sola: no hay que registrarla en ningún lado.

```
areas/<clave>/
├── __init__.py          AREA, bp y sembrar(conn)
├── rutas.py             las pantallas (Blueprint)
├── migraciones/         001_<clave>.sql: tablas con prefijo <clave>_
├── datos/               CSV inventados, separados por punto y coma
├── templates/<clave>/   pantallas; extienden "base.html" y usan las clases de app/static/estilo.css
└── tests/               test_<clave>.py
```

Reglas:
- Una área solo toca su carpeta. El núcleo (`app/`), la bóveda (`boveda/`) y `.github/` son de Tecnología.
- Permisos con `@requiere("<clave>", "ve" | "edita" | "aprueba")` y `g.usuario.puede(...)`.
- Toda escritura deja huella con `db.registrar(conn, "<clave>", accion, detalle)` en la misma conexión.
- Solo datos inventados. Ningún nombre, documento, correo ni teléfono real.
