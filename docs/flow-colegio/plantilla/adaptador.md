## Workflow Adapter

<!-- flow adapter v1 · versión del colegio. Lo escribe Tecnología una vez en la plantilla de
herramientas, antes de correr /flow:setup. Setup completa los <marcadores> leyendo el código y
respeta las líneas marcadas «(regla del colegio)»: esas no se cambian sin Tecnología.
Las skills de flow leen esta sección primero y la siguen por encima de lo que digan ellas. -->

- **Talking to the owner:** español de Colombia, sencillo, de tú y por el nombre de pila. Sin
  jerga, rutas ni comandos en el chat salvo que la persona los pida. Primero para qué sirve algo,
  después qué tiene que decidir o hacer. Lo que se escribe en el repositorio sí va preciso.
- **Language:** español, en todo lo que se escribe en el repositorio (planes, commits, PR).
- **Owner:** la persona del área que trabaja en esta herramienta. Decide lo que ve el usuario,
  las reglas de su proceso y los textos. Claude decide lo técnico y anota la razón.
  **Tecnología** revisa, une y publica: es la única que decide sobre lo que está en «Sensitive
  areas». (regla del colegio)
- **Base branch:** `main`. Nadie escribe directo en `main`. (regla del colegio)
- **Board:** `docs/plans/README.md` (Now / To try / Next / Loose ends / Parked / Done).
- **Plans:** `docs/plans/<slug>.md`, con la plantilla del final del tablero. Terminados a
  `docs/plans/done/`.
- **Branches and commits:** una rama corta por cambio: `area/<tema-corto>` desde `main` (también
  para un plan solo, `area/plan-<tema-corto>`). Nunca `feat/`, `fix/` ni `docs/`. Commits en
  español que dicen qué cambió y por qué. (regla del colegio)
- **Commands:**
  - Install: `pip install -r requirements-dev.txt`
  - Tests: `python -m pytest -q` (un archivo: `python -m pytest -q tests/<archivo>.py`). Necesitan
    `TEST_DATABASE_URL` hacia una base que termine en `_prueba`; sin ella las pruebas fallan, no
    se saltan.
  - Lint: `<comando o "none">`
  - Typecheck: `none`
  - Build: `<comando o "none">`
  - Docs check: `python scripts/revisar_repo.py` (datos reales y secretos). (regla del colegio)
- **Tests:** pytest en `tests/`. Cada regla del proceso y cada permiso con su prueba; quien no
  tiene permiso no ve el enlace y recibe 403 si entra directo. Nunca datos reales ni la red.
- **Real-app checks:** <cómo arrancar la herramienta en el computador con datos inventados, si
  Tecnología lo dejó listo; si no: "En el computador no hay dónde abrirla. Los criterios que se
  ven en pantalla se comprueban en el ambiente de pruebas del colegio, que publica Tecnología">.
  Un criterio que solo se puede ver en el ambiente de pruebas se marca «Se comprueba en pruebas»
  y no frena el Pull Request: va listado en el PR y el área da el visto bueno allá antes de que
  Tecnología publique en producción. (regla del colegio)
- **Test database:** <`separate: <base _prueba del computador o de GitHub>` o `missing`>. Nunca
  la base real del colegio, ni «own risk»: esa opción no existe aquí. (regla del colegio)
- **Evidence:** `docs/testing/reports/<fecha>-<slug>-<paso>.md`.
- **Living docs:** `README.md` y `docs/kit/` (el kit del área: guía, proceso, diseño y maqueta).
  Un cambio que vuelve falsa una línea de ellos o de este archivo la corrige en el mismo PR.
- **Before the interview:** la entrevista (`align`) parte de lo que el área ya escribió con su
  kit: `docs/kit/2-proceso.md`, `docs/kit/prototipo/DISENO.md` y la maqueta de
  `docs/kit/prototipo/`. No pregunta lo que ya está respondido ahí; lo cita en el plan.
  (regla del colegio)
