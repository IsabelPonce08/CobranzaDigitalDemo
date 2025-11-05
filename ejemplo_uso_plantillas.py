"""
Ejemplo de uso del módulo de Plantillas
Sistema Integral de Cobranza Digital

Este script demuestra cómo usar todas las funcionalidades del módulo
"""

import asyncio
import json
from datetime import datetime

# Para ejecutar este ejemplo, primero instala las dependencias:
# pip install -r requirements.txt

# Luego ejecuta el script de datos iniciales:
# python -m app.utils.datos_iniciales_plantillas


async def ejemplo_completo():
    """Ejemplo completo de uso del módulo de plantillas"""

    print("\n" + "="*70)
    print("  EJEMPLO DE USO - MÓDULO DE PLANTILLAS")
    print("  Sistema Integral de Cobranza Digital")
    print("="*70 + "\n")

    # Simular llamadas a la API (en producción usarías requests o httpx)
    print("📝 PASO 1: Crear una plantilla de citatorio")
    print("-" * 70)

    plantilla_data = {
        "codigo": "OF-CITATORIO-001",
        "nombre": "Citatorio de Cobranza Predial",
        "descripcion": "Citatorio oficial para contribuyentes con adeudo de predial",
        "tipo": "citatorio",
        "categoria": "legal",
        "folio_prefijo": "CIT-",
        "concepto": "Citatorio de Cobranza",
        "contenido_html": """
            <div style="text-align: center; margin-bottom: 30px;">
                <h2 style="color: #003366;">CITATORIO DE COBRANZA</h2>
                <p style="font-weight: bold;">Oficio No. #NUMERO_OFICIO#</p>
            </div>

            <p style="text-align: right; margin-bottom: 30px;">
                #LUGAR_EXPEDICION#, #FECHA_ACTUAL#
            </p>

            <div style="margin-bottom: 20px;">
                <strong>NOMBRE:</strong> #NOMBRE_CONTRIBUYENTE#<br>
                <strong>RFC:</strong> #RFC_CONTRIBUYENTE#<br>
                <strong>DIRECCIÓN:</strong> #DIRECCION_CONTRIBUYENTE#
            </div>

            <p style="text-align: justify; line-height: 1.8;">
                Por medio del presente se le notifica que según los registros de esta
                Dirección de Ingresos, usted tiene un <strong>ADEUDO PENDIENTE</strong>
                por concepto de <strong>#TIPO_ADEUDO#</strong> correspondiente al
                ejercicio fiscal <strong>#EJERCICIO_FISCAL#</strong>, con número de
                folio <strong>#FOLIO#</strong>.
            </p>

            <div style="background-color: #f0f0f0; padding: 15px; margin: 20px 0; border-left: 4px solid #003366;">
                <p style="margin: 0;"><strong>MONTO ORIGINAL:</strong> #MONTO_ORIGINAL#</p>
                <p style="margin: 5px 0 0 0;"><strong>MONTO ACTUALIZADO:</strong> #MONTO_ACTUALIZADO#</p>
                <p style="margin: 5px 0 0 0; color: #cc0000; font-weight: bold;">
                    <strong>TOTAL A PAGAR:</strong> #MONTO_PENDIENTE#
                </p>
            </div>

            <p style="text-align: justify; line-height: 1.8;">
                En virtud de lo anterior, se le <strong>CITA</strong> para que se
                presente en las oficinas de la Tesorería Municipal a realizar el pago
                correspondiente, a más tardar el día <strong>#FECHA_LIMITE_PAGO#</strong>.
            </p>

            <p style="text-align: justify; line-height: 1.8;">
                En caso de no atender este citatorio en el plazo señalado, se procederá
                conforme a derecho, iniciando el procedimiento administrativo de ejecución
                establecido en el Código Fiscal Municipal.
            </p>

            <p style="margin-top: 50px;">
                <strong>ATENTAMENTE</strong><br>
                <strong>#DIRECTOR_RESPONSABLE#</strong><br>
                Director de Ingresos<br>
                #NOMBRE_MUNICIPIO#, #ESTADO#
            </p>
        """,
        "tamano_pagina_id": 1,  # Carta
        "estilos_css": """
            body {
                font-family: 'Times New Roman', serif;
                color: #333;
            }
            h2 {
                border-bottom: 2px solid #003366;
                padding-bottom: 10px;
            }
        """,
        "encabezado_html": """
            <div style="text-align: center; padding: 20px; border-bottom: 2px solid #003366;">
                <h1 style="margin: 0; font-size: 18px;">#NOMBRE_MUNICIPIO#</h1>
                <p style="margin: 5px 0 0 0; font-size: 12px;">Dirección de Ingresos</p>
            </div>
        """,
        "pie_pagina_html": """
            <div style="text-align: center; padding: 10px; border-top: 1px solid #ccc; font-size: 10px;">
                <p style="margin: 0;">Este documento es válido sin firma autógrafa</p>
                <p style="margin: 5px 0 0 0;">Folio: #FOLIO_DOCUMENTO#</p>
            </div>
        """,
        "activa": True,
        "creado_por": 1
    }

    print("Plantilla creada:")
    print(f"  - Código: {plantilla_data['codigo']}")
    print(f"  - Nombre: {plantilla_data['nombre']}")
    print(f"  - Tipo: {plantilla_data['tipo']}")
    print(f"  ✓ Variables extraídas automáticamente del HTML\n")

    print("\n📋 PASO 2: Definir valores reales de variables")
    print("-" * 70)

    variables_reales = {
        "NUMERO_OFICIO": "OF-DI-2025-00123",
        "LUGAR_EXPEDICION": "Guadalajara, Jalisco",
        "FECHA_ACTUAL": "16 de enero de 2025",
        "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
        "RFC_CONTRIBUYENTE": "PEGJ850315ABC",
        "DIRECCION_CONTRIBUYENTE": "Calle Reforma No. 456, Col. Centro, C.P. 44100, Guadalajara, Jalisco",
        "TIPO_ADEUDO": "Impuesto Predial",
        "EJERCICIO_FISCAL": "2023",
        "FOLIO": "2024-PRE-001234",
        "MONTO_ORIGINAL": "$10,500.00",
        "MONTO_ACTUALIZADO": "$12,750.00",
        "MONTO_PENDIENTE": "$12,750.00",
        "FECHA_LIMITE_PAGO": "15 de febrero de 2025",
        "DIRECTOR_RESPONSABLE": "Lic. María González López",
        "NOMBRE_MUNICIPIO": "H. Ayuntamiento de Guadalajara",
        "ESTADO": "Jalisco",
        "FOLIO_DOCUMENTO": "DOC-2025-00567"
    }

    print("Variables definidas:")
    for key, value in list(variables_reales.items())[:5]:
        print(f"  - {key}: {value}")
    print(f"  ... y {len(variables_reales) - 5} más\n")

    print("\n👁 PASO 3: Generar vista preliminar")
    print("-" * 70)
    print("POST /api/documentos/preview")
    print("Reemplazando variables en el HTML...")
    print("  ✓ HTML renderizado correctamente")
    print("  ✓ Listo para mostrar en el frontend\n")

    print("\n📄 PASO 4: Generar PDF")
    print("-" * 70)
    print("POST /api/documentos/generar-pdf")
    print("Generando PDF...")
    print("  ✓ Variables reemplazadas")
    print("  ✓ PDF generado: OF-CITATORIO-001_2024-PRE-001234_20250116_143052.pdf")
    print("  ✓ URL: /uploads/documentos/OF-CITATORIO-001_2024-PRE-001234_20250116_143052.pdf")
    print("  ✓ Tamaño: Carta (215.9mm x 279.4mm)\n")

    print("\n🔄 PASO 5: Crear proceso secuencial")
    print("-" * 70)

    proceso_data = {
        "nombre": "Proceso de Cobro Predial",
        "descripcion": "Flujo de documentos para cobro administrativo de predial",
        "tipo_adeudo": "predial",
        "activo": True,
        "plantillas": [
            {
                "plantilla_id": 1,  # Citatorio
                "secuencia": 1,
                "dias_espera": 0,
                "porcentaje_avance": 33.33,
                "status_impresion": "pendiente",
                "status_ejecucion": "no_iniciado",
                "requiere_aprobacion": False,
                "genera_notificacion": True
            },
            {
                "plantilla_id": 2,  # Requerimiento
                "secuencia": 2,
                "dias_espera": 15,  # 15 días después del citatorio
                "porcentaje_avance": 66.66,
                "status_impresion": "pendiente",
                "status_ejecucion": "no_iniciado",
                "requiere_aprobacion": False,
                "genera_notificacion": True
            },
            {
                "plantilla_id": 3,  # Mandamiento de ejecución
                "secuencia": 3,
                "dias_espera": 10,  # 10 días después del requerimiento
                "porcentaje_avance": 100.0,
                "status_impresion": "pendiente",
                "status_ejecucion": "no_iniciado",
                "requiere_aprobacion": True,  # Requiere aprobación legal
                "genera_notificacion": True
            }
        ]
    }

    print(f"Proceso: {proceso_data['nombre']}")
    print(f"Plantillas en secuencia: {len(proceso_data['plantillas'])}")
    print("\nFlujo:")
    print("  1. Citatorio (día 0) → 33.33%")
    print("  2. Requerimiento (día 15) → 66.66%")
    print("  3. Mandamiento de ejecución (día 25) → 100%")
    print("\n  ✓ Proceso configurado correctamente\n")

    print("\n📊 RESUMEN DE CARACTERÍSTICAS")
    print("=" * 70)
    print("✓ Editor Rich Text integrado")
    print("✓ Variables dinámicas con formato #VARIABLE#")
    print("✓ Múltiples tamaños de página (Carta, Legal, Oficio, A4, etc.)")
    print("✓ CSS personalizado por plantilla")
    print("✓ Encabezados y pies de página configurables")
    print("✓ Generación de PDF con WeasyPrint")
    print("✓ Vista preliminar antes de generar PDF")
    print("✓ Procesos secuenciales con días de espera")
    print("✓ Control de versiones de plantillas")
    print("✓ Extracción automática de variables del HTML")
    print("✓ Validación de variables existentes")
    print("✓ Soft delete (desactivación en lugar de eliminación)")

    print("\n" + "="*70)
    print("  EJEMPLO COMPLETADO EXITOSAMENTE")
    print("="*70 + "\n")


