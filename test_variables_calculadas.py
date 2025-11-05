"""
Script para probar el sistema de variables calculadas
Demuestra cómo se combinan campos separados en variables compuestas
"""

from app.utils.variables_calculadas import VariablesCalculadas
from datetime import datetime

print("=" * 80)
print("PRUEBA DEL SISTEMA DE VARIABLES CALCULADAS")
print("=" * 80)

# ==== DATOS DE EJEMPLO ====
print("\n1. DATOS DE ENTRADA (como vienen de la base de datos):\n")

cuenta_data = {
    'contribuyente_nombre': 'Juan',
    'contribuyente_apellido_paterno': 'Pérez',
    'contribuyente_apellido_materno': 'García',
    'contribuyente_rfc': 'PEGJ850101ABC',
    'folio': '2025-001234',
    'monto_original': 10000.00,
    'monto_actualizado': 12500.50,
    'monto_pendiente': 12500.50,
    'fecha_vencimiento': datetime(2025, 2, 15),
    'tipo_adeudo': 'Impuesto Predial',
    'direccion_calle': 'Juárez',
    'direccion_numero': '123',
    'direccion_colonia': 'Centro',
    'direccion_cp': '44100',
    'direccion_ciudad': 'Guadalajara',
    'direccion_estado': 'Jalisco'
}

proyecto_data = {
    'nombre': 'H. Ayuntamiento de Guadalajara',
    'rfc': 'HAG850101XYZ',
    'razon_social': 'Honorable Ayuntamiento de Guadalajara',
    'director_responsable': 'Lic. María González López',
    'municipio': 'Guadalajara',
    'estado': 'Jalisco'
}

agente_data = {
    'nombre': 'Carlos',
    'apellidos': 'Ramírez Sánchez',
    'credencial': 'AG-2025-001',
    'oficio': 'Notificador'
}

print("CUENTA:")
print(f"  - Nombre: {cuenta_data['contribuyente_nombre']}")
print(f"  - Apellido Paterno: {cuenta_data['contribuyente_apellido_paterno']}")
print(f"  - Apellido Materno: {cuenta_data['contribuyente_apellido_materno']}")
print(f"  - Monto Pendiente: {cuenta_data['monto_pendiente']}")
print(f"  - Fecha Vencimiento: {cuenta_data['fecha_vencimiento']}")

print("\nPROYECTO:")
print(f"  - Nombre: {proyecto_data['nombre']}")
print(f"  - Municipio: {proyecto_data['municipio']}")
print(f"  - Estado: {proyecto_data['estado']}")

print("\nAGENTE:")
print(f"  - Nombre: {agente_data['nombre']}")
print(f"  - Apellidos: {agente_data['apellidos']}")

# ==== CALCULAR VARIABLES ====
print("\n" + "=" * 80)
print("2. VARIABLES CALCULADAS AUTOMÁTICAMENTE:")
print("=" * 80)

variables_calculadas = VariablesCalculadas.combinar_todas(
    cuenta_data=cuenta_data,
    proyecto_data=proyecto_data,
    agente_data=agente_data,
    variables_extra={
        'NUMERO_OFICIO': 'OF/2025/001234',
        'FECHA_LIMITE_PAGO': '28 de febrero de 2025'
    }
)

print("\nVARIABLES COMPUESTAS (Combinación de múltiples campos):")
print("-" * 80)
print(f"  NOMBRE_CONTRIBUYENTE: {variables_calculadas['NOMBRE_CONTRIBUYENTE']}")
print(f"    -> Combina: nombre + apellido_paterno + apellido_materno\n")

print(f"  DIRECCION_CONTRIBUYENTE: {variables_calculadas['DIRECCION_CONTRIBUYENTE']}")
print(f"    -> Combina: calle + numero + colonia + cp + ciudad + estado\n")

print(f"  NOMBRE_AGENTE: {variables_calculadas['NOMBRE_AGENTE']}")
print(f"    -> Combina: nombre + apellidos\n")

print(f"  LUGAR_EXPEDICION: {variables_calculadas['LUGAR_EXPEDICION']}")
print(f"    -> Combina: municipio + estado\n")

print("\nVARIABLES FORMATEADAS:")
print("-" * 80)
print(f"  MONTO_ORIGINAL: {variables_calculadas['MONTO_ORIGINAL']}")
print(f"    -> Formatea: 10000.00 -> $10,000.00\n")

print(f"  MONTO_ACTUALIZADO: {variables_calculadas['MONTO_ACTUALIZADO']}")
print(f"    -> Formatea: 12500.50 -> $12,500.50\n")

print(f"  MONTO_PENDIENTE: {variables_calculadas['MONTO_PENDIENTE']}")
print(f"    -> Formatea: 12500.50 -> $12,500.50\n")

print(f"  FECHA_VENCIMIENTO: {variables_calculadas['FECHA_VENCIMIENTO']}")
print(f"    -> Formatea: 2025-02-15 -> 15 de febrero de 2025\n")

