-- Matrícula 2027: tipos de matrícula, documentos que pide cada tipo, estudiantes y estado de cada documento.
-- Datos inventados. Sin documentos de identidad ni teléfonos: solo el estado de cada documento.

CREATE TABLE IF NOT EXISTS matricula_tipos (
    codigo       TEXT PRIMARY KEY,                 -- ANT, NUE, REI
    nombre       TEXT NOT NULL,
    descripcion  TEXT NOT NULL,
    orden        INTEGER NOT NULL DEFAULT 0
);

-- Documentos que pide cada tipo. servicio: '' (siempre), 'transporte' o 'alimentacion' (solo si usa el servicio).
CREATE TABLE IF NOT EXISTS matricula_documentos (
    codigo        TEXT PRIMARY KEY,                -- ANT-01, NUE-03...
    tipo          TEXT NOT NULL REFERENCES matricula_tipos(codigo),
    nombre        TEXT NOT NULL,
    clase         TEXT NOT NULL CHECK (clase IN ('imprescindible', 'complementario')),
    bloquea       INTEGER NOT NULL DEFAULT 0,      -- 1: sin este documento aceptado no se puede cerrar la matrícula
    quien_valida  TEXT NOT NULL,
    servicio      TEXT NOT NULL DEFAULT '',
    orden         INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS matricula_estudiantes (
    codigo              TEXT PRIMARY KEY,          -- EST-9001
    nombre              TEXT NOT NULL,             -- nombre ficticio
    grado               TEXT NOT NULL,             -- K3, K4, K5, 1 ... 11
    tipo                TEXT NOT NULL REFERENCES matricula_tipos(codigo),
    familia             TEXT NOT NULL,             -- FAM-101
    correo_responsable  TEXT NOT NULL,
    usa_transporte      INTEGER NOT NULL DEFAULT 0,
    usa_alimentacion    INTEGER NOT NULL DEFAULT 0,
    temporada           TEXT NOT NULL DEFAULT '2027',
    cerrada             INTEGER NOT NULL DEFAULT 0,
    cerrada_por         TEXT,
    cerrada_en          TEXT
);

-- Estado de cada documento que aplica a un estudiante.
CREATE TABLE IF NOT EXISTS matricula_entregas (
    estudiante      TEXT NOT NULL REFERENCES matricula_estudiantes(codigo),
    documento       TEXT NOT NULL REFERENCES matricula_documentos(codigo),
    estado          TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK (estado IN ('pendiente', 'enviado', 'entregado', 'aceptado', 'rechazado')),
    motivo          TEXT NOT NULL DEFAULT '',
    actualizado_por TEXT,
    actualizado_en  TEXT,
    PRIMARY KEY (estudiante, documento)
);

CREATE INDEX IF NOT EXISTS matricula_estudiantes_familia ON matricula_estudiantes (familia);
CREATE INDEX IF NOT EXISTS matricula_entregas_estado ON matricula_entregas (estado);
