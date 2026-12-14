-- Comunicaciones: solicitudes de piezas, su historial de estados, plantillas de mensajes a familias,
-- preguntas frecuentes oficiales y métricas de redes. SQL estándar (SQLite y PostgreSQL):
-- los id se asignan desde la aplicación, sin AUTOINCREMENT ni SERIAL.

CREATE TABLE IF NOT EXISTS comunicaciones_piezas (
    id                  INTEGER PRIMARY KEY,
    titulo              TEXT NOT NULL,
    tipo                TEXT NOT NULL,           -- grafica, redes, comunicado, video
    fecha_evento        TEXT,                    -- AAAA-MM-DD
    publico             TEXT NOT NULL,
    idiomas             TEXT NOT NULL,           -- lista separada por comas: es,de,fr,en
    canal               TEXT NOT NULL,
    estado              TEXT NOT NULL DEFAULT 'solicitada',
    solicitante         TEXT NOT NULL,
    descripcion         TEXT NOT NULL DEFAULT '',
    ultimo_comentario   TEXT NOT NULL DEFAULT '',
    creada_en           TEXT NOT NULL,
    fecha_publicacion   TEXT
);

CREATE TABLE IF NOT EXISTS comunicaciones_historial (
    id              INTEGER PRIMARY KEY,
    pieza_id        INTEGER NOT NULL REFERENCES comunicaciones_piezas(id),
    estado_anterior TEXT,
    estado_nuevo    TEXT NOT NULL,
    comentario      TEXT NOT NULL DEFAULT '',
    quien           TEXT NOT NULL,
    momento         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS comunicaciones_plantillas (
    id              TEXT PRIMARY KEY,
    nombre          TEXT NOT NULL,
    tema            TEXT NOT NULL,
    canal           TEXT NOT NULL,
    audiencia       TEXT NOT NULL,
    asunto          TEXT NOT NULL,
    cuerpo          TEXT NOT NULL,
    aprobador       TEXT NOT NULL,
    version         INTEGER NOT NULL DEFAULT 1,
    ultima_revision TEXT
);

CREATE TABLE IF NOT EXISTS comunicaciones_preguntas (
    id               TEXT PRIMARY KEY,
    pregunta         TEXT NOT NULL,
    tema             TEXT NOT NULL,
    respuesta        TEXT NOT NULL,
    quien_certifica  TEXT NOT NULL,
    publicable       INTEGER NOT NULL DEFAULT 0,
    proxima_revision TEXT
);

CREATE TABLE IF NOT EXISTS comunicaciones_metricas (
    id            INTEGER PRIMARY KEY,
    fecha         TEXT NOT NULL,
    red           TEXT NOT NULL,
    pieza         TEXT NOT NULL,
    formato       TEXT NOT NULL,
    idioma        TEXT NOT NULL,
    alcance       INTEGER NOT NULL DEFAULT 0,
    interacciones INTEGER NOT NULL DEFAULT 0
);
