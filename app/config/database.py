"""
Configuración de conexión a la base de datos MySQL
Sistema Integral de Cobranza Digital
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from typing import AsyncGenerator
import logging

from .config import settings

logger = logging.getLogger(__name__)

# Base declarativa para los modelos
Base = declarative_base()

# Motor asíncrono para operaciones async
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600,
    pool_pre_ping=True,
)

# Session maker asíncrona
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Motor síncrono para migraciones y scripts
sync_engine = create_engine(
    settings.DATABASE_URL_SYNC,
    echo=settings.DB_ECHO,
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600,
    pool_pre_ping=True,
)

# Session maker síncrona
SessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency para obtener una sesión de base de datos asíncrona

    Uso en rutas:
    ```python
    @router.get("/endpoint")
    async def endpoint(db: AsyncSession = Depends(get_db)):
        # usar db aquí
    ```
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_db_sync() -> Session:
    """
    Obtener sesión síncrona de base de datos
    Para uso en scripts y migraciones
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


async def init_db():
    """
    Inicializar base de datos (crear todas las tablas y datos predeterminados)
    """
    try:
        logger.info("Inicializando base de datos...")
        async with async_engine.begin() as conn:
            # Crear todas las tablas
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✓ Base de datos inicializada correctamente")

        # Insertar datos predeterminados
        await insertar_datos_predeterminados()

    except Exception as e:
        logger.error(f"Error al inicializar base de datos: {e}")
        raise


async def insertar_datos_predeterminados():
    """
    Insertar datos predeterminados (tamaños de página y variables comunes)
    Solo se ejecuta si no existen datos
    """
    try:
        from sqlalchemy import select
        from app.models.models import TamanoPagina, VariableDinamica

        async with AsyncSessionLocal() as session:
            # Verificar si ya existen tamaños de página
            result = await session.execute(select(TamanoPagina))
            if result.first():
                return  # Ya existen datos

            logger.info("Insertando datos predeterminados...")

            # Tamaños de página predeterminados
            tamanos = [
                TamanoPagina(nombre="Carta", descripcion="Tamaño carta estándar (8.5\" x 11\")",
                            ancho_mm=215.9, alto_mm=279.4, activo=True),
                TamanoPagina(nombre="Legal", descripcion="Tamaño legal (8.5\" x 14\")",
                            ancho_mm=215.9, alto_mm=355.6, activo=True),
                TamanoPagina(nombre="Oficio", descripcion="Tamaño oficio (8.5\" x 13\")",
                            ancho_mm=215.9, alto_mm=330.2, activo=True),
                TamanoPagina(nombre="A4", descripcion="Tamaño A4 estándar internacional",
                            ancho_mm=210.0, alto_mm=297.0, activo=True),
            ]

            for tamano in tamanos:
                session.add(tamano)

            # Variables dinámicas predeterminadas (las más comunes)
            variables = [
                # Contribuyente
                VariableDinamica(nombre="NOMBRE_CONTRIBUYENTE", descripcion="Nombre completo del contribuyente",
                                tipo_dato="texto", ejemplo="Juan Pérez García", categoria="contribuyente", activa=True),
                VariableDinamica(nombre="RFC_CONTRIBUYENTE", descripcion="RFC del contribuyente",
                                tipo_dato="texto", ejemplo="PEGJ850101ABC", categoria="contribuyente", activa=True),
                VariableDinamica(nombre="DIRECCION_CONTRIBUYENTE", descripcion="Dirección completa",
                                tipo_dato="texto", ejemplo="Calle Reforma #123, Col. Centro", categoria="contribuyente", activa=True),

                # Cuenta
                VariableDinamica(nombre="FOLIO", descripcion="Folio o número de cuenta",
                                tipo_dato="texto", ejemplo="2024-001234", categoria="cuenta", activa=True),
                VariableDinamica(nombre="TIPO_ADEUDO", descripcion="Tipo de adeudo",
                                tipo_dato="texto", ejemplo="Impuesto Predial", categoria="cuenta", activa=True),
                VariableDinamica(nombre="MONTO_ORIGINAL", descripcion="Monto original del adeudo",
                                tipo_dato="moneda", ejemplo="$10,000.00", categoria="cuenta", activa=True),
                VariableDinamica(nombre="MONTO_ACTUALIZADO", descripcion="Monto actualizado con recargos",
                                tipo_dato="moneda", ejemplo="$12,500.00", categoria="cuenta", activa=True),
                VariableDinamica(nombre="MONTO_PENDIENTE", descripcion="Monto pendiente por pagar",
                                tipo_dato="moneda", ejemplo="$12,500.00", categoria="cuenta", activa=True),

                # Proyecto
                VariableDinamica(nombre="NOMBRE_MUNICIPIO", descripcion="Nombre del municipio",
                                tipo_dato="texto", ejemplo="Municipio de Guadalajara", categoria="proyecto", activa=True),
                VariableDinamica(nombre="DIRECTOR_RESPONSABLE", descripcion="Nombre del director",
                                tipo_dato="texto", ejemplo="Lic. María González López", categoria="proyecto", activa=True),

                # Fechas
                VariableDinamica(nombre="FECHA_ACTUAL", descripcion="Fecha actual del sistema",
                                tipo_dato="fecha", ejemplo="15 de enero de 2025", categoria="fecha", activa=True),
                VariableDinamica(nombre="FECHA_LIMITE_PAGO", descripcion="Fecha límite para pago",
                                tipo_dato="fecha", ejemplo="15 de febrero de 2025", categoria="fecha", activa=True),

                # Sistema
                VariableDinamica(nombre="NUMERO_OFICIO", descripcion="Número de oficio",
                                tipo_dato="texto", ejemplo="OF-TES-2024-1234", categoria="sistema", activa=True),
                VariableDinamica(nombre="FOLIO_DOCUMENTO", descripcion="Folio del documento generado",
                                tipo_dato="texto", ejemplo="DOC-2025-00567", categoria="sistema", activa=True),
            ]

            for variable in variables:
                session.add(variable)

            await session.commit()
            logger.info(f"✓ Insertados {len(tamanos)} tamaños de página predeterminados")
            logger.info(f"✓ Insertadas {len(variables)} variables dinámicas predeterminadas")

    except Exception as e:
        logger.warning(f"No se pudieron insertar datos predeterminados: {e}")
        # No lanzar error, solo advertir


async def close_db():
    """
    Cerrar conexiones de base de datos
    """
    try:
        await async_engine.dispose()
        logger.info("✓ Conexiones de base de datos cerradas")
    except Exception as e:
        logger.error(f"Error al cerrar conexiones: {e}")


def init_db_sync():
    """
    Inicializar base de datos de forma síncrona
    Para uso en scripts
    """
    try:
        logger.info("Inicializando base de datos (sync)...")
        Base.metadata.create_all(bind=sync_engine)
        logger.info("✓ Base de datos inicializada correctamente")
    except Exception as e:
        logger.error(f"Error al inicializar base de datos: {e}")
        raise
