# Reglas del repositorio para agentes

Plataforma de prueba de un colegio, con datos inventados: portal Flask (`app/`), una herramienta
por área (`areas/<clave>/`) y bóveda (`boveda/`). Las reglas de siempre están en `CLAUDE.md`,
`areas/LEEME.md` y `docs/FLUJO-DE-RAMAS.md`; aquí va lo que necesita flow.


## The Stack

- Python 3.11+ y Flask (`pyproject.toml`, `requirements.txt`). SQLite local en
  `instancia/colegio.db` (en Vercel, `/tmp/colegio.db`), con datos inventados de `areas/*/datos/`.
- Cada área es un Blueprint que el portal descubre solo (`app/areas.py`); tablas con prefijo
  `<clave>_` en `areas/<clave>/migraciones/`.


## Commands

- Instalar: `pip install -r requirements-dev.txt`
- Arrancar: `flask --app app.wsgi run --debug` → http://127.0.0.1:5000
- Datos inventados desde cero: `python -m scripts.sembrar`
- Pruebas: `python -m pytest -q` (90 pruebas, unos 8 segundos el 14 dic 2026)
- Datos reales y secretos: `python scripts/revisar_repo.py`


## Critical rules

- Permisos con `@requiere(area, nivel)` (`app/permisos.py`), por ejemplo en
  `areas/compras/rutas.py`.
- Toda escritura deja huella con `db.registrar(conn, ...)` en la misma conexión.
- Estilos: solo las clases de `app/static/estilo.css`.
- Solo datos inventados: correos `@prueba-colegio.test` o `@ejemplo.com`.


## Workflow Adapter

<!-- flow adapter v1 · versión del colegio, instalada desde docs/flow-colegio/plantilla/adaptador.md
y completada para este repositorio el 14 dic 2026. Las líneas «(regla del colegio)» no se cambian
sin Tecnología. Las skills de flow leen esta sección primero y la siguen por encima de lo suyo. -->

- **Talking to the owner:** español de Colombia, sencillo, de tú y por el nombre de pila. Sin
  jerga, rutas ni comandos en el chat salvo que la persona los pida. Primero para qué sirve algo,
  después qué tiene que decidir o hacer. Lo que se escribe en el repositorio sí va preciso.
- **Language:** español, en todo lo que se escribe en el repositorio (planes, commits, PR).
- **Owner:** la persona del área que pide el cambio. Decide lo que ve el usuario, las reglas de
  su proceso y los textos. Claude decide lo técnico y anota la razón. El dueño de la carpeta en
  `.github/CODEOWNERS` (líder del área o Tecnología) revisa y une. (regla del colegio)
- **Base branch:** `main`. Nadie escribe directo en `main`. (regla del colegio)
- **Board:** `docs/plans/README.md` (Now / To try / Next / Loose ends / Parked / Done).
- **Plans:** `docs/plans/<slug>.md`, con la plantilla del final del tablero. Terminados a
  `docs/plans/done/`.
- **Branches and commits:** una rama corta por persona y tema, `<nombre>-<tema>` desde `main`
  (por ejemplo `camilo-proveedores`; un plan solo, `<nombre>-plan-<tema>`), como dice
  `CLAUDE.md`. Nunca `feat/`, `fix/` ni `docs/`. Commits en español que dicen qué cambió y por
  qué, con el área al inicio («Compras: …»). (regla del colegio)
- **Commands:**
  - Install: `pip install -r requirements-dev.txt`
  - Tests: `python -m pytest -q` (un archivo: `python -m pytest -q areas/<clave>/tests/test_<clave>.py`)
  - Lint: none
  - Typecheck: none
  - Build: none
  - Docs check: `python scripts/revisar_repo.py` (datos reales y secretos). (regla del colegio)
- **Tests:** pytest; `tests/` para el portal y `areas/<clave>/tests/` por área (`pyproject.toml`).
  `conftest.py` crea una base SQLite temporal con los datos inventados. Cada regla del proceso y
  cada permiso con su prueba. Nunca datos reales ni la red.
- **Real-app checks:** `flask --app app.wsgi run --debug` en http://127.0.0.1:5000, sobre la
  SQLite local `instancia/colegio.db` con datos inventados (se rehace con
  `python -m scripts.sembrar`). Para entrar se elige una persona inventada en `/ingreso`: Tomás
  Ibáñez ve todo; Carolina Mejía es líder de Compras; Camilo Restrepo crea órdenes; Pablo Núñez
  solo pide. Nunca el link público de Vercel.
