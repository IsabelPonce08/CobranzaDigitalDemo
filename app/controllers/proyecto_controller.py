"""
Controlador de Proyectos
Sistema Integral de Cobranza Digital
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.models import Proyecto
from app.schemas.proyecto_schema import ProyectoCreate, ProyectoUpdate


class ProyectoController:
    """Controlador para operaciones de proyectos"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, proyecto_data: ProyectoCreate) -> Proyecto:
        """Crear un nuevo proyecto"""
        proyecto = Proyecto(**proyecto_data.model_dump())
        self.db.add(proyecto)
        await self.db.commit()
        await self.db.refresh(proyecto)
        return proyecto

    async def get_by_id(self, proyecto_id: int) -> Proyecto:
        """Obtener proyecto por ID"""
        result = await self.db.execute(
            select(Proyecto).where(Proyecto.id == proyecto_id)
        )
        proyecto = result.scalar_one_or_none()

        if not proyecto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Proyecto no encontrado"
            )

        return proyecto

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        activo: Optional[bool] = None,
        estado: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[Proyecto], int]:
        """Obtener lista de proyectos con filtros"""
        query = select(Proyecto)

        # Aplicar filtros
        if activo is not None:
            query = query.where(Proyecto.activo == activo)

        if estado:
            query = query.where(Proyecto.estado.ilike(f"%{estado}%"))

        if search:
            query = query.where(
                (Proyecto.nombre.ilike(f"%{search}%")) |
                (Proyecto.municipio.ilike(f"%{search}%"))
            )

        # Contar total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()

        # Obtener datos paginados
        query = query.offset(skip).limit(limit).order_by(Proyecto.fecha_creacion.desc())
        result = await self.db.execute(query)
        proyectos = result.scalars().all()

        return list(proyectos), total

    async def update(self, proyecto_id: int, proyecto_data: ProyectoUpdate) -> Proyecto:
        """Actualizar un proyecto"""
        proyecto = await self.get_by_id(proyecto_id)

        # Actualizar solo los campos proporcionados
        update_data = proyecto_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(proyecto, field, value)

        await self.db.commit()
        await self.db.refresh(proyecto)

        return proyecto

    async def delete(self, proyecto_id: int) -> bool:
        """Eliminar un proyecto (soft delete)"""
        proyecto = await self.get_by_id(proyecto_id)
        proyecto.activo = False
        await self.db.commit()
        return True

    async def hard_delete(self, proyecto_id: int) -> bool:
        """Eliminar permanentemente un proyecto"""
        await self.db.execute(
            delete(Proyecto).where(Proyecto.id == proyecto_id)
        )
        await self.db.commit()
        return True

    async def get_stats(self) -> dict:
        """Obtener estadísticas de proyectos"""
        # Total de proyectos
        total_query = select(func.count(Proyecto.id))
        total_result = await self.db.execute(total_query)
        total = total_result.scalar()

        # Proyectos activos
        activos_query = select(func.count(Proyecto.id)).where(Proyecto.activo == True)
        activos_result = await self.db.execute(activos_query)
        activos = activos_result.scalar()

        # Proyectos inactivos
        inactivos = total - activos

        # Proyectos por estado
        por_estado_query = (
            select(
                Proyecto.estado,
                func.count(Proyecto.id).label("cantidad")
            )
            .group_by(Proyecto.estado)
            .order_by(func.count(Proyecto.id).desc())
        )
        por_estado_result = await self.db.execute(por_estado_query)
        por_estado = [
            {"estado": row[0] or "Sin especificar", "cantidad": row[1]}
            for row in por_estado_result.all()
        ]

        return {
            "total": total,
            "activos": activos,
            "inactivos": inactivos,
            "por_estado": por_estado
        }
