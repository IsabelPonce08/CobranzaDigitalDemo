"""
Punto de entrada principal de la API REST
Sistema Integral de Cobranza Digital
Versión Python con FastAPI + MySQL
"""

import logging
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from pathlib import Path

from app.config.config import settings
from app.config.database import init_db, close_db
from app.routes.proyecto_routes import router as proyecto_router
from app.routes.agente_routes import router as agente_router
from app.middlewares.logging_middleware import RequestLoggingMiddleware
from app.utils.monitoring_logger import monitoring_logger

# Configurar logging
logging.basicConfig(
    level=logging.INFO if settings.NODE_ENV == "development" else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    logger.info("Iniciando aplicación...")
    monitoring_logger.log_system_event("STARTUP", "Iniciando Sistema Integral de Cobranza Digital", {
        "version": settings.APP_VERSION,
        "environment": settings.NODE_ENV
    })

    try:
        await init_db()
        logger.info("✓ Base de datos MySQL inicializada")
        monitoring_logger.log_database_event("Conexión exitosa a MySQL", {
            "host": settings.DB_HOST,
            "database": settings.DB_NAME
        })
    except Exception as e:
        logger.error(f"❌ Error al conectar a MySQL: {e}")
        monitoring_logger.log_error("DatabaseConnectionError", f"Error al conectar a MySQL: {str(e)}")
        raise

    yield

    # Shutdown
    logger.info("Cerrando aplicación...")
    monitoring_logger.log_system_event("SHUTDOWN", "Cerrando Sistema Integral de Cobranza Digital")
    await close_db()
    logger.info("✓ Conexiones cerradas")


# Crear instancia de FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema Integral de Cobranza Digital - API REST con MySQL",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configurar middlewares
# Middleware de logging (debe ir primero para capturar todas las requests)
app.add_middleware(RequestLoggingMiddleware)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Servir archivos estáticos (imágenes subidas)
try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except Exception as e:
    logger.warning(f"No se pudo montar el directorio de uploads: {e}")


# Manejador de errores de validación
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Manejar errores de validación de Pydantic"""
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "field": ".".join(str(x) for x in error["loc"][1:]),
                "message": error["msg"],
                "type": error["type"],
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "Errores de validación",
            "errors": errors,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# Manejador de errores de SQLAlchemy
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """Manejar errores de SQLAlchemy/MySQL"""
    logger.error(f"Error de base de datos: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "Error de base de datos",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# Manejador global de errores
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Manejar errores generales no capturados"""
    logger.error(f"Error no manejado: {exc}", exc_info=True)

    response_content = {
        "success": False,
        "message": "Error interno del servidor",
        "timestamp": datetime.utcnow().isoformat(),
    }

    # En desarrollo, incluir detalles del error
    if settings.NODE_ENV == "development":
        response_content["error"] = {
            "type": type(exc).__name__,
            "message": str(exc),
        }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=response_content
    )


# Ruta principal - Interfaz HTML
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home():
    """Página principal con formulario de registro"""
    html_file = Path(__file__).parent / "app" / "templates" / "crear_proyecto.html"
    return HTMLResponse(content=html_file.read_text(encoding="utf-8"))


# Ruta de health check
@app.get("/health", include_in_schema=False)
async def health_check():
    """Health check endpoint"""
    # Registrar health check en logs
    monitoring_logger.log_health_check("OK", {
        "version": settings.APP_VERSION,
        "environment": settings.NODE_ENV,
        "database": "MySQL"
    })

    return {
        "success": True,
        "message": "Sistema Integral de Cobranza Digital funcionando correctamente",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.APP_VERSION,
        "environment": settings.NODE_ENV,
        "database": "MySQL",
    }


# Importar nuevas rutas
from app.routes.plantilla_routes import router as plantilla_router
from app.routes.documento_routes import router as documento_router

# Registrar rutas
app.include_router(proyecto_router)
app.include_router(agente_router)
app.include_router(plantilla_router)
app.include_router(documento_router)


# Ruta para manejar endpoints no encontrados
@app.api_route("/{path_name:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"], include_in_schema=False)
async def catch_all(request: Request, path_name: str):
    """Capturar todas las rutas no definidas"""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "success": False,
            "message": "Endpoint no encontrado",
            "path": str(request.url),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# Punto de entrada para ejecutar con uvicorn
if __name__ == "__main__":
    import uvicorn

    print("=" * 70)
    print("  Sistema Integral de Cobranza Digital - MySQL API")
    print("=" * 70)
    print(f"  Servidor: http://{settings.HOST}:{settings.PORT}")
    print(f"  Interfaz Web: http://localhost:{settings.PORT}/")
    print(f"  API Docs (Swagger): http://localhost:{settings.PORT}/docs")
    print(f"  Entorno: {settings.NODE_ENV}")
    print(f"  Base de datos: MySQL")
    print("=" * 70)

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.NODE_ENV == "development",
        log_level="info" if settings.NODE_ENV == "development" else "warning",
    )
