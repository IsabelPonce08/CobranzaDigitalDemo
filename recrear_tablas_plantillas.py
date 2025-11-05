"""
Script para recrear las tablas del módulo de plantillas
Ejecutar: python recrear_tablas_plantillas.py
"""

from app.config.database import sync_engine
from sqlalchemy import text

print("Recreando tablas del módulo de plantillas...")
print("="*60)

with sync_engine.connect() as conn:
    # Desactivar foreign key checks
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

    # Eliminar tablas en orden correcto
    tablas = [
        'documentos_asignados',
        'documentos_generados',
        'procesos_plantillas',
        'procesos',
        'plantillas',
        'variables_dinamicas',
        'tamanos_pagina'
    ]

    for tabla in tablas:
        try:
            conn.execute(text(f"DROP TABLE IF EXISTS {tabla}"))
            print(f"[OK] Tabla '{tabla}' eliminada")
        except Exception as e:
            print(f"[ERROR] Error al eliminar '{tabla}': {e}")

    # Reactivar foreign key checks
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    conn.commit()

print("="*60)
print("Tablas eliminadas. Ahora reinicia el servidor (python main.py)")
print("Las tablas se recrearán automáticamente con la estructura correcta.")
