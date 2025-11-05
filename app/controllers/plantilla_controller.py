"""
Controlador para el módulo de Plantillas y Documentos
Sistema Integral de Cobranza Digital
"""

import json
import re
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.models import (
    TamanoPagina, VariableDinamica, Plantilla, Proceso, ProcesoPlantilla
)
from app.schemas.plantilla_schema import (
    TamanoPaginaCreate, TamanoPaginaUpdate,
    VariableDinamicaCreate, VariableDinamicaUpdate,
    PlantillaCreate, PlantillaUpdate,
    ProcesoCreate, ProcesoUpdate, ProcesoCreateWithPlantillas,
    ProcesoPlantillaCreate, ProcesoPlantillaUpdate
)


# ============================================
# CONTROLADOR DE TAMAÑOS DE PÁGINA
# ============================================

class TamanoPaginaController:
    """Controlador para gestionar tamaños de página"""

    @staticmethod
    async def crear_tamano(db: AsyncSession, data: TamanoPaginaCreate) -> TamanoPagina:
        """Crear nuevo tamaño de página"""
        # Verificar si ya existe un tamaño con el mismo nombre
        result = await db.execute(
            select(TamanoPagina).where(TamanoPagina.nombre == data.nombre)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un tamaño de página con el nombre '{data.nombre}'"
            )

        nuevo_tamano = TamanoPagina(**data.model_dump())
        db.add(nuevo_tamano)
        await db.flush()
        await db.refresh(nuevo_tamano)
        return nuevo_tamano

    @staticmethod
    async def obtener_tamano(db: AsyncSession, tamano_id: int) -> TamanoPagina:
        """Obtener tamaño de página por ID"""
        result = await db.execute(
            select(TamanoPagina).where(TamanoPagina.id == tamano_id)
        )
        tamano = result.scalar_one_or_none()
        if not tamano:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tamaño de página con ID {tamano_id} no encontrado"
            )
        return tamano

    @staticmethod
    async def listar_tamanos(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        activo: Optional[bool] = None
    ) -> List[TamanoPagina]:
        """Listar tamaños de página"""
        query = select(TamanoPagina)

        if activo is not None:
            query = query.where(TamanoPagina.activo == activo)

        query = query.offset(skip).limit(limit).order_by(TamanoPagina.nombre)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def actualizar_tamano(
        db: AsyncSession,
        tamano_id: int,
        data: TamanoPaginaUpdate
    ) -> TamanoPagina:
        """Actualizar tamaño de página"""
        tamano = await TamanoPaginaController.obtener_tamano(db, tamano_id)

        # Verificar nombre duplicado si se está actualizando
        if data.nombre and data.nombre != tamano.nombre:
            result = await db.execute(
                select(TamanoPagina).where(TamanoPagina.nombre == data.nombre)
            )
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe un tamaño de página con el nombre '{data.nombre}'"
                )

        # Actualizar campos
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(tamano, key, value)

        await db.flush()
        await db.refresh(tamano)
        return tamano

    @staticmethod
    async def eliminar_tamano(db: AsyncSession, tamano_id: int) -> bool:
        """Eliminar tamaño de página (soft delete)"""
        tamano = await TamanoPaginaController.obtener_tamano(db, tamano_id)

        # Verificar si tiene plantillas asociadas
        result = await db.execute(
            select(func.count(Plantilla.id)).where(Plantilla.tamano_pagina_id == tamano_id)
        )
        count = result.scalar()

        if count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se puede eliminar. Hay {count} plantilla(s) usando este tamaño"
            )

        await db.delete(tamano)
        return True


# ============================================
# CONTROLADOR DE VARIABLES DINÁMICAS
# ============================================

