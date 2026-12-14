# Plataforma de prueba del colegio

Base funcional de la plataforma de operaciones de un colegio: **un portal, una herramienta por área y una bóveda** que copia cada noche los datos de los sistemas que el colegio ya usa, sin reemplazarlos.

Todo es **inventado**: personas, estudiantes, proveedores y montos. Sirve para practicar el trabajo en equipo con GitHub y Claude Code antes de tocar nada real.


## Qué trae

| Parte | Carpeta | Quién la cuida |
|---|---|---|
| Portal: ingreso, permisos, registro de cambios | `app/` | Tecnología |
| Compras: requerimientos, aprobación por monto, órdenes, recepción y cruce con factura | `areas/compras/` | Líder de Compras |
| Comunicaciones: piezas, plantillas para familias, preguntas frecuentes, métricas | `areas/comunicaciones/` | Líder de Comunicaciones |
| Matrícula: documentos por estudiante, bloqueos, recordatorios por familia | `areas/matricula/` | Líder de Matrícula |
| Contabilidad: conciliación bancaria con cruce automático y manual | `areas/contabilidad/` | Líder de Contabilidad |
| Bóveda: copia nocturna de los sistemas (académico, contable, transporte, Microsoft 365, CRM) | `boveda/` | Tecnología |


## Cómo correrlo en tu computador

Necesitas Python 3.11 o más reciente.

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
flask --app app.wsgi run --debug
```

Abre http://127.0.0.1:5000 y elige una persona inventada. Cada una ve lo que su permiso le deja ver:

- **Tomás Ibáñez** (Tecnología): ve todo, la bóveda y el registro de cambios.
- **Carolina Mejía** (líder de Compras): aprueba requerimientos.
- **Camilo Restrepo** (Compras): crea órdenes, pero no aprueba.
- **Pablo Núñez** (docente): solo pide compras.

Para volver a empezar con los datos inventados: `python -m scripts.sembrar`.

**Verlo en un link (Vercel).** Importa el repositorio en Vercel sin cambiar nada. La base se crea en `/tmp` con los datos inventados y vuelve a empezar cuando Vercel recicla la instancia, así que sirve para mostrar, no para guardar.

Pruebas: `python -m pytest`. Revisión de datos y secretos: `python scripts/revisar_repo.py`.


## Cómo trabajamos: ramas por área

Es como las sugerencias en Google Docs: nadie escribe directo en lo publicado, todos proponen y alguien acepta.

```
main                         lo publicado. Solo Tecnología une aquí.
├── area/compras             rama del área. La une el líder de Compras.
│   ├── compras/camilo-proveedores      subrama de una persona
│   └── compras/carolina-niveles
├── area/comunicaciones
│   ├── comunicaciones/diego-plantillas
│   └── comunicaciones/diana-metricas
├── area/matricula
│   └── matricula/martin-recordatorios
└── area/contabilidad
    ├── contabilidad/luis-comisiones
    └── contabilidad/lina-cartera
```

**El recorrido de un cambio**

1. La persona crea su subrama desde la rama de su área: `compras/camilo-proveedores`.
2. Le pide el cambio a Claude Code y lo prueba en su computador con datos inventados.
3. Abre un Pull Request hacia `area/compras`.
4. El líder del área lo revisa, lo prueba y lo une.
5. Cuando el área tiene algo listo, abre un Pull Request de `area/compras` hacia `main`.
6. Las pruebas automáticas corren solas.
7. Tecnología revisa seguridad y calidad, une y publica.

**Nombres de ramas.** Git no permite tener a la vez una rama `compras` y otra `compras/camilo`, por eso la rama del área lleva el prefijo `area/`.

El detalle, con los comandos y qué aprueba quién: [docs/FLUJO-DE-RAMAS.md](docs/FLUJO-DE-RAMAS.md).


## Tres reglas

- Ningún dato real en el repositorio: solo datos inventados.
- Ninguna clave ni contraseña en ningún archivo.
- Nada llega a `main` sin pasar por Tecnología.


## Decisiones de esta versión

- **Python y Flask**, igual que la plantilla de Tecnología, para tener un solo estándar.
- **Un solo repositorio con una carpeta por área**, para que todas las áreas se vean como una sola plataforma y el modelo de ramas sea fácil de enseñar. Si más adelante una herramienta crece mucho, se separa en su propio repositorio.
- **SQLite en el computador**, para correr sin instalar nada. En el servidor la meta es PostgreSQL; el SQL es estándar salvo los identificadores automáticos, que hay que ajustar al migrar.
- **Ingreso simulado.** En el colegio se reemplaza por el ingreso con Microsoft 365 en `app/__init__.py`, sin tocar las áreas.
- **Fuentes de la bóveda con nombres genéricos.** El mapeo a los sistemas reales vive en el servidor, no en este repositorio.
