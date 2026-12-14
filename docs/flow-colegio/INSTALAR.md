# Instalar el flow del colegio

Para: Tecnología (parte A) y cada persona de un área (partes B y C).

No hay que saber programar. Cada paso es un mensaje para pegar en Claude Code. Si Claude pide
permiso para ejecutar algo, lee qué va a hacer: si está dentro de la carpeta del repositorio,
acepta; si dudas, escríbele «explícame qué vas a hacer».


## A. Tecnología: una vez en la plantilla (30 minutos)

Se instala en la plantilla de herramientas. Así cada herramienta nueva que se crea desde la
plantilla ya trae flow, y las áreas no instalan nada. Si ya hay herramientas creadas, repite
los pasos 2 a 5 en cada una.

**1. Ten el paquete a mano.** Descomprime `flow-colegio.zip` en una carpeta fuera de OneDrive,
por ejemplo `C:\colegio\flow-colegio`.

**2. Abre la plantilla en Claude Code** (tu clon, fuera de OneDrive) y pega:

```
Instala el plugin flow desde el repositorio Lfrancos/flow de GitHub.
```

Cuando termine, cierra ese chat y abre uno nuevo.

**3. Pon las reglas del colegio.** En el chat nuevo pega, cambiando la ruta si usaste otra:

```
Vamos a instalar el flow del colegio en este repositorio. El paquete está en C:\colegio\flow-colegio.
1. Trae lo último de main y crea la rama area/flow-colegio.
2. Si no existe AGENTS.md, créalo. Agrega al final el contenido de plantilla/adaptador.md tal cual.
3. Agrega al inicio de CLAUDE.md el contenido de plantilla/claude-md.md y conserva lo que ya tenía.
4. Reemplaza .claude/commands/subir.md por plantilla/.claude/commands/subir.md.
5. Haz un commit en español y no subas nada todavía.
```

**4. Prepara flow.** En el mismo chat escribe:

```
/flow:setup
```

Claude lee el repositorio, copia los comandos de flow dentro de él y completa lo que falta del
archivo de reglas. No cambia código. Al terminar te cuenta qué encontró. Revisa sobre todo dos
líneas: dónde se abre la herramienta para probarla y qué base usan las pruebas. Si está bien,
responde:

```
acéptalo, pero no unas el PR: déjalo abierto para revisarlo yo
```

**5. Revisa y une el PR** en GitHub, como cualquier otro. Desde ese momento la plantilla tiene flow.

**Cómo sabes que quedó:** en un chat nuevo escribes `/resume` y Claude te cuenta, en español,
dónde está el repositorio y qué sigue. Si escribes «publícalo», Claude abre un PR y no lo une.


## B. Cada persona del área: una vez en su computador (20 minutos, con Tecnología)

Lo mismo que ya pide el kit para `/subir`, más Node:

1. **Claude Code**, con sesión iniciada.
2. **Git** y **GitHub CLI**, con la sesión de GitHub iniciada (`gh auth login`).
3. **Node 20 o más reciente** (nodejs.org, versión LTS). Flow lo usa para revisar las ramas.
4. **El clon del repositorio de su herramienta**, fuera de OneDrive, por ejemplo
   `C:\herramientas\<herramienta>`. Lo deja hecho Tecnología.

Para comprobarlo, la persona abre la carpeta del clon en Claude Code y pega:

```
Revisa si tengo Git, GitHub CLI con la sesión iniciada y Node 20 o más reciente. Dime qué falta, un paso a la vez. No me pidas claves por el chat.
```

Después escribe `/resume`. Si Claude le cuenta dónde está la herramienta, quedó listo.


## C. Cada cambio: el día a día

1. **Abre un chat nuevo y escribe `/resume`.** Claude te cuenta dónde quedó todo y te pregunta qué
   sigue.
2. **Cuéntale qué quieres**, en tus palabras: «en la lista de requerimientos quiero ver cuántos días
   lleva cada uno esperando».
3. **La entrevista.** Claude te pregunta una cosa a la vez y te muestra un dibujo de lo que entendió.
   Ya leyó el kit de tu área: no te repite lo que está ahí. Si una pregunta es técnica, escribe
   «decide tú lo técnico». Al final guarda el plan y te pide abrir un chat nuevo.
4. **Abre un chat nuevo y escribe `/drive`.** Claude construye, prueba con datos inventados, revisa
   y abre el Pull Request. No tienes que estar presente.
5. **Tecnología revisa y une**, y lo publica en el ambiente de pruebas. Tú lo pruebas ahí y das el
   visto bueno. Tecnología lo publica para todos.

Si prefieres ir paso a paso en vez de `/drive`: `/slice`, `/build`, `/verify`, `/review-loop` y
`/subir`, un chat por paso. `/resume` siempre te dice cuál sigue. Termina cada chat con `/wrap`.

**Claude se detiene solo por tres cosas:** una pregunta que solo tú puedes responder, algo que
solo Tecnología puede hacer (una clave, el servidor, la base del colegio) y un criterio que solo
se puede ver en el ambiente de pruebas. En los tres casos te dice qué falta y quién lo hace.


## D. Si algo falla

Pega esto en el mismo chat:

```
Esto falló o no lo entiendo: [pega aquí el error o cuenta qué ves]. Explícame qué pasó en una frase, con palabras sencillas, y arréglalo. Si necesitas que yo haga algo, dime exactamente dónde hacer clic o qué escribir, una cosa a la vez.
```

Si sigue fallando, escríbele a Tecnología con el enlace del PR o una foto de la pantalla (sin datos
de personas).

**Nunca:** pegar datos reales de estudiantes, familias o empleados, ni claves o contraseñas, en el
chat ni en un archivo. Si pasó, avisa hoy a Tecnología.