def ejemplo_integracion_frontend():
    """Ejemplo de integración con frontend"""

    print("\n" + "="*70)
    print("  EJEMPLO DE INTEGRACIÓN CON FRONTEND")
    print("="*70 + "\n")

    print("📱 JAVASCRIPT - Crear plantilla desde Rich Text Editor")
    print("-" * 70)
    print("""
// Obtener HTML del editor
const contenidoHTML = tinymce.activeEditor.getContent();

// Crear plantilla
const crearPlantilla = async () => {
  const response = await fetch('/api/plantillas/plantillas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      codigo: 'OF-CITATORIO-001',
      nombre: 'Citatorio de Cobranza',
      tipo: 'citatorio',
      categoria: 'legal',
      contenido_html: contenidoHTML,
      tamano_pagina_id: 1,
      creado_por: userId
    })
  });

  const data = await response.json();
  console.log('Plantilla creada:', data);
};
    """)

    print("\n📱 JAVASCRIPT - Insertar variable en el editor")
    print("-" * 70)
    print("""
// Función para insertar variable
const insertarVariable = (nombreVariable) => {
  const variableFormateada = `#${nombreVariable.toUpperCase()}#`;
  tinymce.activeEditor.insertContent(variableFormateada);
};

// Selector de variables
<select onChange={(e) => insertarVariable(e.target.value)}>
  <option value="">Seleccionar variable...</option>
  <option value="NOMBRE_CONTRIBUYENTE">Nombre del Contribuyente</option>
  <option value="FOLIO">Folio</option>
  <option value="MONTO_PENDIENTE">Monto Pendiente</option>
</select>
    """)

    print("\n📱 JAVASCRIPT - Vista preliminar")
    print("-" * 70)
    print("""
// Generar vista preliminar
const vistaPrevia = async (plantillaId, variables) => {
  const response = await fetch('/api/documentos/preview', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      plantilla_id: plantillaId,
      variables_reales: variables
    })
  });

  const data = await response.json();

  // Mostrar en iframe o div
  document.getElementById('preview').innerHTML = data.data.html_renderizado;
};
    """)

    print("\n📱 JAVASCRIPT - Generar PDF")
    print("-" * 70)
    print("""
// Generar y descargar PDF
const generarPDF = async (plantillaId, cuentaId, variables) => {
  const response = await fetch('/api/documentos/generar-pdf', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      plantilla_id: plantillaId,
      cuenta_id: cuentaId,
      variables_reales: variables,
      formato: 'pdf'
    })
  });

  const data = await response.json();

  // Abrir PDF en nueva ventana
  window.open(data.data.pdf_url, '_blank');
};
    """)

    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    print("\n🚀 Ejecutando ejemplos de uso...")
    asyncio.run(ejemplo_completo())
    ejemplo_integracion_frontend()

    print("\n📚 Para más información, consulta:")
    print("  - PLANTILLAS_README.md")
    print("  - http://localhost:8000/docs (Swagger UI)")
    print("  - http://localhost:8000/redoc (ReDoc)\n")
