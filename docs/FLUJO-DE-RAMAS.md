# Flujo de ramas y Pull Requests

Para: líderes de área, personas que construyen y Tecnología.


## Las cuatro palabras

- **Repositorio:** la carpeta compartida del proyecto, con todo su historial. Nada se pierde.
- **Rama:** tu copia de trabajo. Cambias ahí sin dañar lo que ya funciona.
- **Pull Request (PR):** «propongo este cambio, revísenlo». Es enviar la sugerencia.
- **Merge:** quien aprueba acepta la sugerencia y el cambio se une.


## Las ramas

| Rama | Ejemplo | Quién escribe | Quién aprueba |
|---|---|---|---|
| Tronco | `main` | Nadie directo | Se une por PR |
| Persona | `camilo-proveedores` | Esa persona | El dueño de lo que toca (CODEOWNERS) |

Reglas:
- Una rama por tema y por persona. Dura horas o días; cuando se une, se borra.
- Antes de empezar, trae lo último de `main`.
- Cada área toca solo su carpeta (`areas/compras/`). El portal (`app/`), la bóveda (`boveda/`), las migraciones y `.github/` son de Tecnología.


## Paso a paso con Claude Code

Puedes escribirlo en tus palabras; estos son los comandos que Claude corre por ti.

**1. Empezar un cambio**

> Trae lo último de main y crea mi rama camilo-proveedores.

```bash
git checkout main && git pull
git checkout -b camilo-proveedores
```

**2. Hacer y probar el cambio**

> En la lista de proveedores agrega un filtro por categoría. Pruébalo y muéstrame cómo abrirlo.

**3. Proponerlo**

> Revisa que no haya datos reales ni claves, sube mi rama y abre un Pull Request hacia main.

```bash
python scripts/revisar_repo.py && python -m pytest
git add areas/compras && git commit -m "Compras: filtro de proveedores por categoría"
git push -u origin camilo-proveedores
```

**4. El dueño revisa**

En GitHub, en el PR, pestaña «Files changed»: en verde lo que entra, en rojo lo que sale. Comenta, aprueba y une. Si el PR toca algo de Tecnología, GitHub pide también su aprobación.


## Qué aprueba quién

**Lo aprueba el líder del área:**
- Textos, colores y pantallas de su carpeta.
- Tipos, estados, plazos y dueños de su proceso.
- Datos inventados de su carpeta.

**Siempre pasa por Tecnología:**
- Cambios a la base de datos (archivos en `migraciones/`).
- Permisos, ingreso y quién ve qué.
- Datos de estudiantes y familias, en especial de menores.
- Conexiones con los sistemas del colegio y la bóveda.
- Publicar en el portal.


## Cómo lo hace cumplir GitHub

Tres piezas, todas en el repositorio:

1. **Dueños por carpeta** (`.github/CODEOWNERS`): cada carpeta de área tiene a su líder como dueño, y Tecnología es dueña de todo lo demás (portal, bóveda, migraciones, `.github/`). GitHub pide la aprobación del dueño de cada archivo que cambia el PR.
2. **Chequeo de origen** (`.github/workflows/origen.yml`): el PR debe venir de una rama de trabajo, no de `main`.
3. **Regla de `main`** (`docs/reglas/regla-main.json`): exige PR, la aprobación del dueño y las pruebas en verde.

Cómo queda:

| PR hacia `main` | Quién lo debe aprobar |
|---|---|
| Solo cambia `areas/compras/` | Líder de Compras (o Tecnología) |
| Toca `areas/compras/` y una migración o el portal | Líder de Compras y Tecnología |
| Solo toca el portal, la bóveda o `.github/` | Tecnología |


## Configuración en GitHub (Tecnología, una vez)

1. Settings → Rules → Rulesets → New ruleset → **Import a ruleset**: sube `docs/reglas/regla-main.json` y toca Create.
2. Settings → Collaborators: invita a cada persona con permiso **Write** (el dueño de una carpeta necesita permiso de escritura).
3. En `.github/CODEOWNERS`, cambia `@Lfrancos` por el usuario de GitHub de cada líder en la línea de su área, y por los de Tecnología en las demás. Ese cambio va por PR, como todo.
4. Un área nueva (por ejemplo Transporte): crea la carpeta `areas/transporte/` y su línea en CODEOWNERS, por PR.

Las reglas dejan como excepción al administrador del repositorio, para poder destrabar en una emergencia o en una demo.

En el plan gratuito de GitHub estas reglas funcionan en repositorios públicos. En privados hace falta el plan Team, y en el colegio, con una organización, los dueños pueden ser equipos (`@colegio/tecnologia`, `@colegio/compras`).
