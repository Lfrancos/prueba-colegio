---
description: Revisa el trabajo, lo sube a GitHub en una rama y abre el Pull Request para Tecnología
---

Ayuda a la persona a subir su trabajo para que Tecnología lo revise. Explica cada paso en una frase,
sin jerga. Si algo falla, para y explica qué hacer; no lo rodees. Nunca unas a `main`.

0. **¿Hay un plan de flow en curso?** Lee `docs/plans/README.md`. Si la rama actual es la de un
   plan de flow (su fila está en «Now»), no sigas esta lista: usa la skill `ship` sobre esa fase.
   `ship` revisa pruebas, evidencia y revisión de código, y con las reglas de `AGENTS.md` termina
   dejando el Pull Request listo para Tecnología. Si `ship` devuelve la pieza a un paso anterior
   (`BACK`), dile a la persona en una frase qué falta y haz ese paso. Si no hay plan, sigue abajo:
   es un cambio suelto.
1. **Rama.** Mira la rama actual (`git branch --show-current`). Si es `main`, crea una rama nueva
   `area/<tema-corto>` con lo que la persona te diga del cambio, y sigue en ella. Nunca subas a `main`.
2. **Qué cambió.** Muestra `git status` en palabras simples: qué archivos son nuevos o cambiaron.
   Si aparece un `.env`, un Excel, un respaldo de base o algo con datos de personas, **para**: eso no se sube.
3. **Revisión de datos y secretos.** Corre `python scripts/revisar_repo.py`. Si encuentra algo, **para**,
   muestra qué y dónde, y ayuda a reemplazarlo por datos inventados. Si era una clave real, dile a la
   persona que avise hoy a Tecnología para cambiarla.
4. **Pruebas.** Si existe `TEST_DATABASE_URL`, corre `python -m pytest -q`. Si fallan, ayuda a arreglarlas
   antes de seguir. Si no hay base de pruebas en este computador, dilo: las pruebas correrán en GitHub y
   Tecnología no unirá el cambio si fallan.
5. **Commit.** Haz un commit con un mensaje en español que diga qué cambió y por qué (una línea corta y,
   si hace falta, un párrafo).
6. **Subir.** `git push -u origin <rama>`.
7. **Pull Request.** Si está instalado GitHub CLI (`gh`), abre el PR con `gh pr create --base main`,
   con un título claro y el cuerpo de `.github/pull_request_template.md` llenado con lo que sabes del cambio
   (marca solo lo que de verdad verificaste). Si no está `gh`, dale a la persona el enlace que muestra
   `git push` para abrirlo en el navegador.
8. **Cierre.** Dile a la persona: «Listo. Tecnología revisa el Pull Request; si pide cambios, los haces en
   esta misma rama y vuelves a usar /subir». Muestra el enlace del PR.
