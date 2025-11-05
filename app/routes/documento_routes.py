"""
Rutas REST API para generación y exportación de documentos
Sistema Integral de Cobranza Digital
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, Body, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.controllers.plantilla_controller import PlantillaController
from app.models.models import Cuenta, Proyecto, Agente
from sqlalchemy import select
from app.schemas.plantilla_schema import (
    PlantillaPreviewRequest,
    PlantillaPreviewResponse,
    DocumentoExportRequest,
    DocumentoAutoRequest
)
from app.utils.response_util import success_response, error_response
from app.utils.variables_calculadas import VariablesCalculadas
# Importación opcional de PDF generator
try:
    from app.utils.pdf_generator import PDFGenerator, obtener_tamano_pagina
    PDF_AVAILABLE = True
except ImportError as e:
    PDF_AVAILABLE = False
    PDF_IMPORT_ERROR = str(e)

# Crear router
router = APIRouter(prefix="/api/documentos", tags=["Generación de Documentos"])


@router.post(
    "/preview",
    response_model=dict,
    summary="Vista preliminar de plantilla",
    description="Generar vista preliminar de una plantilla con variables reales"
)
async def vista_preliminar_plantilla(
    data: PlantillaPreviewRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generar vista preliminar de una plantilla con variables reemplazadas

    - **plantilla_id**: ID de la plantilla
    - **variables_reales**: Diccionario con valores reales de las variables

    Ejemplo:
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

    Retorna el HTML con las variables reemplazadas para mostrar en el frontend
    """
    try:
        # Obtener plantilla
        plantilla = await PlantillaController.obtener_plantilla(
            db, data.plantilla_id, incluir_relaciones=True
        )

        # Reemplazar variables en el HTML
        html_renderizado = PlantillaController.reemplazar_variables(
            plantilla.contenido_html,
            data.variables_reales
        )

        # También reemplazar en encabezado y pie de página si existen
        encabezado_renderizado = None
        if plantilla.encabezado_html:
            encabezado_renderizado = PlantillaController.reemplazar_variables(
                plantilla.encabezado_html,
                data.variables_reales
            )

        pie_pagina_renderizado = None
        if plantilla.pie_pagina_html:
            pie_pagina_renderizado = PlantillaController.reemplazar_variables(
                plantilla.pie_pagina_html,
                data.variables_reales
            )

        # Combinar encabezado, contenido y pie de página
        html_completo = ""
        if encabezado_renderizado:
            html_completo += f'<div class="encabezado">{encabezado_renderizado}</div>'
        html_completo += f'<div class="contenido">{html_renderizado}</div>'
        if pie_pagina_renderizado:
            html_completo += f'<div class="pie-pagina">{pie_pagina_renderizado}</div>'

        return success_response(
            data={
                "html_renderizado": html_completo,
                "plantilla_nombre": plantilla.nombre,
                "plantilla_codigo": plantilla.codigo,
                "variables_reemplazadas": list(data.variables_reales.keys())
            },
            message="Vista preliminar generada exitosamente"
        )

    except Exception as e:
        return error_response(str(e))


