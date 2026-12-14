# Bóveda

Copia nocturna, **de solo lectura para las herramientas**, de los sistemas que el Colegio de Prueba ya usa.
No los reemplaza: cada noche los copia para que las herramientas lean de aquí y nunca de los sistemas en vivo.

## Fuentes

Un grupo de tablas por fuente (`boveda_<fuente>_<tabla>`; en PostgreSQL, un esquema por fuente):

| Fuente       | Qué trae                                               | Tablas |
|--------------|--------------------------------------------------------|--------|
| `academico`  | Sistema académico                                      | estudiantes, familias, grados, facturacion |
| `contable`   | Sistema contable (archivos planos)                     | terceros, movimientos |
| `transporte` | Rutas escolares                                        | rutas, paraderos |
| `m365`       | Directorio de cuentas del personal y grupos            | cuentas, grupos |
| `crm`        | Prospectos de admisiones                               | prospectos |

En el colegio cada fuente genérica se mapea a su sistema real (exporte, archivo plano o API). Ese mapeo vive
en la configuración del servidor, no en este repositorio público. Aquí los exportes son **inventados**:
`fuentes/<fuente>/<tabla>.csv`, separados por punto y coma.

## Archivos

- `esquema.py`: fuentes, tablas y columnas esperadas de cada exporte.
- `migraciones/001_boveda.sql`: las tablas y `boveda_cargas` (registro de cada carga).
- `carga.py`: la carga nocturna.
- `consultas.py`: funciones de solo lectura para las áreas (`estudiantes_activos()`, `persona_por_correo()`, `terceros()`…).
- Pantallas en `/boveda/` (solo Tecnología): estado por fuente, botón «Cargar ahora» y muestra de cada tabla.

## Cómo se corre de noche

```
# cron del servidor, 2:00 a. m.
0 2 * * *  cd /ruta/app && .venv/bin/python -m boveda.carga        # todas las fuentes
           .venv/bin/python -m boveda.carga academico                # o solo una
```

Sale con código 1 si algún archivo falló (para que el monitoreo avise). Por cada archivo:
valida columnas y filas, reemplaza la tabla **en una transacción** (si algo falla, la copia anterior queda
intacta) y anota el resultado en `boveda_cargas` y en el registro de cambios.

## Regla de solo lectura

- Solo `carga.py` escribe en las tablas `boveda_*`.
- Las herramientas leen con `boveda.consultas` (conexión en modo solo lectura; en PostgreSQL, roles `lector_<fuente>`).
- Si una herramienta necesita cambiar algo de una fuente, se cambia en el sistema de origen; la bóveda lo trae la noche siguiente.
- Al mostrar datos de la bóveda, muestra la fecha: `consultas.datos_al("academico")`.
