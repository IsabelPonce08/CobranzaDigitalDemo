"""
Controlador de Agentes/Notificadores
Sistema Integral de Cobranza Digital
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from fastapi import HTTPException, status

from app.models.models import Agente
from app.schemas.agente_schema import AgenteCreate, AgenteUpdate, AgenteResponse, AgenteListResponse


class AgenteController:
    """Controlador para operaciones de agentes"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, agente_data: AgenteCreate) -> Agente:
        """Crear un nuevo agente"""
        # Verificar si ya existe un agente con la misma credencial
        if agente_data.credencial:
            existing = await self.db.execute(
                select(Agente).where(Agente.credencial == agente_data.credencial)
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un agente con esa credencial"
                )

        agente = Agente(**agente_data.model_dump())
        self.db.add(agente)
        await self.db.commit()
        await self.db.refresh(agente)
        return agente

    async def get_by_id(self, id: int) -> Agente:
        """Obtener agente por ID"""
        result = await self.db.execute(
            select(Agente).where(Agente.id == id)
        )
        agente = result.scalar_one_or_none()

        if not agente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agente no encontrado"
            )

        return agente

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        estatus: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[Agente], int]:
        """Obtener lista de agentes con filtros"""
        query = select(Agente)

        # Aplicar filtros
        if estatus:
            query = query.where(Agente.estatus == estatus.lower())

        if search:
            query = query.where(
                (Agente.nombre.ilike(f"%{search}%")) |
                (Agente.apellidos.ilike(f"%{search}%")) |
                (Agente.credencial.ilike(f"%{search}%"))
            )

        # Contar total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()

        # Obtener datos paginados
        query = query.offset(skip).limit(limit).order_by(Agente.fecha_registro.desc())
        result = await self.db.execute(query)
        agentes = result.scalars().all()

        return list(agentes), total

    async def update(self, id: int, agente_data: AgenteUpdate) -> Agente:
        """Actualizar un agente"""
        agente = await self.get_by_id(id)

        # Validar credencial única si se está cambiando
        if agente_data.credencial and agente_data.credencial != agente.credencial:
            existing = await self.db.execute(
                select(Agente).where(Agente.credencial == agente_data.credencial)
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un agente con esa credencial"
                )

        # Actualizar solo los campos proporcionados
        update_data = agente_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(agente, field, value)

        await self.db.commit()
        await self.db.refresh(agente)

        return agente

    async def delete(self, id: int) -> bool:
        """Soft delete: marcar agente como inactivo"""
        agente = await self.get_by_id(id)
        agente.estatus = "inactivo"
        await self.db.commit()
        return True

    async def reactivar(self, id: int) -> bool:
        """Reactivar/desbloquear agente: cambiar estatus a activo"""
        agente = await self.get_by_id(id)
        agente.estatus = "activo"
        await self.db.commit()
        return True

    async def hard_delete(self, id: int) -> bool:
        """Eliminar permanentemente un agente"""
        await self.db.execute(delete(Agente).where(Agente.id == id))
        await self.db.commit()
        return True

    async def get_stats(self) -> dict:
        """Obtener estadísticas de agentes"""
        # Total de agentes
        total_result = await self.db.execute(select(func.count(Agente.id)))
        total = total_result.scalar()

        # Agentes activos
        activos_result = await self.db.execute(
            select(func.count(Agente.id)).where(Agente.estatus == "activo")
        )
        activos = activos_result.scalar()

        # Agentes inactivos
        inactivos = total - activos

        # Agentes por estatus
        por_estatus_result = await self.db.execute(
            select(Agente.estatus, func.count(Agente.id).label("cantidad"))
            .group_by(Agente.estatus)
            .order_by(func.count(Agente.id).desc())
        )
        por_estatus = [
            {"estatus": row[0] or "Sin especificar", "cantidad": row[1]}
            for row in por_estatus_result.all()
        ]

        return {
            "total": total,
            "activos": activos,
            "inactivos": inactivos,
            "por_estatus": por_estatus
        }