- **Test database:** separate: la SQLite local `instancia/colegio.db`, solo datos inventados. No
  existe una base real en este repositorio. (regla del colegio)
- **Evidence:** `docs/testing/reports/<fecha>-<slug>-<paso>.md`.
- **Living docs:** `README.md`, `areas/LEEME.md` y `docs/FLUJO-DE-RAMAS.md`. Un cambio que vuelve
  falsa una línea de ellos o de este archivo la corrige en el mismo PR.
- **Before the interview:** si el área tiene un kit en `docs/kit/` (proceso, diseño, maqueta), la
  entrevista (`align`) parte de ahí y no pregunta lo que ya está respondido. (regla del colegio)
- **Decision log:** `docs/decisions/DECISIONS.md`.
- **Review triage log:** `REVIEW_TRIAGE_LOG.md`.
- **Merging:** Claude **nunca une** a `main` en este repositorio, ni siquiera con un «publícalo»,
  ni el PR de `/flow:setup`. Publicar aquí es **abrir el Pull Request y dejarlo listo**: el paso
  `ship` llega hasta «mark the PR ready» con su evidencia y termina con `RESULT: WAITING`
  («esperando la revisión del dueño»). El dueño de la carpeta revisa y une. Los planes llevan
  siempre la línea `**Merge:** el dueño de la carpeta revisa y une; Claude deja el PR listo.` En
  la entrevista no se pregunta quién une. Un plan con varias fases avanza una fase por PR: la
  siguiente arranca cuando la anterior está unida. (regla del colegio)
- **What a merge does here:** unir a `main` publica la demo en Vercel
  (https://prueba-colegio-three.vercel.app) en pocos minutos, con su base inventada en `/tmp`.
- **Production approval gate:** none. No hay base real; Claude no publica.
- **Production check:** none para Claude. Quien une puede abrir el link de Vercel y entrar como
  una persona inventada.
- **Questions to the owner:** solo donde la respuesta cambia algo y la persona puede juzgarlo:
  qué ve el usuario, una regla del proceso, dinero, datos de personas, un texto para familias, un
  vistazo antes de que se publique. Nunca una decisión técnica.

### Sensitive areas

Nada de esto se construye sin una decisión fechada en el plan, y el PR dice en su primera línea que
toca algo de Tecnología. (regla del colegio)

- Portal: ingreso, sesión y permisos (`app/__init__.py`, `app/permisos.py`). Nunca un ingreso propio.
- Migraciones (`app/migraciones/`, `areas/*/migraciones/`): siempre una nueva, nunca editar una publicada.
- La bóveda (`boveda/`): copia nocturna de los sistemas; se lee, no se edita.
- Datos de estudiantes y familias (`areas/matricula/`), aunque sean inventados.
- Lo que protege el repositorio: `.github/` (CODEOWNERS, workflows), `docs/reglas/`. Claude no los toca.
- Carpetas de otras áreas: cada área toca solo la suya.

### What the agent decides alone, and where it stops

**Decides alone and writes down the reason**

- Toda decisión técnica dentro de la carpeta del área, las fases, nombres de rama y commits.
- Abrir el Pull Request y dejarlo listo cuando todas sus revisiones pasan.
- Datos inventados de prueba en `areas/<clave>/datos/`.

**Stops: the piece parks and waits for the owner or Tecnología**

- Cualquier dato real: si la persona pega uno, Claude no lo copia, le pide quitarlo y usa
  datos inventados. (regla del colegio)
- Cualquier clave, contraseña o llave: Claude nunca la pide ni la escribe. Las claves las maneja
  Tecnología. (regla del colegio)
- Unir a `main` o cambiar la configuración de GitHub o de Vercel. (regla del colegio)
- Todo lo de «Sensitive areas» sin la decisión fechada en el plan.
- Una dependencia nueva que el plan no nombró.

### Ready for /drive

Revisado el 14 dic 2026 en una sesión en la nube; en cada computador lo revisa `/drive` al empezar.

- GitHub: ready en la nube (rama y PR desde esta sesión). En el computador de cada persona:
  `gh auth login` con permiso de escritura en el repositorio.
- Base de pruebas: ready, SQLite local con datos inventados (`conftest.py`, `scripts/sembrar.py`).
- Usuario de prueba: ready, personas inventadas en `/ingreso`.
- Dónde abrir la aplicación: ready, `flask --app app.wsgi run --debug`.
- Pruebas automáticas en cada PR: ready (`.github/workflows/pruebas.yml`, `origen.yml`).
- Production approval gate: no aplica; no hay base real.