@router.post(
    "/generar-pdf",
    response_model=dict,
    summary="Generar PDF desde plantilla",
    description="Generar documento PDF desde una plantilla con variables reales"
)
async def generar_pdf_desde_plantilla(
    data: DocumentoExportRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generar documento PDF desde una plantilla

    - **plantilla_id**: ID de la plantilla
    - **cuenta_id**: ID de la cuenta asociada (opcional)
    - **variables_reales**: Diccionario con valores reales de las variables
    - **formato**: Formato de exportación (por ahora solo 'pdf')

    Ejemplo:
    ```json
    {
        "plantilla_id": 1,
        "cuenta_id": 123,
        "variables_reales": {
            "NOMBRE_CONTRIBUYENTE": "Juan Pérez García",
            "FOLIO": "2024-001234",
            "MONTO_ADEUDO": "$15,000.00"
        },
        "formato": "pdf"
    }
    ```

    Retorna la URL del PDF generado
    """
    # Verificar si PDF está disponible
    if not PDF_AVAILABLE:
        return error_response(
            message="Generación de PDF no disponible. WeasyPrint no está instalado correctamente.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            errors={
                "error": "WeasyPrint no está disponible",
                "instrucciones": "Instalar WeasyPrint y sus dependencias del sistema",
                "documentacion": "https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation"
            }
        )

    try:
        # Obtener plantilla con sus relaciones
        plantilla = await PlantillaController.obtener_plantilla(
            db, data.plantilla_id, incluir_relaciones=True
        )

        # Reemplazar variables en el HTML
        html_renderizado = PlantillaController.reemplazar_variables(
            plantilla.contenido_html,
            data.variables_reales
        )

        # Procesar encabezado y pie de página
        html_completo = ""

        if plantilla.encabezado_html:
            encabezado_renderizado = PlantillaController.reemplazar_variables(
                plantilla.encabezado_html,
                data.variables_reales
            )
            html_completo += f'<div class="encabezado">{encabezado_renderizado}</div>'

        html_completo += f'<div class="contenido">{html_renderizado}</div>'

        if plantilla.pie_pagina_html:
            pie_pagina_renderizado = PlantillaController.reemplazar_variables(
                plantilla.pie_pagina_html,
                data.variables_reales
            )
            html_completo += f'<div class="pie-pagina">{pie_pagina_renderizado}</div>'

        # Obtener tamaño de página
        if plantilla.tamano_pagina:
            tamano_pagina = (
                float(plantilla.tamano_pagina.ancho_mm),
                float(plantilla.tamano_pagina.alto_mm)
            )
        else:
            tamano_pagina = obtener_tamano_pagina("carta")

        # Generar nombre de archivo
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        folio = data.variables_reales.get("FOLIO", data.cuenta_id or timestamp)
        nombre_archivo = f"{plantilla.codigo}_{folio}_{timestamp}.pdf"

        # Generar PDF
        generador = PDFGenerator()
        ruta_pdf = generador.generar_pdf(
            contenido_html=html_completo,
            nombre_archivo=nombre_archivo,
            css_personalizado=plantilla.estilos_css,
            tamano_pagina=tamano_pagina
        )

        # Generar URL relativa para acceder al PDF
        pdf_url = f"/uploads/documentos/{nombre_archivo}"

        return success_response(
            data={
                "pdf_url": pdf_url,
                "nombre_archivo": nombre_archivo,
                "plantilla_codigo": plantilla.codigo,
                "plantilla_nombre": plantilla.nombre,
                "tamano_pagina": {
                    "nombre": plantilla.tamano_pagina.nombre if plantilla.tamano_pagina else "Carta",
                    "ancho_mm": tamano_pagina[0],
                    "alto_mm": tamano_pagina[1]
                }
            },
            message="PDF generado exitosamente"
        )

    except Exception as e:
        return error_response(str(e))


@router.post(
    "/reemplazar-variables",
    response_model=dict,
    summary="Reemplazar variables en HTML",
    description="Utilidad para reemplazar variables #VARIABLE# en HTML"
)
async def reemplazar_variables_en_html(
    contenido_html: str = Body(..., description="HTML con variables #VARIABLE#"),
    variables_reales: Dict[str, Any] = Body(..., description="Diccionario con valores reales")
):
    """
    Utilidad para reemplazar variables en HTML sin necesidad de una plantilla

    Útil para pruebas y desarrollo del frontend

    Ejemplo:
    ```json
    {
        "contenido_html": "<p>Estimado #NOMBRE#, su folio es #FOLIO#</p>",
        "variables_reales": {
            "NOMBRE": "Juan Pérez",
            "FOLIO": "2024-001"
        }
    }
    ```
    """
    try:
        html_renderizado = PlantillaController.reemplazar_variables(
            contenido_html,
            variables_reales
        )

        return success_response(
            data={
                "html_original": contenido_html,
                "html_renderizado": html_renderizado,
                "variables_reemplazadas": list(variables_reales.keys())
            },
            message="Variables reemplazadas exitosamente"
        )

    except Exception as e:
        return error_response(str(e))


@router.get(
    "/descargar/{nombre_archivo}",
    summary="Descargar documento PDF",
    description="Descargar un documento PDF generado"
)
async def descargar_documento(nombre_archivo: str):
    """
    Descargar un documento PDF generado

    - **nombre_archivo**: Nombre del archivo PDF a descargar
    """
    try:
        import os
        ruta_completa = os.path.join("uploads", "documentos", nombre_archivo)

        if not os.path.exists(ruta_completa):
            return error_response(
                "Archivo no encontrado",
                status.HTTP_404_NOT_FOUND
            )

        return FileResponse(
            path=ruta_completa,
            filename=nombre_archivo,
            media_type="application/pdf"
        )

    except Exception as e:
        return error_response(str(e))


@router.post(
    "/generar-automatico",
    response_model=dict,
    summary="Generar documento con variables calculadas automáticamente",
    description="Genera un documento calculando automáticamente variables desde la base de datos"
)
async def generar_documento_automatico(
    data: DocumentoAutoRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generar documento con variables calculadas automáticamente

    Este endpoint:
    1. Consulta los datos de cuenta, proyecto y agente desde la BD
    2. Calcula automáticamente variables compuestas (ej: NOMBRE_CONTRIBUYENTE = nombre + apellido)
    3. Formatea montos y fechas
    4. Genera el documento (preview o PDF)

    Ejemplo de variables calculadas automáticamente:
    - NOMBRE_CONTRIBUYENTE: Combina nombre + apellido_paterno + apellido_materno
    - DIRECCION_CONTRIBUYENTE: Combina calle + numero + colonia + cp + ciudad
    - MONTO_PENDIENTE: Formatea el monto como $15,000.50
    - FECHA_VENCIMIENTO: Formatea la fecha como "15 de enero de 2025"

    **Request Body:**
    ```json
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
    - Si generar_pdf=false: Retorna HTML renderizado para preview
    - Si generar_pdf=true: Retorna URL del PDF generado
    """
    try:
        # ==== 1. OBTENER PLANTILLA ====
        plantilla = await PlantillaController.obtener_plantilla(
            db, data.plantilla_id, incluir_relaciones=True
        )

        # ==== 2. CONSULTAR DATOS DE LA BASE DE DATOS ====
        cuenta_data = None
        proyecto_data = None
        agente_data = None

        # Consultar cuenta si se proporciona ID
        if data.cuenta_id:
            result = await db.execute(
                select(Cuenta).where(Cuenta.id == data.cuenta_id)
            )
            cuenta = result.scalar_one_or_none()
            if cuenta:
                # Convertir modelo a dict
                cuenta_data = {
                    'contribuyente_nombre': cuenta.contribuyente_nombre,
                    'contribuyente_apellido_paterno': cuenta.contribuyente_apellido_paterno,
                    'contribuyente_apellido_materno': cuenta.contribuyente_apellido_materno,
                    'contribuyente_rfc': cuenta.contribuyente_rfc,
                    'folio': cuenta.folio,
                    'monto_original': float(cuenta.monto_original) if cuenta.monto_original else 0,
                    'monto_actualizado': float(cuenta.monto_actualizado) if cuenta.monto_actualizado else 0,
                    'monto_pendiente': float(cuenta.monto_pendiente) if cuenta.monto_pendiente else 0,
                    'fecha_vencimiento': cuenta.fecha_vencimiento,
                    'tipo_adeudo': cuenta.tipo_adeudo,
                    'direccion_calle': getattr(cuenta, 'direccion_calle', ''),
                    'direccion_numero': getattr(cuenta, 'direccion_numero', ''),
                    'direccion_colonia': getattr(cuenta, 'direccion_colonia', ''),
                    'direccion_cp': getattr(cuenta, 'direccion_cp', ''),
                    'direccion_ciudad': getattr(cuenta, 'direccion_ciudad', ''),
                    'direccion_estado': getattr(cuenta, 'direccion_estado', ''),
                }

        # Consultar proyecto si se proporciona ID
        if data.proyecto_id:
            result = await db.execute(
                select(Proyecto).where(Proyecto.id == data.proyecto_id)
            )
            proyecto = result.scalar_one_or_none()
            if proyecto:
                proyecto_data = {
                    'nombre': proyecto.nombre,
                    'rfc': proyecto.rfc,
                    'razon_social': getattr(proyecto, 'razon_social', ''),
                    'director_responsable': getattr(proyecto, 'director_responsable', ''),
                    'municipio': getattr(proyecto, 'municipio', ''),
                    'estado': getattr(proyecto, 'estado', ''),
                }

        # Consultar agente si se proporciona ID
        if data.agente_id:
            result = await db.execute(
                select(Agente).where(Agente.id == data.agente_id)
            )
            agente = result.scalar_one_or_none()
            if agente:
                agente_data = {
                    'nombre': agente.nombre,
                    'apellidos': agente.apellidos,
                    'credencial': getattr(agente, 'credencial', ''),
                    'oficio': getattr(agente, 'oficio', ''),
                }

        # ==== 3. CALCULAR VARIABLES AUTOMÁTICAMENTE ====
        variables_calculadas = VariablesCalculadas.combinar_todas(
            cuenta_data=cuenta_data,
            proyecto_data=proyecto_data,
            agente_data=agente_data,
            variables_extra=data.variables_extra
        )

        # ==== 4. REEMPLAZAR VARIABLES EN HTML ====
        html_renderizado = PlantillaController.reemplazar_variables(
            plantilla.contenido_html,
            variables_calculadas
        )

        # Procesar encabezado y pie de página
        html_completo = ""

        if plantilla.encabezado_html:
            encabezado_renderizado = PlantillaController.reemplazar_variables(
                plantilla.encabezado_html,
                variables_calculadas
            )
            html_completo += f'<div class="encabezado">{encabezado_renderizado}</div>'

        html_completo += f'<div class="contenido">{html_renderizado}</div>'

        if plantilla.pie_pagina_html:
            pie_pagina_renderizado = PlantillaController.reemplazar_variables(
                plantilla.pie_pagina_html,
                variables_calculadas
            )
            html_completo += f'<div class="pie-pagina">{pie_pagina_renderizado}</div>'

        # ==== 5. GENERAR PDF O RETORNAR PREVIEW ====
        if data.generar_pdf and PDF_AVAILABLE:
            # Obtener tamaño de página
            if plantilla.tamano_pagina:
                tamano_pagina = (
                    float(plantilla.tamano_pagina.ancho_mm),
                    float(plantilla.tamano_pagina.alto_mm)
                )
            else:
                tamano_pagina = obtener_tamano_pagina("carta")

            # Generar nombre de archivo
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            folio = variables_calculadas.get("FOLIO", str(data.cuenta_id or timestamp))
            nombre_archivo = f"{plantilla.codigo}_{folio}_{timestamp}.pdf"

            # Generar PDF
            generador = PDFGenerator()
            ruta_pdf = generador.generar_pdf(
                contenido_html=html_completo,
                nombre_archivo=nombre_archivo,
                css_personalizado=plantilla.estilos_css,
                tamano_pagina=tamano_pagina
            )

            # Generar URL relativa
            pdf_url = f"/uploads/documentos/{nombre_archivo}"

            return success_response(
                data={
                    "pdf_url": pdf_url,
                    "nombre_archivo": nombre_archivo,
                    "plantilla_codigo": plantilla.codigo,
                    "plantilla_nombre": plantilla.nombre,
                    "variables_calculadas": variables_calculadas,
                    "fuentes_datos": {
                        "cuenta": cuenta_data is not None,
                        "proyecto": proyecto_data is not None,
                        "agente": agente_data is not None
                    }
                },
                message="PDF generado exitosamente con variables calculadas"
            )
        else:
            # Retornar preview HTML
            return success_response(
                data={
                    "html_renderizado": html_completo,
                    "plantilla_nombre": plantilla.nombre,
                    "plantilla_codigo": plantilla.codigo,
                    "variables_calculadas": variables_calculadas,
                    "fuentes_datos": {
                        "cuenta": cuenta_data is not None,
                        "proyecto": proyecto_data is not None,
                        "agente": agente_data is not None
                    }
                },
                message="Vista preliminar generada con variables calculadas automáticamente"
            )

    except Exception as e:
        import traceback
        return error_response(
            message=f"Error al generar documento: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            errors={"traceback": traceback.format_exc()}
        )
