# Módulo de Gestión de Plantillas y Documentos

Sistema Integral de Cobranza Digital - Backend

## Descripción General

Este módulo proporciona un sistema completo para la gestión de plantillas de documentos legales y administrativos, con las siguientes características:

- **Editor Rich Text**: Soporte para HTML del frontend con Rich Text Editor
- **Variables Dinámicas**: Sistema de variables con formato `#NOMBREVARIABLE#`
- **Múltiples Tamaños**: Carta, Legal, Oficio, A4, etc. (configurables)
- **Procesos Secuenciales**: Definición de flujos de impresión con días de espera
- **Generación de PDF**: Vista preliminar y exportación a PDF
- **Personalización**: CSS personalizado, encabezados y pies de página

---

## Estructura de Tablas

### 1. `tamanos_pagina`
Tamaños de página configurables para documentos.

**Campos principales:**
- `nombre`: Carta, Legal, Oficio, A4, etc.
- `ancho_mm`: Ancho en milímetros
- `alto_mm`: Alto en milímetros

### 2. `variables_dinamicas`
Variables disponibles para usar en plantillas.

**Campos principales:**
- `nombre`: Nombre de la variable (ej: `NOMBRE_CONTRIBUYENTE`)
- `tipo_dato`: texto, numero, fecha, moneda, booleano
- `categoria`: contribuyente, cuenta, proyecto, agente, fecha, sistema

### 3. `plantillas`
Plantillas de documentos con contenido HTML.

**Campos principales:**
- `codigo`: Código único (ej: `OF-CITATORIO-001`)
- `nombre`: Nombre descriptivo
- `tipo`: oficio, notificacion, carta, citatorio, requerimiento, acta
- `categoria`: administrativa, judicial, informativa, legal
- `contenido_html`: HTML del Rich Text Editor
- `tamano_pagina_id`: Referencia al tamaño de página
- `variables_utilizadas`: JSON con IDs de variables
- `estilos_css`: CSS personalizado
- `encabezado_html`: HTML del encabezado
- `pie_pagina_html`: HTML del pie de página

### 4. `procesos`
Procesos de impresión secuencial.

**Campos principales:**
- `nombre`: Nombre del proceso
- `descripcion`: Descripción detallada
- `tipo_adeudo`: Tipo de adeudo aplicable

### 5. `procesos_plantillas`
Relación entre procesos y plantillas con configuración.

**Campos principales:**
- `secuencia`: Orden de ejecución (1, 2, 3...)
- `dias_espera`: Días desde el documento anterior
- `porcentaje_avance`: Porcentaje de avance (0-100)
- `status_impresion`: pendiente, en_proceso, completado, cancelado
- `status_ejecucion`: no_iniciado, en_ejecucion, finalizado

---

## Endpoints de la API

### Tamaños de Página

#### `POST /api/plantillas/tamanos-pagina`
Crear nuevo tamaño de página.

```json
{
  "nombre": "Carta",
  "descripcion": "Tamaño carta estándar",
  "ancho_mm": 215.9,
  "alto_mm": 279.4,
  "activo": true
}
```

#### `GET /api/plantillas/tamanos-pagina`
Listar tamaños de página.

Query params: `skip`, `limit`, `activo`

#### `GET /api/plantillas/tamanos-pagina/{id}`
Obtener tamaño específico.

#### `PUT /api/plantillas/tamanos-pagina/{id}`
Actualizar tamaño.

#### `DELETE /api/plantillas/tamanos-pagina/{id}`
Eliminar tamaño (solo si no tiene plantillas).

---

### Variables Dinámicas

#### `POST /api/plantillas/variables`
Crear nueva variable dinámica.

```json
{
  "nombre": "NOMBRE_CONTRIBUYENTE",
  "descripcion": "Nombre completo del contribuyente",
  "tipo_dato": "texto",
  "ejemplo": "Juan Pérez García",
  "categoria": "contribuyente",
  "activa": true
}
```

#### `GET /api/plantillas/variables`
Listar variables dinámicas.

Query params: `skip`, `limit`, `categoria`, `activa`

#### `GET /api/plantillas/variables/{id}`
Obtener variable específica.

#### `PUT /api/plantillas/variables/{id}`
Actualizar variable.

#### `DELETE /api/plantillas/variables/{id}`
Eliminar variable.

---

### Plantillas

#### `POST /api/plantillas/plantillas`
Crear nueva plantilla.

