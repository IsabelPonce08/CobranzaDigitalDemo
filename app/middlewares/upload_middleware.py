"""
Middleware de subida de archivos
Configuración para manejar la subida de imágenes (logos)
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional
from fastapi import UploadFile, HTTPException, status
from PIL import Image
from app.config.config import settings


# Crear directorios si no existen
def ensure_directory_exists(directory: str) -> None:
    """Crear directorio si no existe"""
    Path(directory).mkdir(parents=True, exist_ok=True)


# Inicializar directorios de subida
ensure_directory_exists(settings.LOGO_DIR)
ensure_directory_exists(settings.FOOTER_LOGO_DIR)


def validate_image_file(file: UploadFile) -> None:
    """
    Validar que el archivo es una imagen válida

    Args:
        file: Archivo subido

    Raises:
        HTTPException: Si el archivo no es válido
    """
    # Validar tipo MIME
    if file.content_type not in settings.ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de archivo no válido. Solo se permiten: {', '.join(settings.ALLOWED_FILE_TYPES)}",
        )

    # Validar extensión
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Extensión de archivo no válida. Solo se permiten: {', '.join(settings.ALLOWED_EXTENSIONS)}",
        )


async def save_upload_file(
    upload_file: UploadFile, destination: str, max_size: Optional[int] = None
) -> str:
    """
    Guardar archivo subido en el destino especificado

    Args:
        upload_file: Archivo a guardar
        destination: Ruta de destino completa
        max_size: Tamaño máximo del archivo en bytes (opcional)

    Returns:
        Ruta relativa del archivo guardado

    Raises:
        HTTPException: Si hay error al guardar el archivo
    """
    try:
        # Verificar tamaño del archivo si se especifica
        if max_size:
            # Leer el contenido para verificar el tamaño
            contents = await upload_file.read()
            if len(contents) > max_size:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El archivo excede el tamaño máximo permitido ({max_size / (1024 * 1024):.1f}MB)",
                )
            # Reiniciar el puntero del archivo
            await upload_file.seek(0)

        # Guardar el archivo
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)

        return destination

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar el archivo: {str(e)}",
        )


async def process_logo_upload(
    file: UploadFile, project_id: str, logo_type: str = "logo"
) -> str:
    """
    Procesar y guardar logo subido

    Args:
        file: Archivo de logo subido
        project_id: ID del proyecto
        logo_type: Tipo de logo ('logo' o 'footer-logo')

    Returns:
        Ruta relativa del logo guardado

    Raises:
        HTTPException: Si hay error en el procesamiento
    """
    # Validar el archivo
    validate_image_file(file)

    # Determinar directorio según tipo de logo
    if logo_type == "footer-logo":
        upload_dir = settings.FOOTER_LOGO_DIR
        prefix = "footer"
    else:
        upload_dir = settings.LOGO_DIR
        prefix = ""

    # Generar nombre único para el archivo
    timestamp = int(datetime.now().timestamp() * 1000)
    file_ext = os.path.splitext(file.filename)[1].lower()

    if prefix:
        filename = f"project-{project_id}_{timestamp}_{prefix}{file_ext}"
    else:
        filename = f"project-{project_id}_{timestamp}{file_ext}"

    # Ruta completa del archivo
    file_path = os.path.join(upload_dir, filename)

    # Guardar el archivo
    await save_upload_file(file, file_path, settings.MAX_FILE_SIZE)

    # Validar que es una imagen válida usando PIL
    try:
        with Image.open(file_path) as img:
            img.verify()
    except Exception:
        # Si la verificación falla, eliminar el archivo
        delete_file(file_path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo no es una imagen válida",
        )

    # Retornar ruta relativa
    return file_path.replace("\\", "/")


def delete_file(file_path: str) -> bool:
    """
    Eliminar archivo del sistema

    Args:
        file_path: Ruta del archivo a eliminar

    Returns:
        True si se eliminó exitosamente, False en caso contrario
    """
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Error al eliminar archivo: {e}")
        return False


def delete_old_logo(old_logo_path: Optional[str]) -> None:
    """
    Eliminar logo anterior cuando se sube uno nuevo

    Args:
        old_logo_path: Ruta relativa del logo anterior
    """
    if not old_logo_path:
        return

    # La ruta ya viene como relativa desde la base de datos
    delete_file(old_logo_path)


def get_logo_url(logo_path: Optional[str]) -> Optional[str]:
    """
    Obtener URL completa del logo

    Args:
        logo_path: Ruta relativa del logo

    Returns:
        URL completa del logo o None
    """
    if not logo_path:
        return None

    # Normalizar separadores de ruta
    normalized_path = logo_path.replace("\\", "/")
    return f"{settings.BASE_URL}/{normalized_path}"
