-- Compras: proveedores, requerimientos, órdenes de compra e historial de estados.
-- SQL estándar (SQLite para probar, PostgreSQL en el servidor). Nada se borra: se rechaza o se anula con motivo.

CREATE TABLE IF NOT EXISTS compras_proveedores (
    nit         TEXT PRIMARY KEY,
    nombre      TEXT NOT NULL,
    categoria   TEXT NOT NULL,
    correo      TEXT NOT NULL,
    estado      TEXT NOT NULL DEFAULT 'Activo',      -- Activo | Bloqueado
    nota        TEXT
);

CREATE TABLE IF NOT EXISTS compras_requerimientos (
    id                  INTEGER PRIMARY KEY,
    fecha_solicitud     TEXT NOT NULL,                -- AAAA-MM-DD HH:MM:SS
    solicitante         TEXT NOT NULL,
    correo_solicitante  TEXT,
    area_solicitante    TEXT NOT NULL,
    centro_costo        TEXT NOT NULL,
    descripcion         TEXT NOT NULL,
    cantidad            INTEGER NOT NULL CHECK (cantidad > 0),
    monto_estimado      INTEGER NOT NULL CHECK (monto_estimado > 0),   -- pesos colombianos
    fecha_necesaria     TEXT NOT NULL,
    nivel               TEXT NOT NULL CHECK (nivel IN ('N1', 'N2', 'N3')),
    estado              TEXT NOT NULL,
    motivo              TEXT                          -- motivo de rechazo o anulación
);

CREATE TABLE IF NOT EXISTS compras_ordenes (
    id                  INTEGER PRIMARY KEY,
    requerimiento_id    INTEGER NOT NULL UNIQUE REFERENCES compras_requerimientos(id),
    nit_proveedor       TEXT NOT NULL REFERENCES compras_proveedores(nit),
    fecha_orden         TEXT NOT NULL,
    fecha_prometida     TEXT NOT NULL,
    cantidad            INTEGER NOT NULL,
    valor_unitario      INTEGER NOT NULL,
    total               INTEGER NOT NULL,
    fecha_recepcion     TEXT,
    cantidad_recibida   INTEGER,
    factura             TEXT,
    valor_factura       INTEGER,
    resultado_cruce     TEXT,                         -- Cruza | No cruza
    estado              TEXT NOT NULL                 -- Enviada | Recibida parcial | Recibida | Facturada | Con novedad
);

CREATE TABLE IF NOT EXISTS compras_historial (
    id                  INTEGER PRIMARY KEY,
    requerimiento_id    INTEGER NOT NULL REFERENCES compras_requerimientos(id),
    momento             TEXT NOT NULL,
    estado              TEXT NOT NULL,
    quien               TEXT NOT NULL,
    nota                TEXT
);

CREATE INDEX IF NOT EXISTS compras_historial_req ON compras_historial (requerimiento_id, momento);
CREATE INDEX IF NOT EXISTS compras_requerimientos_estado ON compras_requerimientos (estado);
