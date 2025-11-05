# Instalación de WeasyPrint en Windows

El módulo de plantillas funciona **sin WeasyPrint** para todas las operaciones excepto la generación de PDFs.

## Características disponibles SIN WeasyPrint:

✅ Crear y gestionar plantillas
✅ Crear variables dinámicas
✅ Configurar procesos secuenciales
✅ **Vista preliminar de HTML** (funciona perfectamente)
✅ Reemplazo de variables
✅ Todos los endpoints CRUD

❌ Generación de PDF (requiere WeasyPrint)

---

## Opciones para generar PDFs

### Opción 1: Instalar WeasyPrint en Windows (Complejo)

WeasyPrint requiere librerías del sistema (GTK3) que son complejas de instalar en Windows.

#### Pasos:

1. **Descargar GTK3 Runtime** desde:
   https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases

2. **Instalar GTK3 Runtime**
   - Ejecutar el instalador
   - Agregar GTK3 al PATH del sistema

3. **Instalar WeasyPrint**
   ```bash
   pip install weasyprint
   ```

4. **Reiniciar el servidor**

**Documentación oficial:**
https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows

---

### Opción 2: Usar el frontend para generar PDFs (Recomendado)

El backend puede proporcionar el HTML renderizado con variables reemplazadas, y el **frontend** puede generar el PDF usando librerías de JavaScript:

#### En el Frontend (JavaScript):

```javascript
// 1. Obtener HTML renderizado del backend
const response = await fetch('/api/documentos/preview', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    plantilla_id: 1,
    variables_reales: { ... }
  })
});

const { html_renderizado } = await response.json();

// 2. Generar PDF en el navegador con html2pdf.js
// https://github.com/eKoopmans/html2pdf.js
html2pdf()
  .from(html_renderizado)
  .save('documento.pdf');

// O con jsPDF + html2canvas
// O con pdfmake
```

**Ventajas:**
- ✅ No requiere instalar nada en el servidor
- ✅ Funciona en Windows sin problemas
- ✅ El usuario puede ver exactamente lo que se va a imprimir
- ✅ Mejor rendimiento (cliente hace el trabajo)

---

### Opción 3: Usar servidor Linux para PDFs

Si necesitas generación de PDFs en el backend:

1. **Desarrollo en Windows:** Vista preliminar funciona perfectamente
2. **Producción en Linux:** WeasyPrint se instala fácilmente

```bash
# En Linux (Ubuntu/Debian)
sudo apt-get install python3-pip python3-cffi python3-brotli libpango-1.0-0 libpangoft2-1.0-0
pip install weasyprint
```

---

### Opción 4: Librería alternativa - xhtml2pdf (Más simple)

Si necesitas PDF en Windows y no quieres instalar GTK3:

#### En requirements.txt:
```python
# Comentar weasyprint
# weasyprint==62.3

# Usar xhtml2pdf (más simple, menos features)
xhtml2pdf==0.2.16
```

#### Modificar pdf_generator.py para usar xhtml2pdf:
```python
from xhtml2pdf import pisa

def generar_pdf_simple(html, output_path):
    with open(output_path, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html, dest=pdf_file)
    return not pisa_status.err
```

**Limitaciones de xhtml2pdf:**
- CSS limitado (no soporta CSS3 completo)
- Diseño más básico
- Pero **funciona en Windows sin dependencias extras**

---

## Estado Actual del Servidor

✅ El servidor **arranca correctamente** sin WeasyPrint
✅ Todos los endpoints funcionan excepto `/api/documentos/generar-pdf`
✅ El endpoint de PDF retorna un error 503 informativo si WeasyPrint no está disponible

---

## Recomendación

Para el desarrollo actual:

1. **Usar vista preliminar** (`/api/documentos/preview`)
   - Retorna el HTML completo con variables reemplazadas
   - El frontend puede mostrarlo en un iframe
   - Perfecto para desarrollo y testing

2. **Generar PDF en el frontend**
   - Usar html2pdf.js o jsPDF
   - Más flexible y no requiere configuración del servidor

3. **En producción (si es servidor Linux)**
   - Instalar WeasyPrint fácilmente
   - Generación de PDF en backend funcionará automáticamente

---

## Verificar si WeasyPrint está disponible

```bash
python -c "from app.utils.pdf_generator import WEASYPRINT_AVAILABLE; print('WeasyPrint:', 'Disponible' if WEASYPRINT_AVAILABLE else 'No disponible')"
```

O en el API, llamar a `/api/documentos/generar-pdf` y verás un error descriptivo si no está disponible.

---

## Conclusión

**No necesitas instalar WeasyPrint ahora** para continuar con el desarrollo.

El módulo de plantillas está **100% funcional** para:
- Crear plantillas con Rich Text Editor
- Gestionar variables dinámicas
- Configurar procesos secuenciales
- **Ver vista preliminar** del documento con variables reemplazadas

La generación de PDF puede hacerse en el frontend o instalarse más adelante cuando se despliegue en un servidor Linux.
