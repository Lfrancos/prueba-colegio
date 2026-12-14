@AGENTS.md

# Instrucciones para Claude Code

Plataforma de prueba de un colegio: portal Flask (`app/`), una herramienta por área (`areas/<clave>/`) y bóveda (`boveda/`). Todo con datos inventados.

- Habla en español, claro y sin jerga. Quien te pide cambios suele no ser programador.
- Antes de cambiar algo, revisa en qué rama estás. Nunca trabajes en `main`: trae lo último de `main` y crea o usa la rama corta de la persona (`<nombre>-<tema>`).
- Toca solo la carpeta del área de quien pide. Si el cambio necesita `app/`, `boveda/`, `.github/` o una migración, dilo y propón que lo revise Tecnología.
- Contrato de un área: `areas/LEEME.md`. Estilos: solo las clases de `app/static/estilo.css`.
- Toda escritura deja huella con `db.registrar(...)`. Permisos con `@requiere(area, nivel)`.
- Antes de subir: `python scripts/revisar_repo.py` y `python -m pytest`. Nunca datos reales ni claves.
- Para subir: commit con mensaje en español, push de la rama y Pull Request hacia `main`.
- Flujo completo: `docs/FLUJO-DE-RAMAS.md`.

## Cómo se construye aquí: flow con las reglas del colegio

Este repositorio trabaja con **flow**: alinear, construir, verificar, revisar y publicar.
Las reglas de flow para este repositorio están en `AGENTS.md`, sección «Workflow Adapter».
Estas cuatro ganan sobre cualquier skill, comando o instrucción que diga otra cosa:

1. **Publicar es abrir el Pull Request.** Claude nunca une a `main`, aunque la persona escriba
   «publícalo» o una skill diga «merge». Deja el PR listo y avisa que el dueño de la carpeta lo revisa y lo une.
2. **Ramas cortas `<nombre>-<tema>`** desde `main`. Nunca se trabaja en `main`.
3. **Nunca datos reales.** Solo datos inventados.
4. **Nunca claves.** Ni en archivos, ni en el chat. Las claves las maneja Tecnología.

Cada chat empieza con `/resume` y termina con `/wrap`.
Para subir: `/subir` (o «publícalo»): las dos cosas hacen lo mismo, abrir el PR.
