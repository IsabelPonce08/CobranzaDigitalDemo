"""
Esquemas de validación para Proyectos
Define los schemas de entrada/salida de la API usando Pydantic
"""

from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field, field_validator
import re


class ProjectCreate(BaseModel):
    """Schema para creación de proyecto"""

    nombre: str = Field(..., min_length=3, max_length=200, description="Nombre del proyecto")
    descripcion: str = Field(
        ..., min_length=10, max_length=1000, description="Descripción del proyecto"
    )
    rfc: str = Field(..., min_length=12, max_length=13, description="RFC mexicano")
    razonSocial: str = Field(
        ..., min_length=3, max_length=300, description="Razón social del municipio"
    )
    directorResponsable: str = Field(
        ..., min_length=3, max_length=200, description="Nombre del director responsable"
    )
    municipio: Optional[str] = Field(None, max_length=100, description="Municipio")
    estado: Optional[str] = Field(None, max_length=100, description="Estado")
    codigoINEGI: Optional[str] = Field(None, description="Código INEGI del municipio")
    activo: Optional[bool] = Field(True, description="Estado activo/inactivo del proyecto")

    @field_validator("rfc")
    @classmethod
    def validar_rfc(cls, v: str) -> str:
        """Validar formato de RFC mexicano"""
        if not v:
            raise ValueError("El RFC es requerido")

        rfc = v.strip().upper()
        rfc_moral = re.compile(r"^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$")
        rfc_fisica = re.compile(r"^[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}$")

        if not (rfc_moral.match(rfc) or rfc_fisica.match(rfc)):
            raise ValueError(
                "RFC inválido. Debe ser un RFC mexicano válido (12 o 13 caracteres)"
            )

        return rfc

    @field_validator("codigoINEGI")
    @classmethod
    def validar_codigo_inegi(cls, v: Optional[str]) -> Optional[str]:
        """Validar código INEGI"""
        if v is None or v == "":
            return None

        if not re.match(r"^\d{2,5}$", v):
            raise ValueError(
                "El código INEGI debe ser numérico y tener entre 2 y 5 dígitos"
            )

        return v

    class Config:
        json_schema_extra = {
            "example": {
                "nombre": "Proyecto Municipal XYZ",
                "descripcion": "Descripción detallada del proyecto municipal",
                "rfc": "XYZ010101ABC",
                "razonSocial": "Municipio de XYZ",
                "directorResponsable": "Juan Pérez García",
                "municipio": "Guadalajara",
                "estado": "Jalisco",
                "codigoINEGI": "14039",
                "activo": True,
            }
        }


class ProjectUpdate(BaseModel):
    """Schema para actualización de proyecto"""

    nombre: Optional[str] = Field(None, min_length=3, max_length=200)
    descripcion: Optional[str] = Field(None, min_length=10, max_length=1000)
    rfc: Optional[str] = Field(None, min_length=12, max_length=13)
    razonSocial: Optional[str] = Field(None, min_length=3, max_length=300)
    directorResponsable: Optional[str] = Field(None, min_length=3, max_length=200)
    municipio: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, max_length=100)
    codigoINEGI: Optional[str] = None
    activo: Optional[bool] = None

    @field_validator("rfc")
    @classmethod
    def validar_rfc(cls, v: Optional[str]) -> Optional[str]:
        """Validar formato de RFC mexicano"""
        if v is None:
            return None

        rfc = v.strip().upper()
        rfc_moral = re.compile(r"^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$")
        rfc_fisica = re.compile(r"^[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}$")

        if not (rfc_moral.match(rfc) or rfc_fisica.match(rfc)):
            raise ValueError(
                "RFC inválido. Debe ser un RFC mexicano válido (12 o 13 caracteres)"
            )

        return rfc

    @field_validator("codigoINEGI")
    @classmethod
    def validar_codigo_inegi(cls, v: Optional[str]) -> Optional[str]:
        """Validar código INEGI"""
        if v is None or v == "":
            return None

        if not re.match(r"^\d{2,5}$", v):
            raise ValueError(
                "El código INEGI debe ser numérico y tener entre 2 y 5 dígitos"
            )

        return v


class ProjectResponse(BaseModel):
    """Schema de respuesta de proyecto"""

    id: str = Field(..., description="ID del proyecto")
    nombre: str
    descripcion: str
    rfc: str
    razonSocial: str
    directorResponsable: str
    logo: Optional[str] = None
    logoPiePagina: Optional[str] = None
    logoUrl: Optional[str] = None
    logoPiePaginaUrl: Optional[str] = None
    municipio: Optional[str] = None
    estado: Optional[str] = None
    codigoINEGI: Optional[str] = None
    ubicacionCompleta: Optional[str] = None
    activo: bool
    fechaCreacion: datetime
    fechaActualizacion: datetime

    class Config:
        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class PaginationInfo(BaseModel):
    """Información de paginación"""

    total: int = Field(..., description="Total de registros")
    page: int = Field(..., description="Página actual")
    limit: int = Field(..., description="Límite de registros por página")
    totalPages: int = Field(..., description="Total de páginas")
    hasNextPage: bool = Field(..., description="¿Hay página siguiente?")
    hasPrevPage: bool = Field(..., description="¿Hay página anterior?")
    nextPage: Optional[int] = Field(None, description="Número de página siguiente")
    prevPage: Optional[int] = Field(None, description="Número de página anterior")


class ProjectListResponse(BaseModel):
    """Schema de respuesta para lista de proyectos con paginación"""

    success: bool = True
    message: str
    data: List[ProjectResponse]
    pagination: PaginationInfo
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class ProjectStats(BaseModel):
    """Schema para estadísticas de proyectos"""

    total: int
    activos: int
    inactivos: int
    porEstado: List[dict]


class APIResponse(BaseModel):
    """Schema genérico de respuesta de la API"""

    success: bool
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class ErrorResponse(BaseModel):
    """Schema de respuesta de error"""

    success: bool = False
    message: str
    errors: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
