"""
Rutas de Agentes/Notificadores - Simplificadas
Sistema Integral de Cobranza Digital
"""

from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import os
from pathlib import Path
import uuid

from app.config.database import get_db
from app.controllers.agente_controller import AgenteController
from app.schemas.agente_schema import (
    AgenteCreate,
    AgenteUpdate,
    AgenteResponse,
    AgenteListResponse
)

router = APIRouter(prefix="/api/agentes", tags=["Agentes 👥"])


@router.post("/", response_model=AgenteResponse, status_code=201, summary="Crear nuevo agente")
async def create_agente(
    agente: AgenteCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crear un nuevo agente/notificador con los campos:

    - **nombre**: Nombre del agente (requerido)
    - **apellidos**: Apellidos del agente (requerido)
    - **credencial**: Número de credencial único (opcional)
    - **oficio**: Número de oficio (opcional)
    - **vigencia_inicial**: Fecha inicial de vigencia del oficio (opcional)
    - **vigencia_final**: Fecha final de vigencia del oficio (opcional)
    - **foto_url**: URL de la foto para gafete (opcional)
    - **telefono**: Teléfono de contacto de 10 dígitos (opcional)
    - **email**: Correo electrónico (opcional)
    - **estatus**: Estado del agente: activo, inactivo, suspendido (default: activo)
    """
    controller = AgenteController(db)
    new_agente = await controller.create(agente)
    return new_agente


@router.get("/", response_model=List[AgenteListResponse], summary="Obtener todos los agentes")
async def get_agentes(
    db: AsyncSession = Depends(get_db)
):
    """Obtener lista de todos los agentes registrados"""
    controller = AgenteController(db)
    agentes, _ = await controller.get_all(skip=0, limit=100)
    return agentes


@router.get("/{id}", response_model=AgenteResponse, summary="Obtener agente por ID")
async def get_agente(
    id: int,
    db: AsyncSession = Depends(get_db)
):
    """Obtener detalles completos de un agente específico"""
    controller = AgenteController(db)
    agente = await controller.get_by_id(id)
    return agente


@router.put("/{id}", response_model=AgenteResponse, summary="Actualizar agente")
async def update_agente(
    id: int,
    agente: AgenteUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Actualizar información de un agente existente"""
    controller = AgenteController(db)
    updated_agente = await controller.update(id, agente)
    return updated_agente


@router.patch("/{id}/bloquear", summary="Bloquear agente")
async def bloquear_agente(
    id: int,
    db: AsyncSession = Depends(get_db)
):
    """Bloquear un agente - cambia su estatus a 'inactivo'"""
    controller = AgenteController(db)
    await controller.delete(id)  # Internamente marca como inactivo
    return {"success": True, "message": "Agente bloqueado exitosamente", "id": id}


@router.patch("/{id}/desbloquear", summary="Desbloquear agente")
async def desbloquear_agente(
    id: int,
    db: AsyncSession = Depends(get_db)
):
    """Desbloquear/reactivar un agente - cambia su estatus a 'activo'"""
    controller = AgenteController(db)
    await controller.reactivar(id)
    return {"success": True, "message": "Agente desbloqueado exitosamente", "id": id}


@router.post("/{id}/foto", summary="Subir foto de agente")
async def upload_foto_agente(
    id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Subir foto para el gafete del agente.

    - **id**: ID del agente
    - **file**: Archivo de imagen (JPG, JPEG, PNG)

    El archivo se guardará en /uploads/agentes/ y se actualizará el campo foto_url
    """
    # Validar que el agente exista
    controller = AgenteController(db)
    agente = await controller.get_by_id(id)

    # Validar tipo de archivo
    allowed_extensions = [".jpg", ".jpeg", ".png", ".webp"]
    file_ext = os.path.splitext(file.filename)[1].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no permitido. Use: {', '.join(allowed_extensions)}"
        )

    # Crear directorio si no existe
    upload_dir = Path("uploads/agentes")
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generar nombre único para el archivo
    unique_filename = f"{uuid.uuid4().hex}{file_ext}"
    file_path = upload_dir / unique_filename

    # Guardar archivo
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al guardar el archivo: {str(e)}"
        )

    # Actualizar foto_url en la base de datos
    foto_url = f"/uploads/agentes/{unique_filename}"
    from app.schemas.agente_schema import AgenteUpdate
    update_data = AgenteUpdate(foto_url=foto_url)
    updated_agente = await controller.update(id, update_data)

    return {
        "success": True,
        "message": "Foto subida exitosamente",
        "foto_url": foto_url,
        "agente": {
            "id": updated_agente.id,
            "nombre": updated_agente.nombre,
            "apellidos": updated_agente.apellidos,
            "foto_url": updated_agente.foto_url
        }
    }