class VariableDinamicaController:
    """Controlador para gestionar variables dinámicas"""

    @staticmethod
    async def crear_variable(db: AsyncSession, data: VariableDinamicaCreate) -> VariableDinamica:
        """Crear nueva variable dinámica"""
        # Verificar si ya existe una variable con el mismo nombre
        result = await db.execute(
            select(VariableDinamica).where(VariableDinamica.nombre == data.nombre)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe una variable con el nombre '{data.nombre}'"
            )

        nueva_variable = VariableDinamica(**data.model_dump())
        db.add(nueva_variable)
        await db.flush()
        await db.refresh(nueva_variable)
        return nueva_variable

    @staticmethod
    async def obtener_variable(db: AsyncSession, variable_id: int) -> VariableDinamica:
        """Obtener variable dinámica por ID"""
        result = await db.execute(
            select(VariableDinamica).where(VariableDinamica.id == variable_id)
        )
        variable = result.scalar_one_or_none()
        if not variable:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Variable dinámica con ID {variable_id} no encontrada"
            )
        return variable

    @staticmethod
    async def listar_variables(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        categoria: Optional[str] = None,
        activa: Optional[bool] = None
    ) -> List[VariableDinamica]:
        """Listar variables dinámicas"""
        query = select(VariableDinamica)

        filters = []
        if categoria:
            filters.append(VariableDinamica.categoria == categoria)
        if activa is not None:
            filters.append(VariableDinamica.activa == activa)

        if filters:
            query = query.where(and_(*filters))

        query = query.offset(skip).limit(limit).order_by(VariableDinamica.categoria, VariableDinamica.nombre)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def actualizar_variable(
        db: AsyncSession,
        variable_id: int,
        data: VariableDinamicaUpdate
    ) -> VariableDinamica:
        """Actualizar variable dinámica"""
        variable = await VariableDinamicaController.obtener_variable(db, variable_id)

        # Verificar nombre duplicado si se está actualizando
        if data.nombre and data.nombre != variable.nombre:
            result = await db.execute(
                select(VariableDinamica).where(VariableDinamica.nombre == data.nombre)
            )
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe una variable con el nombre '{data.nombre}'"
                )

        # Actualizar campos
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(variable, key, value)

        await db.flush()
        await db.refresh(variable)
        return variable

    @staticmethod
    async def eliminar_variable(db: AsyncSession, variable_id: int) -> bool:
        """Eliminar variable dinámica"""
        variable = await VariableDinamicaController.obtener_variable(db, variable_id)
        await db.delete(variable)
        return True


# ============================================
# CONTROLADOR DE PLANTILLAS
# ============================================

