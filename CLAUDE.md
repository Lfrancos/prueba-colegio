# Instrucciones para Claude Code

Plataforma de prueba de un colegio: portal Flask (`app/`), una herramienta por área (`areas/<clave>/`) y bóveda (`boveda/`). Todo con datos inventados.

- Habla en español, claro y sin jerga. Quien te pide cambios suele no ser programador.
- Antes de cambiar algo, revisa en qué rama estás. Nunca trabajes en `main` ni en `area/*`: crea o usa la subrama de la persona (`<area>/<nombre>-<tema>`).
- Toca solo la carpeta del área de quien pide. Si el cambio necesita `app/`, `boveda/`, `.github/` o una migración, dilo y propón que lo revise Tecnología.
- Contrato de un área: `areas/LEEME.md`. Estilos: solo las clases de `app/static/estilo.css`.
- Toda escritura deja huella con `db.registrar(...)`. Permisos con `@requiere(area, nivel)`.
- Antes de subir: `python scripts/revisar_repo.py` y `python -m pytest`. Nunca datos reales ni claves.
- Para subir: commit con mensaje en español, push de la subrama y Pull Request hacia `area/<area>`.
- Flujo completo: `docs/FLUJO-DE-RAMAS.md`.