```json
{
  "codigo": "OF-CITATORIO-001",
  "nombre": "Citatorio de Cobranza",
  "descripcion": "Citatorio para contribuyentes con adeudo",
  "tipo": "citatorio",
  "categoria": "legal",
  "folio_prefijo": "CIT-",
  "concepto": "Citatorio de Cobranza",
  "contenido_html": "<p>Estimado #NOMBRE_CONTRIBUYENTE#...</p>",
  "tamano_pagina_id": 1,
  "variables_utilizadas": "[1, 2, 3]",
  "estilos_css": ".bold { font-weight: bold; }",
  "encabezado_html": "<div>Logo y membrete</div>",
  "pie_pagina_html": "<div>Pie de página</div>",
  "activa": true,
  "creado_por": 1
}
```

**Nota**: Las variables se extraen automáticamente del HTML usando el formato `#VARIABLE#`.

#### `GET /api/plantillas/plantillas`
Listar plantillas.

Query params: `skip`, `limit`, `tipo`, `categoria`, `activa`, `busqueda`

#### `GET /api/plantillas/plantillas/{id}`
Obtener plantilla específica.

Query params: `incluir_relaciones`

#### `PUT /api/plantillas/plantillas/{id}`
Actualizar plantilla.

#### `DELETE /api/plantillas/plantillas/{id}`
Desactivar plantilla (soft delete).

---

### Procesos

#### `POST /api/plantillas/procesos`
Crear nuevo proceso con plantillas.

```json
{
  "nombre": "Proceso de Cobro Estándar",
  "descripcion": "Flujo de documentos para cobro administrativo",
  "tipo_adeudo": "predial",
  "activo": true,
  "plantillas": [
    {
      "plantilla_id": 1,
      "secuencia": 1,
      "dias_espera": 0,
      "porcentaje_avance": 33.33,
      "status_impresion": "pendiente",
      "status_ejecucion": "no_iniciado",
      "requiere_aprobacion": false,
      "genera_notificacion": true
    },
    {
      "plantilla_id": 2,
      "secuencia": 2,
      "dias_espera": 5,
      "porcentaje_avance": 66.66,
      "status_impresion": "pendiente",
      "status_ejecucion": "no_iniciado"
    },
    {
      "plantilla_id": 3,
      "secuencia": 3,
      "dias_espera": 5,
      "porcentaje_avance": 100.0,
      "status_impresion": "pendiente",
      "status_ejecucion": "no_iniciado"
    }
  ]
}
```

#### `GET /api/plantillas/procesos`
Listar procesos.

#### `GET /api/plantillas/procesos/{id}`
Obtener proceso específico con sus plantillas.

#### `PUT /api/plantillas/procesos/{id}`
Actualizar proceso.

#### `POST /api/plantillas/procesos/{id}/plantillas`
Agregar plantilla a proceso existente.

#### `DELETE /api/plantillas/procesos/{id}`
Desactivar proceso.

---

### Generación de Documentos

#### `POST /api/documentos/preview`
Vista preliminar de plantilla con variables reemplazadas.

```json
{
  "plantilla_id": 1,
  "variables_reales": {
    "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
    "FOLIO": "2024-001234",
    "MONTO_ADEUDO": "$15,000.00",
    "FECHA_ACTUAL": "15 de enero de 2025"
  }
}
```

**Respuesta:**
```json
{
  "success": true,
  "data": {
    "html_renderizado": "<p>Estimado Juan Pérez García...</p>",
    "plantilla_nombre": "Citatorio de Cobranza",
    "plantilla_codigo": "OF-CITATORIO-001",
    "variables_reemplazadas": ["NOMBRE_CONTRIBUYENTE", "FOLIO", ...]
  }
}
```

#### `POST /api/documentos/generar-pdf`
Generar PDF desde plantilla.

```json
{
  "plantilla_id": 1,
  "cuenta_id": 123,
  "variables_reales": {
    "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
    "FOLIO": "2024-001234"
  },
  "formato": "pdf"
}
```

**Respuesta:**
```json
{
  "success": true,
  "data": {
    "pdf_url": "/uploads/documentos/OF-CITATORIO-001_2024-001234_20250116_143052.pdf",
    "nombre_archivo": "OF-CITATORIO-001_2024-001234_20250116_143052.pdf",
    "plantilla_codigo": "OF-CITATORIO-001",
    "tamano_pagina": {
      "nombre": "Carta",
      "ancho_mm": 215.9,
      "alto_mm": 279.4
    }
  }
}
```

#### `POST /api/documentos/reemplazar-variables`
Utilidad para reemplazar variables en HTML sin plantilla.