print(f"  FECHA_ACTUAL: {variables_calculadas['FECHA_ACTUAL']}")
print(f"    -> Fecha del sistema formateada\n")

print("\nVARIABLES INDIVIDUALES:")
print("-" * 80)
print(f"  NOMBRE: {variables_calculadas['NOMBRE']}")
print(f"  APELLIDO_PATERNO: {variables_calculadas['APELLIDO_PATERNO']}")
print(f"  APELLIDO_MATERNO: {variables_calculadas['APELLIDO_MATERNO']}")
print(f"  FOLIO: {variables_calculadas['FOLIO']}")
print(f"  RFC_CONTRIBUYENTE: {variables_calculadas['RFC_CONTRIBUYENTE']}")
print(f"  TIPO_ADEUDO: {variables_calculadas['TIPO_ADEUDO']}")

print("\nVARIABLES DEL PROYECTO:")
print("-" * 80)
print(f"  NOMBRE_MUNICIPIO: {variables_calculadas['NOMBRE_MUNICIPIO']}")
print(f"  DIRECTOR_RESPONSABLE: {variables_calculadas['DIRECTOR_RESPONSABLE']}")
print(f"  RFC_MUNICIPIO: {variables_calculadas['RFC_MUNICIPIO']}")
print(f"  RAZON_SOCIAL: {variables_calculadas['RAZON_SOCIAL']}")

print("\nVARIABLES DEL AGENTE:")
print("-" * 80)
print(f"  NOMBRE_AGENTE: {variables_calculadas['NOMBRE_AGENTE']}")
print(f"  CREDENCIAL_AGENTE: {variables_calculadas['CREDENCIAL_AGENTE']}")
print(f"  OFICIO_AGENTE: {variables_calculadas['OFICIO_AGENTE']}")

print("\nVARIABLES EXTRA (Personalizadas):")
print("-" * 80)
print(f"  NUMERO_OFICIO: {variables_calculadas['NUMERO_OFICIO']}")
print(f"  FECHA_LIMITE_PAGO: {variables_calculadas['FECHA_LIMITE_PAGO']}")

# ==== EJEMPLO DE USO EN PLANTILLA ====
print("\n" + "=" * 80)
print("3. EJEMPLO DE USO EN PLANTILLA HTML:")
print("=" * 80)

plantilla_ejemplo = """
<div style="padding: 20px;">
    <h2>CITATORIO DE COBRANZA</h2>
    <p>Oficio No. #NUMERO_OFICIO#</p>

    <div style="margin: 20px 0;">
        <strong>NOMBRE:</strong> #NOMBRE_CONTRIBUYENTE#<br>
        <strong>RFC:</strong> #RFC_CONTRIBUYENTE#<br>
        <strong>DIRECCIÓN:</strong> #DIRECCION_CONTRIBUYENTE#
    </div>

    <p>
        Se le notifica que tiene un adeudo por concepto de #TIPO_ADEUDO#
        con número de folio #FOLIO#.
    </p>

    <div style="background: #fff3cd; padding: 10px;">
        <strong>MONTO ORIGINAL:</strong> #MONTO_ORIGINAL#<br>
        <strong>MONTO ACTUALIZADO:</strong> #MONTO_ACTUALIZADO#<br>
        <strong>TOTAL A PAGAR:</strong> #MONTO_PENDIENTE#
    </div>

    <p>
        Favor de presentarse antes del #FECHA_LIMITE_PAGO#.
    </p>

    <p style="margin-top: 50px;">
        <strong>ATENTAMENTE</strong><br>
        <strong>#DIRECTOR_RESPONSABLE#</strong><br>
        Director de Ingresos<br>
        #NOMBRE_MUNICIPIO#
    </p>

    <p style="text-align: center; font-size: 10px; margin-top: 50px;">
        #LUGAR_EXPEDICION#, #FECHA_ACTUAL#
    </p>
</div>
"""

print("\nPLANTILLA HTML CON VARIABLES:")
print("-" * 80)
print(plantilla_ejemplo)

# Simular reemplazo de variables
html_procesado = plantilla_ejemplo
for variable, valor in variables_calculadas.items():
    html_procesado = html_procesado.replace(f"#{variable}#", str(valor))

print("\n" + "=" * 80)
print("4. HTML PROCESADO (con variables reemplazadas):")
print("=" * 80)
print(html_procesado)

print("\n" + "=" * 80)
print("PRUEBA COMPLETADA EXITOSAMENTE")
print("=" * 80)
print("\nRESUMEN:")
print(f"  - Variables calculadas: {len(variables_calculadas)}")
print(f"  - Variables compuestas: 4 (NOMBRE_CONTRIBUYENTE, DIRECCION_CONTRIBUYENTE, NOMBRE_AGENTE, LUGAR_EXPEDICION)")
print(f"  - Variables formateadas: 4 (montos y fechas)")
print(f"  - Variables individuales: {len(variables_calculadas) - 8}")
print("\nEl sistema combina automáticamente campos separados en variables compuestas")
print("facilitando el uso en plantillas sin necesidad de concatenar manualmente.")
