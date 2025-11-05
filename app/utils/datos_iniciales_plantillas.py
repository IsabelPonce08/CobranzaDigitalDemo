"""
Script para insertar datos iniciales del módulo de plantillas
Sistema Integral de Cobranza Digital

Ejecutar con: python -m app.utils.datos_iniciales_plantillas
"""

import asyncio
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parent.parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import AsyncSessionLocal
from app.models.models import TamanoPagina, VariableDinamica


async def insertar_tamanos_pagina(db: AsyncSession):
    """Insertar tamaños de página comunes"""
    print("\n=== Insertando tamaños de página ===")

    tamanos = [
        {
            "nombre": "Carta",
            "descripcion": "Tamaño carta estándar (8.5\" x 11\")",
            "ancho_mm": 215.9,
            "alto_mm": 279.4,
            "activo": True
        },
        {
            "nombre": "Legal",
            "descripcion": "Tamaño legal (8.5\" x 14\")",
            "ancho_mm": 215.9,
            "alto_mm": 355.6,
            "activo": True
        },
        {
            "nombre": "Oficio",
            "descripcion": "Tamaño oficio (8.5\" x 13\")",
            "ancho_mm": 215.9,
            "alto_mm": 330.2,
            "activo": True
        },
        {
            "nombre": "A4",
            "descripcion": "Tamaño A4 estándar internacional",
            "ancho_mm": 210.0,
            "alto_mm": 297.0,
            "activo": True
        },
        {
            "nombre": "A5",
            "descripcion": "Tamaño A5 (mitad de A4)",
            "ancho_mm": 148.0,
            "alto_mm": 210.0,
            "activo": True
        },
        {
            "nombre": "Tabloid",
            "descripcion": "Tamaño tabloid/tabloide (11\" x 17\")",
            "ancho_mm": 279.4,
            "alto_mm": 431.8,
            "activo": True
        }
    ]

    for tamano_data in tamanos:
        # Verificar si ya existe
        from sqlalchemy import select
        result = await db.execute(
            select(TamanoPagina).where(TamanoPagina.nombre == tamano_data["nombre"])
        )
        if result.scalar_one_or_none():
            print(f"  ⚠ Tamaño '{tamano_data['nombre']}' ya existe, omitiendo...")
            continue

        tamano = TamanoPagina(**tamano_data)
        db.add(tamano)
        print(f"  ✓ Tamaño '{tamano_data['nombre']}' insertado")

    await db.commit()
    print("=== Tamaños de página insertados ===\n")