```json
{
  "contenido_html": "<p>Estimado #NOMBRE#, su folio es #FOLIO#</p>",
  "variables_reales": {
    "NOMBRE": "Juan Pérez",
    "FOLIO": "2024-001"
  }
}
```

#### `GET /api/documentos/descargar/{nombre_archivo}`
Descargar documento PDF generado.

---

## Sistema de Variables Dinámicas

### Formato
Las variables se definen con el formato: `#NOMBREVARIABLE#`

### Categorías de Variables

#### Contribuyente
- `#NOMBRE_CONTRIBUYENTE#`
- `#RFC_CONTRIBUYENTE#`
- `#DIRECCION_CONTRIBUYENTE#`

#### Cuenta
- `#FOLIO#`
- `#TIPO_ADEUDO#`
- `#MONTO_ORIGINAL#`
- `#MONTO_ACTUALIZADO#`
- `#MONTO_PENDIENTE#`
- `#FECHA_VENCIMIENTO#`
- `#EJERCICIO_FISCAL#`

#### Proyecto/Municipio
- `#NOMBRE_MUNICIPIO#`
- `#ESTADO#`
- `#RFC_MUNICIPIO#`
- `#DIRECTOR_RESPONSABLE#`

#### Agente/Notificador
- `#NOMBRE_AGENTE#`
- `#CREDENCIAL_AGENTE#`
- `#OFICIO_AGENTE#`

#### Fecha
- `#FECHA_ACTUAL#`
- `#FECHA_NOTIFICACION#`
- `#FECHA_LIMITE_PAGO#`

#### Sistema
- `#NUMERO_OFICIO#`
- `#FOLIO_DOCUMENTO#`
- `#LUGAR_EXPEDICION#`

### Uso en HTML del Rich Text Editor

```html
<div style="text-align: center;">
  <h2>CITATORIO DE COBRANZA</h2>
  <p>Oficio No. #NUMERO_OFICIO#</p>
</div>

<p>Fecha: #FECHA_ACTUAL#</p>

<p>
  <strong>NOMBRE:</strong> #NOMBRE_CONTRIBUYENTE#<br>
  <strong>RFC:</strong> #RFC_CONTRIBUYENTE#<br>
  <strong>DIRECCIÓN:</strong> #DIRECCION_CONTRIBUYENTE#
</p>

<p style="text-align: justify;">
  Por medio del presente se le notifica que tiene un adeudo pendiente
  por concepto de <strong>#TIPO_ADEUDO#</strong> con folio <strong>#FOLIO#</strong>,
  por un monto de <strong>#MONTO_ACTUALIZADO#</strong>.
</p>

<p>
  Se le otorga un plazo hasta el día <strong>#FECHA_LIMITE_PAGO#</strong>
  para realizar el pago correspondiente.
</p>

<p style="margin-top: 50px;">
  Atentamente,<br>
  <strong>#DIRECTOR_RESPONSABLE#</strong><br>
  Director de Ingresos
</p>
```

---

## Instalación y Configuración

### 1. Instalar dependencias

```bash
pip install weasyprint
```

**Nota**: WeasyPrint requiere librerías del sistema:

- **Windows**: Instalar GTK3 Runtime
- **Linux**: `sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0`
- **macOS**: `brew install cairo pango gdk-pixbuf libffi`

### 2. Crear directorio de uploads

```bash
mkdir -p uploads/documentos
```

### 3. Ejecutar migraciones

Las tablas se crean automáticamente al iniciar la aplicación gracias a SQLAlchemy.

### 4. Insertar datos iniciales

```bash
python -m app.utils.datos_iniciales_plantillas
```

Esto insertará:
- 6 tamaños de página (Carta, Legal, Oficio, A4, A5, Tabloid)
- 25+ variables dinámicas comunes

---

## Ejemplo de Flujo Completo

### 1. Crear Tamaños y Variables (Datos Iniciales)

```bash
python -m app.utils.datos_iniciales_plantillas
```

### 2. Crear una Plantilla

```http
POST /api/plantillas/plantillas
Content-Type: application/json

{
  "codigo": "OF-CITATORIO-001",
  "nombre": "Citatorio de Cobranza Predial",
  "tipo": "citatorio",
  "categoria": "legal",
  "contenido_html": "<p>Estimado #NOMBRE_CONTRIBUYENTE#, tiene un adeudo de #MONTO_ACTUALIZADO#</p>",
  "tamano_pagina_id": 1,
  "creado_por": 1
}
```

### 3. Vista Preliminar

