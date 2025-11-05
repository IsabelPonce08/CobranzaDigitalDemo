"""
Schemas de validación para Proyectos
Sistema Integral de Cobranza Digital - Simplificado
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
import re


class ProyectoBase(BaseModel):
    """Schema base de proyecto - Solo campos esenciales"""
    nombre: str = Field(..., min_length=3, max_length=255, description="Nombre del proyecto")
    descripcion: Optional[str] = Field(None, description="Descripción del proyecto")
    rfc: Optional[str] = Field(None, max_length=13, description="RFC del proyecto")
    razon_social: Optional[str] = Field(None, max_length=255, description="Razón social")
    director_responsable: Optional[str] = Field(None, max_length=255, description="Nombre del Director Responsable")

    # Logos y recursos visuales
    logo_institucional: Optional[str] = Field(None, max_length=500, description="Ruta del logo superior")
    logo_pie_pagina: Optional[str] = Field(None, max_length=500, description="Ruta del logo inferior")
    pagina_web: Optional[str] = Field(None, max_length=500, description="URL de la página web")
    color_proyecto: Optional[str] = Field(None, max_length=7, description="Color del proyecto en formato HEX")

    # Campos opcionales de ubicación
    municipio: Optional[str] = Field(None, max_length=100, description="Municipio (opcional)")
    estado: Optional[str] = Field(None, max_length=100, description="Estado (opcional)")
    codigo_inegi: Optional[str] = Field(None, max_length=20, description="Código INEGI (opcional)")

    @field_validator("rfc")
    @classmethod
    def validar_rfc(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        rfc = v.strip().upper()
        rfc_moral = re.compile(r"^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$")
        rfc_fisica = re.compile(r"^[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}$")
        if not (rfc_moral.match(rfc) or rfc_fisica.match(rfc)):
            raise ValueError("RFC inválido. Debe ser un RFC mexicano válido (12 o 13 caracteres)")
        return rfc

    @field_validator("color_proyecto")
    @classmethod
    def validar_color_hex(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        color = v.strip().upper()
        if not re.match(r"^#[0-9A-F]{6}$", color):
            raise ValueError("Color inválido. Debe ser un color HEX válido (ej: #FF5733)")
        return color

    @field_validator("pagina_web")
    @classmethod
    def validar_url(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        url = v.strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        return url


class ProyectoCreate(ProyectoBase):
    """Schema para crear proyecto"""
    pass


class ProyectoUpdate(BaseModel):
    """Schema para actualizar proyecto (todos opcionales)"""
    nombre: Optional[str] = Field(None, min_length=3, max_length=255)
    descripcion: Optional[str] = None
    rfc: Optional[str] = Field(None, max_length=13)
    razon_social: Optional[str] = Field(None, max_length=255)
    director_responsable: Optional[str] = Field(None, max_length=255)
    logo_institucional: Optional[str] = Field(None, max_length=500)
    logo_pie_pagina: Optional[str] = Field(None, max_length=500)
    pagina_web: Optional[str] = Field(None, max_length=500)
    color_proyecto: Optional[str] = Field(None, max_length=7)
    municipio: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, max_length=100)
    codigo_inegi: Optional[str] = Field(None, max_length=20)


class ProyectoResponse(ProyectoBase):
    """Schema de respuesta de proyecto"""
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProyectoListResponse(BaseModel):
    """Schema para lista paginada de proyectos"""
    id: int
    nombre: str
    rfc: Optional[str]
    municipio: Optional[str]
    estado: Optional[str]
    fecha_creacion: datetime

    class Config:
        from_attributes = True
