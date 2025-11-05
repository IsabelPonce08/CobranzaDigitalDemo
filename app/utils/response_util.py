"""
Utilidad para estandarizar las respuestas de la API
Proporciona funciones para respuestas exitosas y de error consistentes
"""

from datetime import datetime
from typing import Any, Optional, List, Dict
from fastapi import status
from fastapi.responses import JSONResponse


def send_success(
    data: Any = None,
    message: str = "Operación exitosa",
    status_code: int = status.HTTP_200_OK,
) -> JSONResponse:
    """
    Enviar respuesta exitosa

    Args:
        data: Datos a enviar en la respuesta
        message: Mensaje descriptivo
        status_code: Código de estado HTTP (default: 200)

    Returns:
        JSONResponse con formato estandarizado
    """
    response = {
        "success": True,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }

    # Solo agregar data si existe
    if data is not None:
        response["data"] = data

    return JSONResponse(content=response, status_code=status_code)


def send_error(
    message: str = "Error en la operación",
    status_code: int = status.HTTP_400_BAD_REQUEST,
    errors: Optional[Any] = None,
) -> JSONResponse:
    """
    Enviar respuesta de error

    Args:
        message: Mensaje de error
        status_code: Código de estado HTTP (default: 400)
        errors: Detalles adicionales del error

    Returns:
        JSONResponse con formato estandarizado
    """
    response = {
        "success": False,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }

    # Agregar detalles del error si existen
    if errors:
        response["errors"] = errors

    return JSONResponse(content=response, status_code=status_code)


def send_paginated(
    data: List[Any],
    total: int,
    page: int,
    limit: int,
    message: str = "Datos recuperados exitosamente",
) -> JSONResponse:
    """
    Enviar respuesta con paginación

    Args:
        data: Array de datos paginados
        total: Total de registros
        page: Página actual
        limit: Límite por página
        message: Mensaje descriptivo

    Returns:
        JSONResponse con formato estandarizado y paginación
    """
    total_pages = (total + limit - 1) // limit  # Redondeo hacia arriba
    has_next_page = page < total_pages
    has_prev_page = page > 1

    response = {
        "success": True,
        "message": message,
        "data": data,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "totalPages": total_pages,
            "hasNextPage": has_next_page,
            "hasPrevPage": has_prev_page,
            "nextPage": page + 1 if has_next_page else None,
            "prevPage": page - 1 if has_prev_page else None,
        },
        "timestamp": datetime.utcnow().isoformat(),
    }

    return JSONResponse(content=response, status_code=status.HTTP_200_OK)


def send_created(
    data: Any, message: str = "Recurso creado exitosamente"
) -> JSONResponse:
    """
    Enviar respuesta de recurso creado

    Args:
        data: Datos del recurso creado
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 201
    """
    return send_success(data, message, status.HTTP_201_CREATED)


def send_no_content(message: str = "Operación exitosa") -> JSONResponse:
    """
    Enviar respuesta sin contenido

    Args:
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 204
    """
    return JSONResponse(content=None, status_code=status.HTTP_204_NO_CONTENT)


def send_not_found(message: str = "Recurso no encontrado") -> JSONResponse:
    """
    Enviar respuesta de no encontrado

    Args:
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 404
    """
    return send_error(message, status.HTTP_404_NOT_FOUND)


def send_unauthorized(message: str = "No autorizado") -> JSONResponse:
    """
    Enviar respuesta de no autorizado

    Args:
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 401
    """
    return send_error(message, status.HTTP_401_UNAUTHORIZED)


def send_forbidden(message: str = "Acceso prohibido") -> JSONResponse:
    """
    Enviar respuesta de prohibido

    Args:
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 403
    """
    return send_error(message, status.HTTP_403_FORBIDDEN)


def send_server_error(
    message: str = "Error interno del servidor",
    error: Optional[Exception] = None,
    include_trace: bool = False,
) -> JSONResponse:
    """
    Enviar respuesta de error del servidor

    Args:
        message: Mensaje descriptivo
        error: Objeto de error (opcional)
        include_trace: Incluir stack trace (solo en desarrollo)

    Returns:
        JSONResponse con código 500
    """
    response = {
        "success": False,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }

    # En desarrollo, incluir el stack trace
    if include_trace and error:
        response["error"] = {
            "message": str(error),
            "type": type(error).__name__,
        }

    return JSONResponse(content=response, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


def send_validation_error(errors: List[Dict[str, Any]]) -> JSONResponse:
    """
    Enviar respuesta de validación fallida

    Args:
        errors: Array de errores de validación

    Returns:
        JSONResponse con código 422
    """
    return send_error(
        "Errores de validación", status.HTTP_422_UNPROCESSABLE_ENTITY, errors
    )


def send_conflict(message: str = "Conflicto con el estado actual del recurso") -> JSONResponse:
    """
    Enviar respuesta de conflicto

    Args:
        message: Mensaje descriptivo

    Returns:
        JSONResponse con código 409
    """
    return send_error(message, status.HTTP_409_CONFLICT)


# ============================================
# ALIASES PARA COMPATIBILIDAD
# ============================================

def success_response(
    data: Any = None,
    message: str = "Operación exitosa",
    status_code: int = status.HTTP_200_OK,
) -> dict:
    """
    Alias de send_success que retorna dict en lugar de JSONResponse
    Para usar con response_model=dict en FastAPI

    Args:
        data: Datos a enviar en la respuesta
        message: Mensaje descriptivo
        status_code: Código de estado HTTP (default: 200)

    Returns:
        dict con formato estandarizado
    """
    response = {
        "success": True,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }

    if data is not None:
        response["data"] = data

    return response


def error_response(
    message: str = "Error en la operación",
    status_code: int = status.HTTP_400_BAD_REQUEST,
    errors: Optional[Any] = None,
) -> dict:
    """
    Alias de send_error que retorna dict en lugar de JSONResponse
    Para usar con response_model=dict en FastAPI

    Args:
        message: Mensaje de error
        status_code: Código de estado HTTP (default: 400)
        errors: Detalles adicionales del error

    Returns:
        dict con formato estandarizado
    """
    response = {
        "success": False,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }

    if errors:
        response["errors"] = errors

    return response
