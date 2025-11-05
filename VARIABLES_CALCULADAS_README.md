# Sistema de Variables Calculadas

## Descripción

El Sistema de Variables Calculadas permite combinar automáticamente múltiples campos de la base de datos en variables compuestas, facilitando el uso en plantillas sin necesidad de concatenación manual.

Por ejemplo, en lugar de tener `#NOMBRE#`, `#APELLIDO_PATERNO#` y `#APELLIDO_MATERNO#` por separado, el sistema calcula automáticamente `#NOMBRE_CONTRIBUYENTE#` que combina los tres campos.

---

## Beneficios

✅ **Automatización**: No es necesario concatenar manualmente campos en el frontend
✅ **Consistencia**: El formato de las variables es siempre el mismo
✅ **Facilidad de uso**: Una sola variable en lugar de múltiples campos
✅ **Formateo automático**: Montos y fechas se formatean correctamente
✅ **Mantenibilidad**: Cambios en el formato se hacen en un solo lugar

---

## Variables Compuestas Disponibles

### 📋 Variables del Contribuyente

| Variable | Combina | Ejemplo |
|----------|---------|---------|
| `#NOMBRE_CONTRIBUYENTE#` | nombre + apellido_paterno + apellido_materno | "Juan Pérez García" |
| `#DIRECCION_CONTRIBUYENTE#` | calle + numero + colonia + cp + ciudad + estado | "Calle Juárez, No. 123, Col. Centro, C.P. 44100, Guadalajara, Jalisco" |

### 🏛️ Variables del Proyecto/Municipio

| Variable | Combina | Ejemplo |
|----------|---------|---------|
| `#LUGAR_EXPEDICION#` | municipio + estado | "Guadalajara, Jalisco" |

### 👤 Variables del Agente

| Variable | Combina | Ejemplo |
|----------|---------|---------|
| `#NOMBRE_AGENTE#` | nombre + apellidos | "Carlos Ramírez Sánchez" |

---

## Variables Formateadas Automáticamente

### 💰 Montos

| Variable | Formato Entrada | Formato Salida |
|----------|----------------|----------------|
| `#MONTO_ORIGINAL#` | 10000.00 | $10,000.00 |
| `#MONTO_ACTUALIZADO#` | 12500.50 | $12,500.50 |
| `#MONTO_PENDIENTE#` | 8500.75 | $8,500.75 |

### 📅 Fechas

| Variable | Formato Entrada | Formato Salida |
|----------|----------------|----------------|
| `#FECHA_VENCIMIENTO#` | 2025-02-15 | "15 de febrero de 2025" |
| `#FECHA_ACTUAL#` | (sistema) | "16 de octubre de 2025" |
| `#FECHA_ACTUAL_CORTA#` | (sistema) | "16/10/2025" |
| `#MES_ANIO#` | (sistema) | "Octubre de 2025" |
| `#ANIO_ACTUAL#` | (sistema) | "2025" |

---

## Cómo Usar

### Opción 1: Usar el Endpoint `/generar-automatico` (Recomendado)

Este endpoint consulta automáticamente la base de datos y calcula todas las variables.

**Request:**
```json
POST /api/documentos/generar-automatico

{
  "plantilla_id": 1,
  "cuenta_id": 123,
  "proyecto_id": 1,
  "agente_id": 45,
  "variables_extra": {
    "NUMERO_OFICIO": "OF/2025/001234"
  },
  "generar_pdf": false
}
```

**Response:**
```json
{
  "success": true,
  "message": "Vista preliminar generada con variables calculadas automáticamente",
  "data": {
    "html_renderizado": "<div>...</div>",
    "plantilla_nombre": "Citatorio de Cobranza",
    "plantilla_codigo": "CIT-PRED-2025",
    "variables_calculadas": {
      "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
      "DIRECCION_CONTRIBUYENTE": "Calle Juárez, No. 123...",
      "MONTO_PENDIENTE": "$12,500.50",
      "FECHA_VENCIMIENTO": "15 de febrero de 2025",
      "NOMBRE_AGENTE": "Carlos Ramírez Sánchez",
      "LUGAR_EXPEDICION": "Guadalajara, Jalisco",
      "FECHA_ACTUAL": "16 de octubre de 2025"
    },
    "fuentes_datos": {
      "cuenta": true,
      "proyecto": true,
      "agente": true
    }
  }
}
```

### Opción 2: Calcular Variables Manualmente (Python)

Si necesitas calcular variables fuera de un endpoint:

```python
from app.utils.variables_calculadas import VariablesCalculadas

# Datos desde la base de datos
cuenta_data = {
    'contribuyente_nombre': 'Juan',
    'contribuyente_apellido_paterno': 'Pérez',
    'contribuyente_apellido_materno': 'García',
    'monto_pendiente': 12500.50,
    # ... más campos
}

proyecto_data = {
    'nombre': 'H. Ayuntamiento de Guadalajara',
    'municipio': 'Guadalajara',
    'estado': 'Jalisco',
    # ... más campos
}

# Calcular todas las variables
variables = VariablesCalculadas.combinar_todas(
    cuenta_data=cuenta_data,
    proyecto_data=proyecto_data,
    variables_extra={'NUMERO_OFICIO': 'OF/2025/001'}
)

# Resultado:
# {
#   'NOMBRE_CONTRIBUYENTE': 'Juan Pérez García',
#   'MONTO_PENDIENTE': '$12,500.50',
#   'LUGAR_EXPEDICION': 'Guadalajara, Jalisco',
#   ...
# }
```

---

## Ejemplo Completo: Plantilla + Variables Calculadas

### Plantilla HTML:

```html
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
```

### Documento Generado:

```html
<div style="padding: 20px;">
    <h2>CITATORIO DE COBRANZA</h2>
    <p>Oficio No. OF/2025/001234</p>

    <div style="margin: 20px 0;">
        <strong>NOMBRE:</strong> Juan Pérez García<br>
        <strong>RFC:</strong> PEGJ850101ABC<br>
        <strong>DIRECCIÓN:</strong> Calle Juárez, No. 123, Col. Centro, C.P. 44100, Guadalajara, Jalisco
    </div>

    <p>
        Se le notifica que tiene un adeudo por concepto de Impuesto Predial
        con número de folio 2025-001234.
    </p>

    <div style="background: #fff3cd; padding: 10px;">
        <strong>MONTO ORIGINAL:</strong> $10,000.00<br>
        <strong>MONTO ACTUALIZADO:</strong> $12,500.50<br>
        <strong>TOTAL A PAGAR:</strong> $12,500.50
    </div>

    <p>
        Favor de presentarse antes del 28 de febrero de 2025.
    </p>

    <p style="margin-top: 50px;">
        <strong>ATENTAMENTE</strong><br>
        <strong>Lic. María González López</strong><br>
        Director de Ingresos<br>
        H. Ayuntamiento de Guadalajara
    </p>

    <p style="text-align: center; font-size: 10px; margin-top: 50px;">
        Guadalajara, Jalisco, 16 de octubre de 2025
    </p>
</div>
```

---

## Lista Completa de Variables

### Variables de Cuenta

| Variable | Tipo | Descripción |
|----------|------|-------------|
| `NOMBRE` | Simple | Nombre del contribuyente |
| `APELLIDO_PATERNO` | Simple | Apellido paterno |
| `APELLIDO_MATERNO` | Simple | Apellido materno |
| `NOMBRE_CONTRIBUYENTE` | **Compuesta** | Nombre completo (nombre + apellidos) |
| `RFC_CONTRIBUYENTE` | Simple | RFC del contribuyente |
| `DIRECCION_CONTRIBUYENTE` | **Compuesta** | Dirección completa formateada |
| `FOLIO` | Simple | Folio de la cuenta |
| `TIPO_ADEUDO` | Simple | Tipo de adeudo |
| `MONTO_ORIGINAL` | **Formateada** | Monto original ($10,000.00) |
| `MONTO_ACTUALIZADO` | **Formateada** | Monto actualizado ($12,500.50) |
| `MONTO_PENDIENTE` | **Formateada** | Monto pendiente ($8,500.75) |
| `FECHA_VENCIMIENTO` | **Formateada** | Fecha de vencimiento (15 de enero de 2025) |

### Variables de Proyecto

| Variable | Tipo | Descripción |
|----------|------|-------------|
| `NOMBRE_MUNICIPIO` | Simple | Nombre del municipio/proyecto |
| `DIRECTOR_RESPONSABLE` | Simple | Nombre del director responsable |
| `RFC_MUNICIPIO` | Simple | RFC del municipio |
| `RAZON_SOCIAL` | Simple | Razón social |
| `LUGAR_EXPEDICION` | **Compuesta** | Municipio + Estado |
| `ESTADO` | Simple | Estado |
| `MUNICIPIO` | Simple | Municipio |

### Variables de Agente

| Variable | Tipo | Descripción |
|----------|------|-------------|
| `NOMBRE_AGENTE` | **Compuesta** | Nombre completo del agente |
| `CREDENCIAL_AGENTE` | Simple | Credencial del agente |
| `OFICIO_AGENTE` | Simple | Oficio del agente |

### Variables del Sistema

| Variable | Tipo | Descripción |
|----------|------|-------------|
| `FECHA_ACTUAL` | **Formateada** | Fecha actual (16 de octubre de 2025) |
| `FECHA_ACTUAL_CORTA` | **Formateada** | Fecha actual corta (16/10/2025) |
| `ANIO_ACTUAL` | Simple | Año actual (2025) |
| `MES_ANIO` | **Formateada** | Mes y año (Octubre de 2025) |

---

## Agregar Nuevas Variables Calculadas

Para agregar una nueva variable compuesta, edita `app/utils/variables_calculadas.py`:

