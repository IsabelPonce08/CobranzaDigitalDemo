"""
Script para crear un usuario de prueba
"""

from app.config.database import sync_engine
from sqlalchemy import text

print("Creando usuario de prueba...")
print("="*60)

with sync_engine.connect() as conn:
    # Verificar si ya existe
    result = conn.execute(text("SELECT id FROM usuarios WHERE id = 1"))
    if result.fetchone():
        print("[OK] Usuario con ID 1 ya existe")
    else:
        # Crear usuario de prueba
        conn.execute(text("""
            INSERT INTO usuarios (id, nombre, email, password_hash, rol, activo)
            VALUES (1, 'Admin Sistema', 'admin@sistema.com', 'hash_temporal', 'Administrador', 1)
        """))
        conn.commit()
        print("[OK] Usuario de prueba creado")
        print("  ID: 1")
        print("  Nombre: Admin Sistema")
        print("  Email: admin@sistema.com")

print("="*60)
