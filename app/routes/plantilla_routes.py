"""
Rutas REST API para el módulo de Plantillas y Documentos
Sistema Integral de Cobranza Digital
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.controllers.plantilla_controller import (
    VariableDinamicaController,
    PlantillaController,
    ProcesoController
)
from app.schemas.plantilla_schema import (
    VariableDinamicaCreate, VariableDinamicaUpdate, VariableDinamicaResponse,
    PlantillaCreate, PlantillaUpdate, PlantillaResponse, PlantillaListResponse,
    ProcesoCreate, ProcesoUpdate, ProcesoResponse, ProcesoCreateWithPlantillas,
    ProcesoPlantillaCreate, ProcesoPlantillaResponse
)
from app.utils.response_util import success_response, error_response

# Crear router con prefijo (sin tag general para evitar duplicados)
router = APIRouter(prefix="/api/plantillas")


# ============================================
# RUTAS DE VARIABLES DINÁMICAS
# ============================================
# Nota: Los tamaños de página son predeterminados (Carta, Legal, Oficio, A4)
# y se crean automáticamente al iniciar la base de datos

@router.post(
    "/variables",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    tags=["Variables Dinámicas"],
    summary="Crear nueva variable dinámica"
)
async def crear_variable(
    data: VariableDinamicaCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crear una nueva variable dinámica para usar en plantillas

    - **nombre**: Nombre de la variable (se convierte a mayúsculas automáticamente)
    - **tipo_dato**: texto, numero, fecha, moneda, booleano
    - **categoria**: contribuyente, cuenta, proyecto, agente, fecha, sistema
    """
    try:
        variable = await VariableDinamicaController.crear_variable(db, data)
        return success_response(
            data=VariableDinamicaResponse.model_validate(variable),
            message="Variable dinámica creada exitosamente"
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_400_BAD_REQUEST)