class PlantillaController:
    """Controlador para gestionar plantillas"""

    @staticmethod
    def extraer_variables_del_html(contenido_html: str) -> List[str]:
        """Extraer todas las variables (#VARIABLE#) del contenido HTML"""
        pattern = r'#([A-Z0-9_]+)#'
        variables = re.findall(pattern, contenido_html)
        return list(set(variables))  # Eliminar duplicados

    @staticmethod
    async def validar_variables_existen(db: AsyncSession, nombres_variables: List[str]) -> List[int]:
        """Validar que las variables existen en la BD y retornar sus IDs"""
        result = await db.execute(
            select(VariableDinamica).where(VariableDinamica.nombre.in_(nombres_variables))
        )
        variables_encontradas = result.scalars().all()

        nombres_encontrados = {v.nombre for v in variables_encontradas}
        nombres_no_encontrados = set(nombres_variables) - nombres_encontrados

        if nombres_no_encontrados:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Variables no encontradas en el sistema: {', '.join(nombres_no_encontrados)}"
            )

        return [v.id for v in variables_encontradas]

    @staticmethod
    async def crear_plantilla(db: AsyncSession, data: PlantillaCreate) -> Plantilla:
        """Crear nueva plantilla"""
        # Verificar si ya existe una plantilla con el mismo código
        result = await db.execute(
            select(Plantilla).where(Plantilla.codigo == data.codigo)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe una plantilla con el código '{data.codigo}'"
            )

        # Verificar que el tamaño de página existe
        result = await db.execute(
            select(TamanoPagina).where(TamanoPagina.id == data.tamano_pagina_id)
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tamaño de página con ID {data.tamano_pagina_id} no encontrado"
            )

        # Extraer variables del HTML
        variables_en_html = PlantillaController.extraer_variables_del_html(data.contenido_html)

        # Validar que las variables existen
        if variables_en_html:
            variables_ids = await PlantillaController.validar_variables_existen(db, variables_en_html)
            data.variables_utilizadas = json.dumps(variables_ids)

        nueva_plantilla = Plantilla(**data.model_dump())
        db.add(nueva_plantilla)
        await db.flush()
        await db.refresh(nueva_plantilla)
        return nueva_plantilla

    @staticmethod
    async def obtener_plantilla(
        db: AsyncSession,
        plantilla_id: int,
        incluir_relaciones: bool = False
    ) -> Plantilla:
        """Obtener plantilla por ID"""
        query = select(Plantilla).where(Plantilla.id == plantilla_id)

        if incluir_relaciones:
            query = query.options(selectinload(Plantilla.tamano_pagina))

        result = await db.execute(query)
        plantilla = result.scalar_one_or_none()

        if not plantilla:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plantilla con ID {plantilla_id} no encontrada"
            )
        return plantilla

    @staticmethod
    async def listar_plantillas(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        tipo: Optional[str] = None,
        categoria: Optional[str] = None,
        activa: Optional[bool] = None,
        busqueda: Optional[str] = None
    ) -> List[Plantilla]:
        """Listar plantillas con filtros"""
        query = select(Plantilla).options(selectinload(Plantilla.tamano_pagina))

        filters = []
        if tipo:
            filters.append(Plantilla.tipo == tipo)
        if categoria:
            filters.append(Plantilla.categoria == categoria)
        if activa is not None:
            filters.append(Plantilla.activa == activa)
        if busqueda:
            filters.append(
                or_(
                    Plantilla.nombre.ilike(f"%{busqueda}%"),
                    Plantilla.codigo.ilike(f"%{busqueda}%"),
                    Plantilla.descripcion.ilike(f"%{busqueda}%")
                )
            )

        if filters:
            query = query.where(and_(*filters))

        query = query.offset(skip).limit(limit).order_by(Plantilla.fecha_creacion.desc())
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def actualizar_plantilla(
        db: AsyncSession,
        plantilla_id: int,
        data: PlantillaUpdate
    ) -> Plantilla:
        """Actualizar plantilla"""
        plantilla = await PlantillaController.obtener_plantilla(db, plantilla_id)

        # Verificar código duplicado si se está actualizando
        if data.codigo and data.codigo != plantilla.codigo:
            result = await db.execute(
                select(Plantilla).where(Plantilla.codigo == data.codigo)
            )
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe una plantilla con el código '{data.codigo}'"
                )

        # Si se actualiza el contenido HTML, extraer y validar variables
        if data.contenido_html:
            variables_en_html = PlantillaController.extraer_variables_del_html(data.contenido_html)
            if variables_en_html:
                variables_ids = await PlantillaController.validar_variables_existen(db, variables_en_html)
                data.variables_utilizadas = json.dumps(variables_ids)

        # Actualizar campos
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(plantilla, key, value)

        # Incrementar versión
        plantilla.version += 1

        await db.flush()
        await db.refresh(plantilla)
        return plantilla

    @staticmethod
    async def eliminar_plantilla(db: AsyncSession, plantilla_id: int) -> bool:
        """Eliminar plantilla (soft delete)"""
        plantilla = await PlantillaController.obtener_plantilla(db, plantilla_id)
        plantilla.activa = False
        await db.flush()
        return True

    @staticmethod
    def reemplazar_variables(
        contenido_html: str,
        variables_reales: Dict[str, Any]
    ) -> str:
        """Reemplazar variables #VARIABLE# con valores reales"""
        html_renderizado = contenido_html

        for variable, valor in variables_reales.items():
            # Asegurar que la variable esté en mayúsculas
            variable_upper = variable.upper()
            patron = f"#{variable_upper}#"

            # Convertir el valor a string si no lo es
            valor_str = str(valor) if valor is not None else ""

            html_renderizado = html_renderizado.replace(patron, valor_str)

        return html_renderizado


