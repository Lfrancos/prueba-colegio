# Flujo de ramas y Pull Requests

Para: líderes de área, personas que construyen y Tecnología.


## Las cuatro palabras

- **Repositorio:** la carpeta compartida del proyecto, con todo su historial. Nada se pierde.
- **Rama:** tu copia de trabajo. Cambias ahí sin dañar lo que ya funciona.
- **Pull Request (PR):** «propongo este cambio, revísenlo». Es enviar la sugerencia.
- **Merge:** quien aprueba acepta la sugerencia y el cambio se une.


## Las ramas

| Rama | Ejemplo | Quién escribe | Quién une |
|---|---|---|---|
| Tronco | `main` | Nadie directo | Tecnología |
| Área | `area/compras` | Nadie directo | Líder del área |
| Persona | `compras/camilo-proveedores` | Esa persona | Nadie: se propone por PR al área |

Reglas:
- Nunca dos personas en la misma subrama.
- Una subrama por tema. Cuando se une, se borra.
- Cada área toca solo su carpeta (`areas/compras/`). El portal (`app/`), la bóveda (`boveda/`) y `.github/` son de Tecnología.


## Paso a paso con Claude Code

Puedes escribirlo en tus palabras; estos son los comandos que Claude corre por ti.

**1. Empezar un cambio**

> Trae lo último de area/compras y crea mi rama compras/camilo-proveedores.

```bash
git checkout area/compras && git pull
git checkout -b compras/camilo-proveedores
```

**2. Hacer y probar el cambio**

> En la lista de proveedores agrega un filtro por categoría. Pruébalo y muéstrame cómo abrirlo.

**3. Proponerlo**

> Revisa que no haya datos reales ni claves, sube mi rama y abre un Pull Request hacia area/compras.

```bash
python scripts/revisar_repo.py && python -m pytest
git add areas/compras && git commit -m "Compras: filtro de proveedores por categoría"
git push -u origin compras/camilo-proveedores
```

**4. El líder del área revisa**

En GitHub, en el PR, pestaña «Files changed»: en verde lo que entra, en rojo lo que sale. Comenta, aprueba y une.

**5. El área sube a `main`**

Cuando el área tiene algo listo, el líder abre un PR de `area/compras` hacia `main`. Tecnología lo revisa y lo une.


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
- Todo lo que llegue a `main`.


## Cómo lo hace cumplir GitHub

Tres piezas, todas en el repositorio:

1. **Dueños por carpeta** (`.github/CODEOWNERS`): cada carpeta de área tiene a su líder como dueño, y Tecnología es dueña de todo lo demás (portal, bóveda, migraciones, `.github/`). GitHub pide la aprobación del dueño en cada Pull Request.
2. **Chequeo de origen** (`.github/workflows/origen.yml`): a `area/compras` solo llegan PR desde `compras/<persona>-<tema>`, y a `main` solo desde `area/<area>` o `tecnologia/<tema>`. Si alguien se salta un paso, el chequeo sale en rojo.
3. **Reglas de rama** (`docs/reglas/`): exigen PR, la aprobación del dueño, y las pruebas y el chequeo de origen en verde.

Cómo queda:

| PR | Quién lo puede aprobar |
|---|---|
| `compras/camilo-proveedores` → `area/compras`, solo cambia `areas/compras/` | Líder de Compras o Tecnología |
| El mismo PR, pero toca una migración o el portal | Solo Tecnología |
| `area/compras` → `main`, lo abre el líder | Solo Tecnología (nadie aprueba su propio PR) |
| `compras/camilo-proveedores` → `main` | Nadie: el chequeo de origen lo bloquea |


## Configuración en GitHub (Tecnología, una vez)

1. Settings → Rules → Rulesets → New ruleset → **Import a ruleset**: sube `docs/reglas/regla-main.json` y toca Create. Repite con `docs/reglas/regla-areas.json`.
2. Settings → Collaborators: invita a cada persona con permiso **Write** (el dueño de una carpeta necesita permiso de escritura).
3. En `.github/CODEOWNERS`, cambia `@Lfrancos` por el usuario de GitHub de cada líder en la línea de su área, y por los de Tecnología en las demás. Ese cambio va por PR, como todo.
4. Una rama de área nueva (por ejemplo Transporte): crea `area/transporte` desde `main`, la carpeta `areas/transporte/` y su línea en CODEOWNERS. La regla `area/*` la cubre sola.

Las reglas dejan como excepción al administrador del repositorio, para poder destrabar en una emergencia o en una demo.

En el plan gratuito de GitHub estas reglas funcionan en repositorios públicos. En privados hace falta el plan Team, y en el colegio, con una organización, los dueños pueden ser equipos (`@colegio/tecnologia`, `@colegio/compras`).
