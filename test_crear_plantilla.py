"""
Script para probar la creación de una plantilla
"""

import asyncio
from app.config.database import AsyncSessionLocal
from app.controllers.plantilla_controller import PlantillaController
from app.schemas.plantilla_schema import PlantillaCreate

async def test_crear_plantilla():
    print("Probando creación de plantilla...")
    print("="*60)

    async with AsyncSessionLocal() as db:
        try:
            # Datos de la plantilla
            data = PlantillaCreate(
                codigo="CIT-001",
                nombre="Citatorio Simple",
                descripcion="Citatorio básico de prueba",
                tipo="citatorio",
                categoria="legal",
                folio_prefijo="CIT-",
                concepto="Citatorio de Cobranza",
                contenido_html="<h2>CITATORIO</h2><p>Estimado #NOMBRE_CONTRIBUYENTE#:</p><p>Se le notifica que tiene un adeudo de #MONTO_PENDIENTE# con folio #FOLIO#.</p><p>Favor de presentarse antes del #FECHA_LIMITE_PAGO#.</p>",
                tamano_pagina_id=1,
                activa=True,
                creado_por=1
            )

            print("\nDatos de la plantilla:")
            print(f"  Codigo: {data.codigo}")
            print(f"  Nombre: {data.nombre}")
            print(f"  Tipo: {data.tipo}")
            print(f"  Categoria: {data.categoria}")

            # Crear plantilla
            plantilla = await PlantillaController.crear_plantilla(db, data)

            print("\n[OK] Plantilla creada exitosamente!")
            print(f"  ID: {plantilla.id}")
            print(f"  Codigo: {plantilla.codigo}")
            print(f"  Nombre: {plantilla.nombre}")
            print(f"  Variables detectadas: {plantilla.variables_utilizadas}")

            await db.commit()

        except Exception as e:
            print(f"\n[ERROR] Error al crear plantilla:")
            print(f"  {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()

    print("\n" + "="*60)

if __name__ == "__main__":
    asyncio.run(test_crear_plantilla())
