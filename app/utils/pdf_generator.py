"""
Utilidad para generación de PDFs desde HTML
Sistema Integral de Cobranza Digital

Usa WeasyPrint para convertir HTML a PDF con soporte para CSS y diseño avanzado
Alternativa: xhtml2pdf (más ligero pero menos features)

Instalación requerida:
pip install weasyprint
"""

import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import logging

# Suprimir warnings de WeasyPrint durante import
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="weasyprint")

# Redirigir stderr temporalmente para suprimir mensajes de WeasyPrint
from io import StringIO
old_stderr = sys.stderr
sys.stderr = StringIO()

try:
    from weasyprint import HTML, CSS
    from weasyprint.text.fonts import FontConfiguration
    WEASYPRINT_AVAILABLE = True
    WEASYPRINT_ERROR = None
except Exception as e:
    WEASYPRINT_AVAILABLE = False
    WEASYPRINT_ERROR = str(e)
finally:
    # Restaurar stderr
    sys.stderr = old_stderr

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generador de PDFs desde HTML con soporte para plantillas"""

    def __init__(self, output_dir: str = "uploads/documentos"):
        """
        Inicializar generador de PDF

        Args:
            output_dir: Directorio donde se guardarán los PDFs generados
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generar_pdf(
        self,
        contenido_html: str,
        nombre_archivo: Optional[str] = None,
        css_personalizado: Optional[str] = None,
        tamano_pagina: tuple = (215.9, 279.4),  # Carta en mm (8.5" x 11")
        margenes: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Generar PDF desde HTML

        Args:
            contenido_html: Contenido HTML a convertir
            nombre_archivo: Nombre del archivo PDF (sin extensión)
            css_personalizado: CSS adicional para el documento
            tamano_pagina: Tupla (ancho_mm, alto_mm) del tamaño de página
            margenes: Dict con márgenes {'top': '2cm', 'right': '2cm', 'bottom': '2cm', 'left': '2cm'}

        Returns:
            str: Ruta del archivo PDF generado

        Raises:
            RuntimeError: Si WeasyPrint no está instalado
            Exception: Si hay error al generar el PDF
        """
        if not WEASYPRINT_AVAILABLE:
            raise RuntimeError(
                "WeasyPrint no está instalado. "
                "Instalar con: pip install weasyprint"
            )

        try:
            # Generar nombre de archivo si no se proporciona
            if not nombre_archivo:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                nombre_archivo = f"documento_{timestamp}"

            # Asegurar extensión .pdf
            if not nombre_archivo.endswith('.pdf'):
                nombre_archivo += '.pdf'

            # Ruta completa del archivo
            ruta_pdf = self.output_dir / nombre_archivo

            # Configurar márgenes por defecto
            if margenes is None:
                margenes = {
                    'top': '2cm',
                    'right': '2cm',
                    'bottom': '2cm',
                    'left': '2cm'
                }

            # Construir CSS base con tamaño de página y márgenes
            ancho_mm, alto_mm = tamano_pagina
            css_base = f"""
                @page {{
                    size: {ancho_mm}mm {alto_mm}mm;
                    margin-top: {margenes['top']};
                    margin-right: {margenes['right']};
                    margin-bottom: {margenes['bottom']};
                    margin-left: {margenes['left']};
                }}

                body {{
                    font-family: 'Arial', 'Helvetica', sans-serif;
                    font-size: 12pt;
                    line-height: 1.5;
                    color: #000000;
                }}

                h1, h2, h3, h4, h5, h6 {{
                    margin-top: 0.5em;
                    margin-bottom: 0.5em;
                    font-weight: bold;
                }}

                p {{
                    margin-bottom: 1em;
                    text-align: justify;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-bottom: 1em;
                }}

                th, td {{
                    padding: 8px;
                    border: 1px solid #ddd;
                }}

                th {{
                    background-color: #f2f2f2;
                    font-weight: bold;
                }}

                .text-center {{
                    text-align: center;
                }}

                .text-right {{
                    text-align: right;
                }}

                .text-left {{
                    text-align: left;
                }}

                .bold {{
                    font-weight: bold;
                }}

                .italic {{
                    font-style: italic;
                }}

                .underline {{
                    text-decoration: underline;
                }}
            """

            # Combinar CSS base con CSS personalizado
            css_final = css_base
            if css_personalizado:
                css_final += f"\n{css_personalizado}"

            # Envolver HTML en estructura completa si no la tiene
            if not contenido_html.strip().startswith('<!DOCTYPE') and not contenido_html.strip().startswith('<html'):
                contenido_html = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <title>Documento</title>
                </head>
                <body>
                    {contenido_html}
                </body>
                </html>
                """

            # Configurar fuentes
            font_config = FontConfiguration()

            # Generar PDF
            html_doc = HTML(string=contenido_html)
            css_doc = CSS(string=css_final, font_config=font_config)

            html_doc.write_pdf(
                str(ruta_pdf),
                stylesheets=[css_doc],
                font_config=font_config
            )

            logger.info(f"PDF generado exitosamente: {ruta_pdf}")
            return str(ruta_pdf)

        except Exception as e:
            logger.error(f"Error al generar PDF: {str(e)}")
            raise Exception(f"Error al generar PDF: {str(e)}")

    def generar_pdf_desde_plantilla(
        self,
        plantilla_html: str,
        variables: Dict[str, Any],
        nombre_archivo: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generar PDF reemplazando variables en una plantilla HTML

        Args:
            plantilla_html: HTML de la plantilla con variables #VARIABLE#
            variables: Diccionario con valores de las variables
            nombre_archivo: Nombre del archivo PDF
            **kwargs: Argumentos adicionales para generar_pdf

        Returns:
            str: Ruta del archivo PDF generado
        """
        # Reemplazar variables en la plantilla
        html_procesado = plantilla_html

        for nombre_var, valor in variables.items():
            # Asegurar que el nombre de variable esté en mayúsculas
            nombre_var_upper = nombre_var.upper()
            patron = f"#{nombre_var_upper}#"

            # Convertir valor a string
            valor_str = str(valor) if valor is not None else ""

            # Reemplazar en el HTML
            html_procesado = html_procesado.replace(patron, valor_str)

        # Generar PDF
        return self.generar_pdf(html_procesado, nombre_archivo, **kwargs)

    def limpiar_archivos_antiguos(self, dias: int = 7):
        """
        Limpiar archivos PDF antiguos

        Args:
            dias: Eliminar archivos con más de N días de antigüedad
        """
        try:
            import time
            tiempo_limite = time.time() - (dias * 86400)  # días a segundos

            archivos_eliminados = 0
            for archivo in self.output_dir.glob("*.pdf"):
                if archivo.stat().st_mtime < tiempo_limite:
                    archivo.unlink()
                    archivos_eliminados += 1

            logger.info(f"Limpieza completada: {archivos_eliminados} archivo(s) eliminado(s)")
            return archivos_eliminados

        except Exception as e:
            logger.error(f"Error al limpiar archivos antiguos: {str(e)}")
            return 0


# Función de utilidad para uso directo
def generar_pdf_simple(
    html: str,
    nombre_archivo: str,
    output_dir: str = "uploads/documentos"
) -> str:
    """
    Función de utilidad para generar un PDF simple

    Args:
        html: Contenido HTML
        nombre_archivo: Nombre del archivo
        output_dir: Directorio de salida

    Returns:
        str: Ruta del PDF generado
    """
    generador = PDFGenerator(output_dir)
    return generador.generar_pdf(html, nombre_archivo)


# Tamaños de página comunes (en mm)
TAMANOS_PAGINA_COMUNES = {
    "carta": (215.9, 279.4),      # 8.5" x 11"
    "legal": (215.9, 355.6),      # 8.5" x 14"
    "oficio": (215.9, 330.2),     # 8.5" x 13"
    "a4": (210.0, 297.0),         # A4
    "a5": (148.0, 210.0),         # A5
    "tabloid": (279.4, 431.8),    # 11" x 17"
}


def obtener_tamano_pagina(nombre: str) -> tuple:
    """
    Obtener dimensiones de un tamaño de página por nombre

    Args:
        nombre: Nombre del tamaño (carta, legal, oficio, a4, etc.)

    Returns:
        tuple: (ancho_mm, alto_mm)
    """
    nombre_lower = nombre.lower()
    return TAMANOS_PAGINA_COMUNES.get(nombre_lower, TAMANOS_PAGINA_COMUNES["carta"])