```http
POST /api/documentos/preview
Content-Type: application/json

{
  "plantilla_id": 1,
  "variables_reales": {
    "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
    "MONTO_ACTUALIZADO": "$15,000.00"
  }
}
```

### 4. Generar PDF

```http
POST /api/documentos/generar-pdf
Content-Type: application/json

{
  "plantilla_id": 1,
  "cuenta_id": 123,
  "variables_reales": {
    "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
    "MONTO_ACTUALIZADO": "$15,000.00",
    "FOLIO": "2024-001234"
  }
}
```

### 5. Crear Proceso Secuencial

```http
POST /api/plantillas/procesos
Content-Type: application/json

{
  "nombre": "Proceso de Cobro Predial",
  "tipo_adeudo": "predial",
  "plantillas": [
    {
      "plantilla_id": 1,
      "secuencia": 1,
      "dias_espera": 0,
      "porcentaje_avance": 33.33
    },
    {
      "plantilla_id": 2,
      "secuencia": 2,
      "dias_espera": 5,
      "porcentaje_avance": 66.66
    },
    {
      "plantilla_id": 3,
      "secuencia": 3,
      "dias_espera": 5,
      "porcentaje_avance": 100.0
    }
  ]
}
```

---

## Integración con Frontend

### Rich Text Editor

El backend acepta HTML generado por cualquier Rich Text Editor (TinyMCE, Quill, CKEditor, etc.).

**Recomendaciones:**
- Usar estilos inline para garantizar la apariencia en el PDF
- Evitar JavaScript y elementos interactivos
- Probar la vista preliminar antes de generar el PDF

### Inserción de Variables

El frontend debe permitir al usuario insertar variables fácilmente:

```javascript
// Ejemplo con TinyMCE
tinymce.activeEditor.insertContent('#NOMBRE_CONTRIBUYENTE#');

// Ejemplo con selector de variables
const insertarVariable = (nombreVariable) => {
  const variableFormateada = `#${nombreVariable.toUpperCase()}#`;
  editor.insertContent(variableFormateada);
};
```

### Vista Preliminar

```javascript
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
  // Mostrar data.html_renderizado en un iframe o div
  document.getElementById('preview').innerHTML = data.data.html_renderizado;
};
```

---

## Arquitectura del Módulo

```
app/
├── models/
│   └── models.py                 # Modelos SQLAlchemy
├── schemas/
│   └── plantilla_schema.py       # Schemas Pydantic
├── controllers/
│   └── plantilla_controller.py   # Lógica de negocio
├── routes/
│   ├── plantilla_routes.py       # Endpoints CRUD
│   └── documento_routes.py       # Endpoints de generación
└── utils/
    ├── pdf_generator.py          # Generador de PDF
    └── datos_iniciales_plantillas.py  # Datos de prueba
```

---

## Características Técnicas

### Variables Dinámicas
- **Extracción automática**: Las variables se extraen del HTML al crear/actualizar la plantilla
- **Validación**: Se verifica que las variables existan en la base de datos
- **Formato estricto**: Solo acepta `#VARIABLE#` en mayúsculas

### Generación de PDF
- **WeasyPrint**: Motor de renderizado HTML a PDF
- **CSS completo**: Soporte para CSS3 y diseño avanzado
- **Múltiples tamaños**: Configuración dinámica del tamaño de página
- **Márgenes personalizados**: Control total de márgenes

### Procesos Secuenciales
- **Flujos configurables**: Define secuencias de documentos
- **Días de espera**: Programación de tiempos entre documentos
- **Porcentaje de avance**: Seguimiento del progreso
- **Estados múltiples**: Control de impresión y ejecución

---

## Próximos Pasos Sugeridos

1. **Integración con cuentas**: Conectar con el módulo de cuentas para auto-llenar variables
2. **Historial de documentos**: Guardar documentos generados en `documentos_generados`
3. **Firmas digitales**: Agregar soporte para firma electrónica
4. **Plantillas predefinidas**: Crear biblioteca de plantillas comunes
5. **Exportación múltiple**: Generar lotes de documentos
6. **Notificaciones automáticas**: Enviar documentos por correo/WhatsApp

---

## Soporte y Mantenimiento

- **Logs**: Los errores se registran en el logger de la aplicación
- **Limpieza de archivos**: Usar `PDFGenerator.limpiar_archivos_antiguos(dias=7)`
- **Respaldos**: Respaldar la carpeta `uploads/documentos` regularmente

---

## Contacto

Sistema desarrollado para el módulo de Proyectos del Sistema Integral de Cobranza Digital.

**Fecha**: Enero 2025
**Versión**: 1.0.0
