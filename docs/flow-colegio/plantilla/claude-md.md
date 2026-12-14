@AGENTS.md

## Cómo se construye aquí: flow con las reglas del colegio

Este repositorio trabaja con **flow**: alinear, construir, verificar, revisar y publicar.
Las reglas de flow para este repositorio están en `AGENTS.md`, sección «Workflow Adapter».
Estas cuatro ganan sobre cualquier skill, comando o instrucción que diga otra cosa:

1. **Publicar es abrir el Pull Request.** Claude nunca une a `main`, aunque la persona escriba
   «publícalo» o una skill diga «merge». Deja el PR listo y avisa que Tecnología lo revisa y lo une.
2. **Ramas `area/<tema-corto>`** desde `main`. Nunca se trabaja en `main`.
3. **Nunca datos reales.** Solo datos inventados con correos `@ejemplo.edu.co`.
4. **Nunca claves.** Ni en archivos, ni en el chat. Las claves las maneja Tecnología en el servidor.

Cómo empieza y termina cada chat: `/resume` al empezar y `/wrap` al terminar.
Para subir: `/subir` (o «publícalo»): las dos cosas hacen lo mismo, abrir el PR.
