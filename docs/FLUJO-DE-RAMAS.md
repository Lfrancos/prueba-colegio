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


## Configuración en GitHub (Tecnología, una vez)

1. Crear las ramas de área desde `main`: `area/compras`, `area/comunicaciones`, `area/matricula`, `area/contabilidad`.
2. Settings → Rules → Rulesets, una regla para `main`: exigir PR, 1 aprobación de un dueño de código, pruebas en verde, sin force push.
3. Otra regla para `area/*`: exigir PR y 1 aprobación.
4. Editar `.github/CODEOWNERS` con la cuenta de cada líder de área.
5. Invitar a cada persona como colaboradora con permiso de escritura.

En el plan gratuito de GitHub estas reglas funcionan en repositorios públicos. En privados hace falta el plan Team.
