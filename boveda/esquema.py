"""Qué copia la bóveda: fuentes, tablas y columnas esperadas de cada exporte.

Lo usan la carga nocturna (para validar) y las pantallas. Debe coincidir con migraciones/001_boveda.sql.
"""
from __future__ import annotations

# Qué entrega cada sistema. Las columnas son las del exporte y las de la tabla, en el mismo orden.
FUENTES: dict[str, dict] = {
    "academico": {
        "nombre": "Sistema académico",
        "descripcion": "Estudiantes, familias, grados y facturación de pensiones.",
        "tablas": {
            "estudiantes": ["codigo", "documento", "nombres", "apellidos", "grado", "fecha_nacimiento",
                            "estado", "codigo_familia", "correo"],
            "familias": ["codigo_familia", "apellidos", "acudiente", "documento_acudiente", "correo",
                         "telefono", "direccion", "estado"],
            "grados": ["codigo", "nombre", "nivel", "seccion", "director_grupo", "cupo"],
            "facturacion": ["factura", "codigo_familia", "codigo_estudiante", "periodo", "concepto",
                            "valor", "fecha_vencimiento", "estado"],
        },
    },
    "contable": {
        "nombre": "Sistema contable",
        "descripcion": "Terceros y movimientos, desde archivos planos.",
        "tablas": {
            "terceros": ["nit", "digito_verificacion", "razon_social", "tipo", "correo", "ciudad",
                         "regimen", "activo"],
            "movimientos": ["comprobante", "fecha", "cuenta", "nombre_cuenta", "nit_tercero",
                            "descripcion", "debito", "credito", "centro_costo"],
        },
    },
    "transporte": {
        "nombre": "Transporte",
        "descripcion": "Rutas y paraderos.",
        "tablas": {
            "rutas": ["ruta", "nombre", "conductor", "placa", "capacidad", "monitor", "jornada"],
            "paraderos": ["ruta", "orden", "paradero", "direccion", "hora_manana", "hora_tarde",
                          "codigo_estudiante"],
        },
    },
    "m365": {
        "nombre": "Directorio del personal",
        "descripcion": "Cuentas del personal y grupos.",
        "tablas": {
            "cuentas": ["correo", "nombre", "cargo", "departamento", "area", "habilitada", "licencia",
                        "ultimo_ingreso"],
            "grupos": ["grupo", "correo_grupo", "miembro"],
        },
    },
    "crm": {
        "nombre": "Admisiones (CRM)",
        "descripcion": "Prospectos de admisiones.",
        "tablas": {
            "prospectos": ["id", "familia", "acudiente", "correo", "telefono", "aspirante", "grado_interes",
                           "anio_ingreso", "etapa", "origen", "fecha_creacion", "responsable"],
        },
    },
}


def nombre_tabla(fuente: str, tabla: str) -> str:
    return f"boveda_{fuente}_{tabla}"
