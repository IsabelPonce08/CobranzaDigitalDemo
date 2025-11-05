"""
Rutas de Proyectos - Simplificadas
Sistema Integral de Cobranza Digital
"""

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.controllers.proyecto_controller import ProyectoController
from app.schemas.proyecto_schema import (
    ProyectoCreate,
    ProyectoUpdate,
    ProyectoResponse,
    ProyectoListResponse
)

router = APIRouter(prefix="/api/proyectos", tags=["Proyectos 📋"])


@router.post("/", response_model=ProyectoResponse, status_code=201, summary="Crear nuevo proyecto")
async def create_proyecto(
    proyecto: ProyectoCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crear un nuevo proyecto con los campos esenciales:

    - **nombre**: Nombre del proyecto (requerido)
    - **descripcion**: Descripción detallada
    - **rfc**: RFC del proyecto
    - **razon_social**: Razón social
    - **director_responsable**: Nombre del director
    - **municipio**: Municipio (opcional)
    - **estado**: Estado (opcional)
    - **codigo_inegi**: Código INEGI (opcional)
    """
    controller = ProyectoController(db)
    new_proyecto = await controller.create(proyecto)
    return new_proyecto


@router.get("/", response_model=List[ProyectoListResponse], summary="Obtener todos los proyectos")
async def get_proyectos(
    db: AsyncSession = Depends(get_db)
):
    """Obtener lista de todos los proyectos registrados"""
    controller = ProyectoController(db)
    proyectos, _ = await controller.get_all(skip=0, limit=100)
    return proyectos


@router.get("/{proyecto_id}", response_model=ProyectoResponse, summary="Obtener proyecto por ID")
async def get_proyecto(
    proyecto_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Obtener detalles completos de un proyecto específico"""
    controller = ProyectoController(db)
    proyecto = await controller.get_by_id(proyecto_id)
    return proyecto


@router.put("/{proyecto_id}", response_model=ProyectoResponse, summary="Actualizar proyecto")
async def update_proyecto(
    proyecto_id: int,
    proyecto: ProyectoUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Actualizar información de un proyecto existente"""
    controller = ProyectoController(db)
    updated_proyecto = await controller.update(proyecto_id, proyecto)
    return updated_proyecto


@router.delete("/{proyecto_id}", summary="Eliminar proyecto")
async def delete_proyecto(
    proyecto_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Eliminar un proyecto (soft delete - marca como inactivo)"""
    controller = ProyectoController(db)
    await controller.delete(proyecto_id)
    return {"success": True, "message": "Proyecto eliminado exitosamente", "id": proyecto_id}