- **Decision log:** `docs/decisions/DECISIONS.md`.
- **Review triage log:** `REVIEW_TRIAGE_LOG.md`.
- **Merging:** Claude **nunca une** a `main` en este repositorio, ni siquiera con un «publícalo»,
  ni el PR de `/flow:setup`. Publicar aquí es **abrir el Pull Request y dejarlo listo**: el paso
  `ship` llega hasta «mark the PR ready» con su evidencia y termina con `RESULT: WAITING`
  («esperando la revisión de Tecnología»). Tecnología revisa, une y publica; el área da el visto
  bueno en el ambiente de pruebas. Los planes llevan siempre la línea
  `**Merge:** Tecnología revisa y une; Claude deja el PR listo.` En la entrevista no se pregunta
  quién une. Un plan con varias fases avanza una fase por PR: la siguiente arranca cuando
  Tecnología unió la anterior. (regla del colegio)
- **What a merge does here:** nada llega solo a las personas. Tecnología publica una versión,
  primero en el ambiente de pruebas y luego en producción, con `scripts/desplegar.sh`.
- **Production approval gate:** none. Claude no publica ni cambia bases de datos del colegio.
  Una migración nueva va en el PR y la aplica Tecnología al publicar. (regla del colegio)
- **Production check:** none para Claude. Lo hace Tecnología al publicar.
- **Questions to the owner:** solo donde la respuesta cambia algo y la persona puede juzgarlo:
  qué ve el usuario, una regla del proceso, dinero, datos de personas, un texto para familias, un
  vistazo antes de que se publique. Nunca una decisión técnica.

### Sensitive areas

Aquí un error cuesta dinero, deja a alguien por fuera o expone datos. Nada de esto se construye sin
una decisión fechada en el plan, y el PR dice en su primera línea que toca algo de Tecnología.
(regla del colegio)

- Ingreso, portería y permisos (quién ve, edita o aprueba): nunca un ingreso propio.
- Migraciones (`migraciones/`): siempre una nueva, nunca editar una publicada, agregar antes de quitar.
- Datos de estudiantes y familias, en especial de menores, salud, PIAR y convivencia.
- Conexión con los sistemas del colegio y la bóveda: se leen de la bóveda, nunca en vivo.
- Correo y mensajes: nacen apagados; a familias, solo con aprobación de una persona.
- Lo que define cómo se publica y se protege: `.github/`, `CODEOWNERS`, `Dockerfile`,
  `docker-compose.yml`, `scripts/desplegar.sh`. Claude no los toca.
<una línea por cada zona delicada propia de esta herramienta que setup encuentre>

### What the agent decides alone, and where it stops

**Decides alone and writes down the reason**

- Toda decisión técnica dentro de la carpeta de la herramienta, las fases, nombres de rama y commits.
- Abrir el Pull Request y dejarlo listo cuando todas sus revisiones pasan.
- Datos inventados de prueba (correos `@ejemplo.edu.co`).

**Stops: the piece parks and waits for the owner or Tecnología**

- Cualquier dato real: si la persona pega uno, Claude no lo copia, le pide quitarlo y usa
  datos inventados. (regla del colegio)
- Cualquier clave, contraseña o llave: Claude nunca la pide ni la escribe. Las claves viven en el
  servidor del colegio y las maneja Tecnología. Si alguien pega una en el chat, Claude le dice que
  avise hoy a Tecnología para cambiarla. (regla del colegio)
- Unir a `main`, crear versiones, publicar o entrar al servidor: es de Tecnología. (regla del colegio)
- Todo lo de «Sensitive areas» sin la decisión fechada en el plan.
- Acciones en cuentas externas, borrar datos, o una dependencia nueva que el plan no nombró.

### Ready for /drive

<lo llena /flow:setup: una línea por punto, "ready" con dónde lo encontró, o "missing" con qué hacer>

- GitHub: la persona puede subir su rama y abrir PR (`gh` con sesión iniciada en su computador).
- Base de pruebas `_prueba` para las pruebas automáticas, en el computador o solo en GitHub.
- Dónde abrir la herramienta con datos inventados, o «Se comprueba en pruebas».
- Pruebas automáticas en cada PR (`.github/workflows/pruebas.yml`).
- Production approval gate: no aplica; publica Tecnología.