```python
class VariablesCalculadas:

    @staticmethod
    def calcular_desde_cuenta(cuenta_data: Dict[str, Any]) -> Dict[str, Any]:
        variables = {}

        # Agregar nueva variable compuesta
        if 'campo1' in cuenta_data and 'campo2' in cuenta_data:
            campo1 = cuenta_data.get('campo1', '').strip()
            campo2 = cuenta_data.get('campo2', '').strip()

            # Combinar campos
            variables['MI_NUEVA_VARIABLE'] = f"{campo1} - {campo2}"

        return variables
```

---

## Testing

Ejecuta el script de prueba para verificar el funcionamiento:

```bash
python test_variables_calculadas.py
```

Salida esperada:
```
================================================================================
PRUEBA DEL SISTEMA DE VARIABLES CALCULADAS
================================================================================

VARIABLES COMPUESTAS:
  NOMBRE_CONTRIBUYENTE: Juan Pérez García
  DIRECCION_CONTRIBUYENTE: Calle Juárez, No. 123, Col. Centro...

VARIABLES FORMATEADAS:
  MONTO_PENDIENTE: $12,500.50
  FECHA_VENCIMIENTO: 15 de febrero de 2025

...

PRUEBA COMPLETADA EXITOSAMENTE
```

---

## Preguntas Frecuentes

### ¿Qué pasa si un campo está vacío?

El sistema maneja campos vacíos correctamente. Por ejemplo, si `apellido_materno` está vacío, `NOMBRE_CONTRIBUYENTE` será "Juan Pérez" en lugar de "Juan Pérez  " (con espacios extra).

### ¿Puedo sobrescribir una variable calculada?

Sí, usa el parámetro `variables_extra` para sobrescribir cualquier variable:

```json
{
  "variables_extra": {
    "NOMBRE_CONTRIBUYENTE": "Nombre Personalizado"
  }
}
```

### ¿Qué pasa si no proporciono cuenta_id?

El sistema solo calculará las variables disponibles. Si no hay `cuenta_id`, no se calcularán variables de cuenta, pero sí las del proyecto y agente si se proporcionan.

### ¿Cómo agrego mis propias variables personalizadas?

Usa el campo `variables_extra` en el request:

```json
{
  "variables_extra": {
    "MI_VARIABLE": "Mi valor",
    "OTRA_VARIABLE": "Otro valor"
  }
}
```

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                   Endpoint /generar-automatico              │
│                                                             │
│  1. Recibe: plantilla_id, cuenta_id, proyecto_id, agente_id│
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Consulta Base de Datos (SQLAlchemy)            │
│                                                             │
│  - SELECT * FROM cuenta WHERE id = cuenta_id                │
│  - SELECT * FROM proyecto WHERE id = proyecto_id            │
│  - SELECT * FROM agente WHERE id = agente_id                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│            VariablesCalculadas.combinar_todas()             │
│                                                             │
│  ├─ calcular_desde_cuenta(cuenta_data)                      │
│  │   └─ NOMBRE_CONTRIBUYENTE = nombre + apellidos          │
│  │   └─ MONTO_PENDIENTE = formatear_moneda(monto)          │
│  ├─ calcular_desde_proyecto(proyecto_data)                  │
│  │   └─ LUGAR_EXPEDICION = municipio + estado              │
│  ├─ calcular_desde_agente(agente_data)                      │
│  │   └─ NOMBRE_AGENTE = nombre + apellidos                 │
│  └─ calcular_fechas_sistema()                               │
│      └─ FECHA_ACTUAL = formatear_fecha(hoy)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│        PlantillaController.reemplazar_variables()           │
│                                                             │
│  Reemplaza #VARIABLE# → valor en el HTML                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   Retorna Resultado                         │
│                                                             │
│  - HTML renderizado (si generar_pdf=false)                  │
│  - PDF URL (si generar_pdf=true)                            │
└─────────────────────────────────────────────────────────────┘
```

---

## Archivos Relacionados

- **Utilidad principal**: `app/utils/variables_calculadas.py`
- **Endpoint**: `app/routes/documento_routes.py` → `/generar-automatico`
- **Schema**: `app/schemas/plantilla_schema.py` → `DocumentoAutoRequest`
- **Test**: `test_variables_calculadas.py`
- **Documentación**: `VARIABLES_CALCULADAS_README.md` (este archivo)

---

## Resumen

El sistema de variables calculadas **simplifica enormemente** la generación de documentos al:

1. ✅ Combinar automáticamente campos relacionados
2. ✅ Formatear montos y fechas correctamente
3. ✅ Eliminar la necesidad de concatenación manual
4. ✅ Mantener consistencia en todo el sistema
5. ✅ Facilitar el mantenimiento y cambios futuros

**Uso recomendado**: Siempre usar el endpoint `/generar-automatico` para generar documentos, ya que calcula automáticamente todas las variables necesarias desde la base de datos.
