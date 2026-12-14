-- Contabilidad: conciliación bancaria por período y cuenta.
-- Valores en pesos colombianos (COP), enteros y con signo: positivo = entra a la cuenta, negativo = sale.

CREATE TABLE IF NOT EXISTS contabilidad_periodos (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    clave               TEXT NOT NULL UNIQUE,          -- 2026-11
    nombre              TEXT NOT NULL,                 -- Noviembre 2026
    banco               TEXT NOT NULL,
    cuenta              TEXT NOT NULL,
    cuenta_contable     TEXT NOT NULL,
    fecha_inicio        TEXT NOT NULL,
    fecha_fin           TEXT NOT NULL,
    saldo_inicial_banco BIGINT NOT NULL,
    saldo_final_banco   BIGINT NOT NULL,
    saldo_inicial_libro BIGINT NOT NULL,
    saldo_final_libro   BIGINT NOT NULL,
    estado              TEXT NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto', 'cerrado')),
    cerrado_por         TEXT,
    cerrado_en          TEXT,
    resumen_cierre      TEXT
);

-- Líneas del extracto del banco.
CREATE TABLE IF NOT EXISTS contabilidad_extracto (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    periodo_id  INTEGER NOT NULL REFERENCES contabilidad_periodos(id),
    fecha       TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    referencia  TEXT NOT NULL DEFAULT '',
    valor       BIGINT NOT NULL,
    saldo       BIGINT
);

-- Movimientos de la cuenta de bancos en el sistema contable (solo documentos aprobados).
CREATE TABLE IF NOT EXISTS contabilidad_libro (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    periodo_id      INTEGER NOT NULL REFERENCES contabilidad_periodos(id),
    fecha           TEXT NOT NULL,
    comprobante     TEXT NOT NULL,
    numero          TEXT NOT NULL,
    tercero_nit     TEXT NOT NULL DEFAULT '',
    tercero_nombre  TEXT NOT NULL DEFAULT '',
    detalle         TEXT NOT NULL,
    referencia      TEXT NOT NULL DEFAULT '',
    valor           BIGINT NOT NULL
);

-- Cada pareja banco-libro, con la regla que la cruzó. Una línea solo puede estar en un cruce.
CREATE TABLE IF NOT EXISTS contabilidad_cruces (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    periodo_id  INTEGER NOT NULL REFERENCES contabilidad_periodos(id),
    extracto_id INTEGER NOT NULL UNIQUE REFERENCES contabilidad_extracto(id),
    libro_id    INTEGER NOT NULL UNIQUE REFERENCES contabilidad_libro(id),
    regla       TEXT NOT NULL CHECK (regla IN ('referencia', 'valor_fecha', 'manual')),
    creado_por  TEXT NOT NULL,
    creado_en   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS contabilidad_extracto_periodo ON contabilidad_extracto (periodo_id);
CREATE INDEX IF NOT EXISTS contabilidad_libro_periodo ON contabilidad_libro (periodo_id);
CREATE INDEX IF NOT EXISTS contabilidad_cruces_periodo ON contabilidad_cruces (periodo_id);