async def insertar_variables_dinamicas(db: AsyncSession):
    """Insertar variables dinámicas comunes"""
    print("\n=== Insertando variables dinámicas ===")

    variables = [
        # Variables de Contribuyente
        {
            "nombre": "NOMBRE_CONTRIBUYENTE",
            "descripcion": "Nombre completo del contribuyente",
            "tipo_dato": "texto",
            "ejemplo": "Juan Pérez García",
            "categoria": "contribuyente",
            "activa": True
        },
        {
            "nombre": "RFC_CONTRIBUYENTE",
            "descripcion": "RFC del contribuyente",
            "tipo_dato": "texto",
            "ejemplo": "PEGJ850101ABC",
            "categoria": "contribuyente",
            "activa": True
        },
        {
            "nombre": "DIRECCION_CONTRIBUYENTE",
            "descripcion": "Dirección completa del contribuyente",
            "tipo_dato": "texto",
            "ejemplo": "Calle Reforma #123, Col. Centro, CP 12345",
            "categoria": "contribuyente",
            "activa": True
        },

        # Variables de Cuenta
        {
            "nombre": "FOLIO",
            "descripcion": "Folio o número de cuenta",
            "tipo_dato": "texto",
            "ejemplo": "2024-001234",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "TIPO_ADEUDO",
            "descripcion": "Tipo de adeudo (predial, agua, multa, etc.)",
            "tipo_dato": "texto",
            "ejemplo": "Impuesto Predial",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "MONTO_ORIGINAL",
            "descripcion": "Monto original del adeudo",
            "tipo_dato": "moneda",
            "ejemplo": "$10,000.00",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "MONTO_ACTUALIZADO",
            "descripcion": "Monto actualizado con recargos",
            "tipo_dato": "moneda",
            "ejemplo": "$12,500.00",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "MONTO_PENDIENTE",
            "descripcion": "Monto pendiente por pagar",
            "tipo_dato": "moneda",
            "ejemplo": "$12,500.00",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "FECHA_VENCIMIENTO",
            "descripcion": "Fecha de vencimiento del adeudo",
            "tipo_dato": "fecha",
            "ejemplo": "31 de diciembre de 2024",
            "categoria": "cuenta",
            "activa": True
        },
        {
            "nombre": "EJERCICIO_FISCAL",
            "descripcion": "Ejercicio fiscal del adeudo",
            "tipo_dato": "numero",
            "ejemplo": "2023",
            "categoria": "cuenta",
            "activa": True
        },

        # Variables de Proyecto/Municipio
        {
            "nombre": "NOMBRE_MUNICIPIO",
            "descripcion": "Nombre del municipio",
            "tipo_dato": "texto",
            "ejemplo": "Municipio de Guadalajara",
            "categoria": "proyecto",
            "activa": True
        },
        {
            "nombre": "ESTADO",
            "descripcion": "Estado de la república",
            "tipo_dato": "texto",
            "ejemplo": "Jalisco",
            "categoria": "proyecto",
            "activa": True
        },
        {
            "nombre": "RFC_MUNICIPIO",
            "descripcion": "RFC del municipio",
            "tipo_dato": "texto",
            "ejemplo": "MGU850101ABC",
            "categoria": "proyecto",
            "activa": True
        },
        {
            "nombre": "DIRECTOR_RESPONSABLE",
            "descripcion": "Nombre del director responsable",
            "tipo_dato": "texto",
            "ejemplo": "Lic. María González López",
            "categoria": "proyecto",
            "activa": True
        },

        # Variables de Agente/Notificador
        {
            "nombre": "NOMBRE_AGENTE",
            "descripcion": "Nombre completo del agente",
            "tipo_dato": "texto",
            "ejemplo": "Carlos Ramírez Hernández",
            "categoria": "agente",
            "activa": True
        },
        {
            "nombre": "CREDENCIAL_AGENTE",
            "descripcion": "Número de credencial del agente",
            "tipo_dato": "texto",
            "ejemplo": "AGNT-2024-001",
            "categoria": "agente",
            "activa": True
        },
        {
            "nombre": "OFICIO_AGENTE",
            "descripcion": "Número de oficio del agente",
            "tipo_dato": "texto",
            "ejemplo": "OF-2024-056",
            "categoria": "agente",
            "activa": True
        },

        # Variables de Fecha
        {
            "nombre": "FECHA_ACTUAL",
            "descripcion": "Fecha actual del sistema",
            "tipo_dato": "fecha",
            "ejemplo": "15 de enero de 2025",
            "categoria": "fecha",
            "activa": True
        },
        {
            "nombre": "FECHA_NOTIFICACION",
            "descripcion": "Fecha de notificación",
            "tipo_dato": "fecha",
            "ejemplo": "20 de enero de 2025",
            "categoria": "fecha",
            "activa": True
        },
        {
            "nombre": "FECHA_LIMITE_PAGO",
            "descripcion": "Fecha límite para realizar el pago",
            "tipo_dato": "fecha",
            "ejemplo": "15 de febrero de 2025",
            "categoria": "fecha",
            "activa": True
        },

        # Variables del Sistema
        {
            "nombre": "NUMERO_OFICIO",
            "descripcion": "Número de oficio del documento",
            "tipo_dato": "texto",
            "ejemplo": "OF-TES-2024-1234",
            "categoria": "sistema",
            "activa": True
        },
        {
            "nombre": "FOLIO_DOCUMENTO",
            "descripcion": "Folio único del documento generado",
            "tipo_dato": "texto",
            "ejemplo": "DOC-2024-001234",
            "categoria": "sistema",
            "activa": True
        },
        {
            "nombre": "LUGAR_EXPEDICION",
            "descripcion": "Lugar donde se expide el documento",
            "tipo_dato": "texto",
            "ejemplo": "Guadalajara, Jalisco",
            "categoria": "sistema",
            "activa": True
        }
    ]

    for variable_data in variables:
        # Verificar si ya existe
        from sqlalchemy import select
        result = await db.execute(
            select(VariableDinamica).where(VariableDinamica.nombre == variable_data["nombre"])
        )
        if result.scalar_one_or_none():
            print(f"  ⚠ Variable '{variable_data['nombre']}' ya existe, omitiendo...")
            continue

        variable = VariableDinamica(**variable_data)
        db.add(variable)
        print(f"  ✓ Variable '{variable_data['nombre']}' insertada")

    await db.commit()
    print("=== Variables dinámicas insertadas ===\n")


async def main():
    """Ejecutar inserción de datos iniciales"""
    print("\n" + "=" * 60)
    print("  INSERCIÓN DE DATOS INICIALES - MÓDULO DE PLANTILLAS")
    print("  Sistema Integral de Cobranza Digital")
    print("=" * 60)

    async with AsyncSessionLocal() as db:
        try:
            await insertar_tamanos_pagina(db)
            await insertar_variables_dinamicas(db)

            print("\n" + "=" * 60)
            print("  ✓ DATOS INICIALES INSERTADOS EXITOSAMENTE")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n❌ Error al insertar datos iniciales: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(main())
