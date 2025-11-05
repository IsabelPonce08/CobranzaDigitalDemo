"""
Script para verificar la estructura de las tablas
"""

from app.config.database import sync_engine
from sqlalchemy import text

print("Verificando estructura de tablas...")
print("="*60)

with sync_engine.connect() as conn:
    # Verificar tabla plantillas
    result = conn.execute(text("SHOW TABLES LIKE 'plantillas'"))
    tables = result.fetchall()

    if len(tables) > 0:
        print("\n[OK] Tabla 'plantillas' existe")
        print("\nColumnas:")
        cols = conn.execute(text("DESCRIBE plantillas"))
        for col in cols:
            print(f"  - {col[0]} ({col[1]})")
    else:
        print("\n[ERROR] Tabla 'plantillas' NO existe")

    # Verificar tabla tamanos_pagina
    result = conn.execute(text("SHOW TABLES LIKE 'tamanos_pagina'"))
    tables = result.fetchall()

    if len(tables) > 0:
        print("\n[OK] Tabla 'tamanos_pagina' existe")
        # Contar registros
        count = conn.execute(text("SELECT COUNT(*) FROM tamanos_pagina"))
        num = count.scalar()
        print(f"  Registros: {num}")
    else:
        print("\n[ERROR] Tabla 'tamanos_pagina' NO existe")

    # Verificar tabla variables_dinamicas
    result = conn.execute(text("SHOW TABLES LIKE 'variables_dinamicas'"))
    tables = result.fetchall()

    if len(tables) > 0:
        print("\n[OK] Tabla 'variables_dinamicas' existe")
        # Contar registros
        count = conn.execute(text("SELECT COUNT(*) FROM variables_dinamicas"))
        num = count.scalar()
        print(f"  Registros: {num}")
    else:
        print("\n[ERROR] Tabla 'variables_dinamicas' NO existe")

print("\n" + "="*60)