# ============================================
# CONTROLADOR DE PROCESOS
# ============================================

class ProcesoController:
    """Controlador para gestionar procesos de impresión secuencial"""

    @staticmethod
    async def crear_proceso(
        db: AsyncSession,
        data: ProcesoCreateWithPlantillas
    ) -> Proceso:
        """Crear nuevo proceso con sus plantillas"""
        # Crear el proceso
        nuevo_proceso = Proceso(
            nombre=data.nombre,
            descripcion=data.descripcion,
            tipo_adeudo=data.tipo_adeudo,
            activo=data.activo
        )
        db.add(nuevo_proceso)
        await db.flush()

        # Agregar plantillas al proceso
        for plantilla_data in data.plantillas:
            # Verificar que la plantilla existe
            result = await db.execute(
                select(Plantilla).where(Plantilla.id == plantilla_data.plantilla_id)
            )
            if not result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Plantilla con ID {plantilla_data.plantilla_id} no encontrada"
                )

            # Crear relación proceso-plantilla
            proceso_plantilla = ProcesoPlantilla(
                proceso_id=nuevo_proceso.id,
                **plantilla_data.model_dump()
            )
            db.add(proceso_plantilla)

        await db.flush()
        await db.refresh(nuevo_proceso)
        return nuevo_proceso

    @staticmethod
    async def obtener_proceso(db: AsyncSession, proceso_id: int) -> Proceso:
        """Obtener proceso por ID con sus plantillas"""
        query = select(Proceso).where(Proceso.id == proceso_id).options(
            selectinload(Proceso.plantillas).selectinload(ProcesoPlantilla.plantilla)
        )
        result = await db.execute(query)
        proceso = result.scalar_one_or_none()

        if not proceso:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Proceso con ID {proceso_id} no encontrado"
            )
        return proceso

    @staticmethod
    async def listar_procesos(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        activo: Optional[bool] = None
    ) -> List[Proceso]:
        """Listar procesos"""
        query = select(Proceso).options(
            selectinload(Proceso.plantillas).selectinload(ProcesoPlantilla.plantilla)
        )

        if activo is not None:
            query = query.where(Proceso.activo == activo)

        query = query.offset(skip).limit(limit).order_by(Proceso.nombre)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def actualizar_proceso(
        db: AsyncSession,
        proceso_id: int,
        data: ProcesoUpdate
    ) -> Proceso:
        """Actualizar proceso"""
        proceso = await ProcesoController.obtener_proceso(db, proceso_id)

        # Actualizar campos
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(proceso, key, value)

        await db.flush()
        await db.refresh(proceso)
        return proceso

    @staticmethod
    async def agregar_plantilla_a_proceso(
        db: AsyncSession,
        proceso_id: int,
        data: ProcesoPlantillaCreate
    ) -> ProcesoPlantilla:
        """Agregar plantilla a un proceso"""
        # Verificar que el proceso existe
        await ProcesoController.obtener_proceso(db, proceso_id)

        # Verificar que la plantilla existe
        result = await db.execute(
            select(Plantilla).where(Plantilla.id == data.plantilla_id)
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plantilla con ID {data.plantilla_id} no encontrada"
            )

        # Verificar que la secuencia no esté ocupada
        result = await db.execute(
            select(ProcesoPlantilla).where(
                and_(
                    ProcesoPlantilla.proceso_id == proceso_id,
                    ProcesoPlantilla.secuencia == data.secuencia
                )
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe una plantilla con secuencia {data.secuencia} en este proceso"
            )

        # Crear relación
        proceso_plantilla = ProcesoPlantilla(
            proceso_id=proceso_id,
            **data.model_dump()
        )
        db.add(proceso_plantilla)
        await db.flush()
        await db.refresh(proceso_plantilla)
        return proceso_plantilla

    @staticmethod
    async def eliminar_proceso(db: AsyncSession, proceso_id: int) -> bool:
        """Eliminar proceso (soft delete)"""
        proceso = await ProcesoController.obtener_proceso(db, proceso_id)
        proceso.activo = False
        await db.flush()
        return True