@router.get(
    "/variables",
    response_model=dict,
    tags=["Variables Dinámicas"],
    summary="Listar variables dinámicas"
)
async def listar_variables(
    skip: int = Query(0, ge=0, description="Registros a omitir"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    categoria: Optional[str] = Query(None, description="Filtrar por categoría"),
    activa: Optional[bool] = Query(None, description="Filtrar por estado activo"),
    db: AsyncSession = Depends(get_db)
):
    """Listar todas las variables dinámicas disponibles"""
    try:
        variables = await VariableDinamicaController.listar_variables(
            db, skip, limit, categoria, activa
        )
        return success_response(
            data=[VariableDinamicaResponse.model_validate(v) for v in variables],
            message=f"Se encontraron {len(variables)} variable(s) dinámica(s)"
        )
    except Exception as e:
        return error_response(str(e))


@router.get(
    "/variables/{variable_id}",
    response_model=dict,
    tags=["Variables Dinámicas"],
    summary="Obtener variable dinámica por ID"
)
async def obtener_variable(
    variable_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Obtener detalles de una variable dinámica específica"""
    try:
        variable = await VariableDinamicaController.obtener_variable(db, variable_id)
        return success_response(
            data=VariableDinamicaResponse.model_validate(variable)
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_404_NOT_FOUND)


@router.put(
    "/variables/{variable_id}",
    response_model=dict,
    tags=["Variables Dinámicas"],
    summary="Actualizar variable dinámica"
)
async def actualizar_variable(
    variable_id: int,
    data: VariableDinamicaUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Actualizar una variable dinámica existente"""
    try:
        variable = await VariableDinamicaController.actualizar_variable(db, variable_id, data)
        return success_response(
            data=VariableDinamicaResponse.model_validate(variable),
            message="Variable dinámica actualizada exitosamente"
        )
    except Exception as e:
        return error_response(str(e))


@router.delete(
    "/variables/{variable_id}",
    response_model=dict,
    tags=["Variables Dinámicas"],
    summary="Eliminar variable dinámica"
)
async def eliminar_variable(
    variable_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Eliminar una variable dinámica"""
    try:
        await VariableDinamicaController.eliminar_variable(db, variable_id)
        return success_response(
            message="Variable dinámica eliminada exitosamente"
        )
    except Exception as e:
        return error_response(str(e))


# ============================================
# RUTAS DE PLANTILLAS
# ============================================

@router.post(
    "/plantillas",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    tags=["Plantillas"],
    summary="Crear nueva plantilla"
)
async def crear_plantilla(
    data: PlantillaCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crear una nueva plantilla de documento

    - **codigo**: Código único de la plantilla
    - **nombre**: Nombre descriptivo
    - **tipo**: oficio, notificacion, carta, citatorio, requerimiento, acta
    - **contenido_html**: HTML del Rich Text Editor con variables #VARIABLE#
    - **tamano_pagina_id**: ID del tamaño de página

    Las variables se extraen automáticamente del HTML usando el formato #NOMBRE_VARIABLE#
    """
    try:
        plantilla = await PlantillaController.crear_plantilla(db, data)
        return success_response(
            data=PlantillaResponse.model_validate(plantilla),
            message="Plantilla creada exitosamente"
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_400_BAD_REQUEST)


@router.get(
    "/plantillas",
    response_model=dict,
    tags=["Plantillas"],
    summary="Listar plantillas"
)
async def listar_plantillas(
    skip: int = Query(0, ge=0, description="Registros a omitir"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo"),
    categoria: Optional[str] = Query(None, description="Filtrar por categoría"),
    activa: Optional[bool] = Query(None, description="Filtrar por estado activo"),
    busqueda: Optional[str] = Query(None, description="Buscar en nombre, código o descripción"),
    db: AsyncSession = Depends(get_db)
):
    """Listar todas las plantillas con filtros opcionales"""
    try:
        plantillas = await PlantillaController.listar_plantillas(
            db, skip, limit, tipo, categoria, activa, busqueda
        )
        return success_response(
            data=[PlantillaListResponse.model_validate(p) for p in plantillas],
            message=f"Se encontraron {len(plantillas)} plantilla(s)"
        )
    except Exception as e:
        return error_response(str(e))


@router.get(
    "/plantillas/{plantilla_id}",
    response_model=dict,
    tags=["Plantillas"],
    summary="Obtener plantilla por ID"
)
async def obtener_plantilla(
    plantilla_id: int,
    incluir_relaciones: bool = Query(True, description="Incluir relaciones (tamaño de página)"),
    db: AsyncSession = Depends(get_db)
):
    """Obtener detalles completos de una plantilla específica"""
    try:
        plantilla = await PlantillaController.obtener_plantilla(
            db, plantilla_id, incluir_relaciones
        )
        return success_response(
            data=PlantillaResponse.model_validate(plantilla)
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_404_NOT_FOUND)


@router.put(
    "/plantillas/{plantilla_id}",
    response_model=dict,
    tags=["Plantillas"],
    summary="Actualizar plantilla"
)
async def actualizar_plantilla(
    plantilla_id: int,
    data: PlantillaUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Actualizar una plantilla existente

    Al actualizar el contenido HTML, las variables se extraen y validan automáticamente
    """
    try:
        plantilla = await PlantillaController.actualizar_plantilla(db, plantilla_id, data)
        return success_response(
            data=PlantillaResponse.model_validate(plantilla),
            message="Plantilla actualizada exitosamente"
        )
    except Exception as e:
        return error_response(str(e))


@router.delete(
    "/plantillas/{plantilla_id}",
    response_model=dict,
    tags=["Plantillas"],
    summary="Desactivar plantilla"
)
async def eliminar_plantilla(
    plantilla_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Desactivar una plantilla (soft delete)"""
    try:
        await PlantillaController.eliminar_plantilla(db, plantilla_id)
        return success_response(
            message="Plantilla desactivada exitosamente"
        )
    except Exception as e:
        return error_response(str(e))


# ============================================
# RUTAS DE PROCESOS
# ============================================

@router.post(
    "/procesos",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    tags=["Procesos"],
    summary="Crear nuevo proceso"
)
async def crear_proceso(
    data: ProcesoCreateWithPlantillas,
    db: AsyncSession = Depends(get_db)
):
    """
    Crear un nuevo proceso de impresión secuencial con sus plantillas

    - **nombre**: Nombre del proceso
    - **plantillas**: Lista de plantillas con su configuración de secuencia

    Ejemplo de flujo:
    1. Determinación (día 1)
    2. Citatorio (día 6 - 5 días después)
    3. Requerimiento (día 11 - 5 días después)
    """
    try:
        proceso = await ProcesoController.crear_proceso(db, data)
        return success_response(
            data=ProcesoResponse.model_validate(proceso),
            message="Proceso creado exitosamente"
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_400_BAD_REQUEST)


@router.get(
    "/procesos",
    response_model=dict,
    tags=["Procesos"],
    summary="Listar procesos"
)
async def listar_procesos(
    skip: int = Query(0, ge=0, description="Registros a omitir"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    activo: Optional[bool] = Query(None, description="Filtrar por estado activo"),
    db: AsyncSession = Depends(get_db)
):
    """Listar todos los procesos de impresión secuencial"""
    try:
        procesos = await ProcesoController.listar_procesos(db, skip, limit, activo)
        return success_response(
            data=[ProcesoResponse.model_validate(p) for p in procesos],
            message=f"Se encontraron {len(procesos)} proceso(s)"
        )
    except Exception as e:
        return error_response(str(e))


@router.get(
    "/procesos/{proceso_id}",
    response_model=dict,
    tags=["Procesos"],
    summary="Obtener proceso por ID"
)
async def obtener_proceso(
    proceso_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Obtener detalles completos de un proceso con sus plantillas"""
    try:
        proceso = await ProcesoController.obtener_proceso(db, proceso_id)
        return success_response(
            data=ProcesoResponse.model_validate(proceso)
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_404_NOT_FOUND)


@router.put(
    "/procesos/{proceso_id}",
    response_model=dict,
    tags=["Procesos"],
    summary="Actualizar proceso"
)
async def actualizar_proceso(
    proceso_id: int,
    data: ProcesoUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Actualizar un proceso existente"""
    try:
        proceso = await ProcesoController.actualizar_proceso(db, proceso_id, data)
        return success_response(
            data=ProcesoResponse.model_validate(proceso),
            message="Proceso actualizado exitosamente"
        )
    except Exception as e:
        return error_response(str(e))


@router.post(
    "/procesos/{proceso_id}/plantillas",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    tags=["Procesos"],
    summary="Agregar plantilla a proceso"
)
async def agregar_plantilla_a_proceso(
    proceso_id: int,
    data: ProcesoPlantillaCreate,
    db: AsyncSession = Depends(get_db)
):
    """Agregar una nueva plantilla a un proceso existente"""
    try:
        proceso_plantilla = await ProcesoController.agregar_plantilla_a_proceso(
            db, proceso_id, data
        )
        return success_response(
            data=ProcesoPlantillaResponse.model_validate(proceso_plantilla),
            message="Plantilla agregada al proceso exitosamente"
        )
    except Exception as e:
        return error_response(str(e), status.HTTP_400_BAD_REQUEST)


@router.delete(
    "/procesos/{proceso_id}",
    response_model=dict,
    tags=["Procesos"],
    summary="Desactivar proceso"
)
async def eliminar_proceso(
    proceso_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Desactivar un proceso (soft delete)"""
    try:
        await ProcesoController.eliminar_proceso(db, proceso_id)
        return success_response(
            message="Proceso desactivado exitosamente"
        )
    except Exception as e:
        return error_response(str(e))
