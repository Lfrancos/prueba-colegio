-- Núcleo del portal: personas, permisos por área y registro de cambios.
-- En producción las personas vienen de Microsoft 365 (Entra) vía la bóveda; aquí son inventadas.

CREATE TABLE IF NOT EXISTS personas (
    correo      TEXT PRIMARY KEY,
    nombre      TEXT NOT NULL,
    cargo       TEXT NOT NULL,
    area        TEXT NOT NULL,          -- área principal: compras, comunicaciones, matricula, contabilidad, tecnologia, rectoria, academico
    es_ti       INTEGER NOT NULL DEFAULT 0,
    activa      INTEGER NOT NULL DEFAULT 1
);

-- Nivel de cada persona en cada herramienta de área: ve < edita < aprueba.
CREATE TABLE IF NOT EXISTS permisos (
    correo  TEXT NOT NULL REFERENCES personas(correo),
    area    TEXT NOT NULL,
    nivel   TEXT NOT NULL CHECK (nivel IN ('ve', 'edita', 'aprueba')),
    PRIMARY KEY (correo, area)
);

CREATE TABLE IF NOT EXISTS registro_cambios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    momento     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    area        TEXT NOT NULL,
    accion      TEXT NOT NULL,
    detalle     TEXT NOT NULL,
    correo      TEXT NOT NULL
);

-- El registro no se puede borrar ni editar.
CREATE TRIGGER IF NOT EXISTS registro_sin_borrar BEFORE DELETE ON registro_cambios
BEGIN SELECT RAISE(ABORT, 'El registro de cambios no se borra'); END;
CREATE TRIGGER IF NOT EXISTS registro_sin_editar BEFORE UPDATE ON registro_cambios
BEGIN SELECT RAISE(ABORT, 'El registro de cambios no se edita'); END;
