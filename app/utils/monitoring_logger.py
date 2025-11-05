"""
Sistema de Logging para Monitoreo e Historial
Sistema Integral de Cobranza Digital
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from typing import Dict, Any, Optional


class MonitoringLogger:
    """Logger especializado para monitoreo del sistema"""

    def __init__(self, log_dir: str = "logs"):
        """
        Inicializar el logger de monitoreo

        Args:
            log_dir: Directorio donde se guardarán los logs
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Crear diferentes loggers para diferentes propósitos
        self.system_logger = self._setup_system_logger()
        self.api_logger = self._setup_api_logger()
        self.error_logger = self._setup_error_logger()
        self.audit_logger = self._setup_audit_logger()

    def _setup_system_logger(self) -> logging.Logger:
        """Configurar logger para eventos del sistema"""
        logger = logging.getLogger("system_monitor")
        logger.setLevel(logging.INFO)

        # Handler con rotación diaria
        handler = TimedRotatingFileHandler(
            filename=self.log_dir / "system_monitor.log",
            when="midnight",
            interval=1,
            backupCount=30,  # Mantener 30 días de logs
            encoding="utf-8",
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def _setup_api_logger(self) -> logging.Logger:
        """Configurar logger para requests de API"""
        logger = logging.getLogger("api_requests")
        logger.setLevel(logging.INFO)

        # Handler con rotación por tamaño (10MB)
        handler = RotatingFileHandler(
            filename=self.log_dir / "api_requests.log",
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=10,
            encoding="utf-8",
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def _setup_error_logger(self) -> logging.Logger:
        """Configurar logger para errores"""
        logger = logging.getLogger("errors")
        logger.setLevel(logging.ERROR)

        # Handler con rotación diaria
        handler = TimedRotatingFileHandler(
            filename=self.log_dir / "errors.log",
            when="midnight",
            interval=1,
            backupCount=60,  # Mantener 60 días de logs de errores
            encoding="utf-8",
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def _setup_audit_logger(self) -> logging.Logger:
        """Configurar logger para auditoría (acciones importantes)"""
        logger = logging.getLogger("audit")
        logger.setLevel(logging.INFO)

        # Handler con rotación mensual
        handler = TimedRotatingFileHandler(
            filename=self.log_dir / "audit.log",
            when="midnight",
            interval=1,
            backupCount=365,  # Mantener 1 año de auditoría
            encoding="utf-8",
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def log_system_event(self, event_type: str, message: str, data: Optional[Dict[str, Any]] = None):
        """
        Registrar evento del sistema

        Args:
            event_type: Tipo de evento (STARTUP, SHUTDOWN, DATABASE, etc.)
            message: Mensaje descriptivo
            data: Datos adicionales opcionales
        """
        log_entry = {
            "event_type": event_type,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        }

        if data:
            log_entry["data"] = data

        self.system_logger.info(json.dumps(log_entry, ensure_ascii=False))

    def log_api_request(
        self,
        method: str,
        path: str,
        status_code: int,
        response_time_ms: float,
        ip: Optional[str] = None,
        user_agent: Optional[str] = None,
    ):
        """
        Registrar request de API

        Args:
            method: Método HTTP (GET, POST, etc.)
            path: Ruta del endpoint
            status_code: Código de respuesta HTTP
            response_time_ms: Tiempo de respuesta en milisegundos
            ip: IP del cliente
            user_agent: User agent del cliente
        """
        log_entry = {
            "method": method,
            "path": path,
            "status_code": status_code,
            "response_time_ms": round(response_time_ms, 2),
            "timestamp": datetime.utcnow().isoformat(),
        }

        if ip:
            log_entry["ip"] = ip
        if user_agent:
            log_entry["user_agent"] = user_agent

        self.api_logger.info(json.dumps(log_entry, ensure_ascii=False))

    def log_error(
        self,
        error_type: str,
        message: str,
        traceback: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ):
        """
        Registrar error

        Args:
            error_type: Tipo de error
            message: Mensaje de error
            traceback: Traceback del error
            context: Contexto adicional
        """
        log_entry = {
            "error_type": error_type,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        }

        if traceback:
            log_entry["traceback"] = traceback
        if context:
            log_entry["context"] = context

        self.error_logger.error(json.dumps(log_entry, ensure_ascii=False))

    def log_audit(
        self,
        action: str,
        resource: str,
        resource_id: Optional[int] = None,
        user_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        """
        Registrar acción de auditoría

        Args:
            action: Acción realizada (CREATE, UPDATE, DELETE, etc.)
            resource: Recurso afectado (proyecto, documento, etc.)
            resource_id: ID del recurso
            user_id: ID del usuario que realizó la acción
            details: Detalles adicionales
        """
        log_entry = {
            "action": action,
            "resource": resource,
            "timestamp": datetime.utcnow().isoformat(),
        }

        if resource_id:
            log_entry["resource_id"] = resource_id
        if user_id:
            log_entry["user_id"] = user_id
        if details:
            log_entry["details"] = details

        self.audit_logger.info(json.dumps(log_entry, ensure_ascii=False))

    def log_database_event(self, event: str, details: Optional[Dict[str, Any]] = None):
        """
        Registrar evento de base de datos

        Args:
            event: Descripción del evento
            details: Detalles adicionales
        """
        self.log_system_event("DATABASE", event, details)

    def log_health_check(self, status: str, metrics: Optional[Dict[str, Any]] = None):
        """
        Registrar health check del sistema

        Args:
            status: Estado del sistema (OK, WARNING, ERROR)
            metrics: Métricas del sistema
        """
        self.log_system_event("HEALTH_CHECK", f"Status: {status}", metrics)


# Instancia global del logger de monitoreo
monitoring_logger = MonitoringLogger()
