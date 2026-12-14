# Flow del colegio

Para: Tecnología, y los mentores que acompañan a las áreas.

**flow** es la forma de construir con Claude Code que se enseña en el curso: alinear, construir,
verificar, revisar y publicar. Este paquete lo deja funcionando con las reglas del colegio. Lo único
que cambia es **publicar**: aquí significa abrir un Pull Request que Tecnología revisa, une y publica.

Guía de instalación paso a paso: [INSTALAR.md](INSTALAR.md).


## Qué trae

| Archivo | Para qué |
|---|---|
| `plantilla/adaptador.md` | Las reglas del colegio para flow. Va en `AGENTS.md` de cada repositorio |
| `plantilla/claude-md.md` | Cuatro reglas que ganan sobre cualquier skill. Va al inicio de `CLAUDE.md` |
| `plantilla/.claude/commands/subir.md` | El `/subir` de la plantilla, con un paso 0: si hay un plan de flow, usa sus revisiones |

Si un repositorio usa otra forma de nombrar ramas o quién une, se cambia en dos sitios y en nada
más: la línea «Branches and commits» o «Merging» del adaptador y la regla 1 o 2 de `claude-md.md`.
Ejemplo: este repositorio de prueba usa ramas `<nombre>-<tema>` y une el dueño de cada carpeta
(ver `AGENTS.md` en la raíz).

Los comandos de flow no vienen aquí: los trae el plugin oficial
([github.com/Lfrancos/flow](https://github.com/Lfrancos/flow)) y `/flow:setup` los copia dentro de
cada repositorio. Así funcionan igual en cualquier computador y en la nube, sin instalar nada más.


## Las reglas del juego, una por una

| Regla del colegio | Cómo la cumple flow |
|---|---|
| Un repositorio por herramienta, en la organización del colegio | Flow se instala una vez en la plantilla; cada herramienta nueva ya lo trae |
| Ramas cortas `area/<tema-corto>` desde `main` | El adaptador cambia las ramas de flow (`feat/…`) por `area/…` |
| Tecnología revisa y une cada PR; el área da el visto bueno | Claude nunca une. «Publicar» deja el PR listo y se detiene |
| Nada de datos reales | Solo datos inventados; si alguien pega uno, Claude para |
| Claves solo con Tecnología, en el servidor | Claude nunca pide ni escribe una clave |
| Nada se publica sin revisión de Tecnología | Tecnología publica con `desplegar.sh`; Claude no entra al servidor |


## Cómo encaja con los kits

Los kits y flow no se pisan: cada uno trabaja en su carpeta.

| Etapa | Dónde | Con qué |
|---|---|---|
| Documentar y diseñar | La carpeta del kit | `/inventario`, `/proceso`, `/disenar`, `/maqueta`, `/revisar`, `/entregar` |
| Entregar el kit | La carpeta del kit | `/subir` del kit: lleva el kit a `docs/kit/` del repositorio |
| Construir la herramienta | El repositorio de la herramienta | flow: `/resume`, la entrevista, `/drive` o paso a paso |
| Publicar | El repositorio de la herramienta | `/subir` o «publícalo»: abre el PR. Tecnología une y publica |

La entrevista de flow parte de lo que el área ya escribió con su kit (`docs/kit/`): no vuelve a
preguntar el proceso ni el diseño.

Los cinco pasos del curso, en el colegio:

| Paso | Qué hace Claude | Comando |
|---|---|---|
| Alinear | Entrevista, imagen y plan con criterios que se ven en pantalla | `/align` |
| Construir | Divide el plan y construye por partes, con pruebas | `/slice`, `/build` |
| Verificar | Lo prueba con datos inventados y toma fotos del antes y el después | `/verify` |
| Revisar | Revisa su propio código y corrige | `/review-loop` |
| Publicar | Abre el PR con la evidencia. Tecnología une y publica | `/subir` (o `/ship`) |

`/drive` hace los cinco solo, después de la entrevista, y se detiene en el PR.
