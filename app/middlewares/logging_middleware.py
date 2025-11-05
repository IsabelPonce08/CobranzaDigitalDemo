"""
Middleware para logging de requests
Sistema Integral de Cobranza Digital
"""

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from typing import Callable

from app.utils.monitoring_logger import monitoring_logger


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware para registrar todas las requests de la API"""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Procesar request y registrar en logs

        Args:
            request: Request de FastAPI
            call_next: Siguiente middleware/handler

        Returns:
            Response procesado
        """
        # Excluir rutas estáticas y de docs del logging detallado
        if request.url.path.startswith(("/uploads", "/docs", "/redoc", "/openapi.json")):
            return await call_next(request)

        # Capturar tiempo de inicio
        start_time = time.time()

        # Procesar request
        try:
            response = await call_next(request)

            # Calcular tiempo de respuesta
            process_time_ms = (time.time() - start_time) * 1000

            # Obtener información del cliente
            client_ip = request.client.host if request.client else None
            user_agent = request.headers.get("user-agent")

            # Registrar en logs
            monitoring_logger.log_api_request(
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                response_time_ms=process_time_ms,
                ip=client_ip,
                user_agent=user_agent,
            )

            # Agregar header con tiempo de procesamiento
            response.headers["X-Process-Time"] = f"{process_time_ms:.2f}ms"

            return response

        except Exception as e:
            # Registrar error
            process_time_ms = (time.time() - start_time) * 1000

            monitoring_logger.log_error(
                error_type=type(e).__name__,
                message=str(e),
                context={
                    "method": request.method,
                    "path": request.url.path,
                    "ip": request.client.host if request.client else None,
                },
            )

            # Re-lanzar la excepción para que sea manejada por los exception handlers
            raise
