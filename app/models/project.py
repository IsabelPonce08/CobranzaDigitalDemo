"""
Modelo de Proyecto Municipal
Define el esquema y validaciones para los proyectos del sistema PAE
"""

from datetime import datetime
from typing import Optional
from bson import ObjectId
from pydantic import BaseModel, Field, field_validator
import re


class PyObjectId(ObjectId):
    """Validador personalizado para ObjectId de MongoDB"""

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("ObjectId inválido")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class ProjectModel(BaseModel):
    """Modelo de Proyecto Municipal para MongoDB"""

    id: Optional[PyObjectId] = Field(alias="_id", default=None)

    # Información básica del proyecto
    nombre: str = Field(..., min_length=3, max_length=200)
    descripcion: str = Field(..., min_length=10, max_length=1000)

    # Información fiscal
    rfc: str = Field(..., min_length=12, max_length=13)
    razonSocial: str = Field(..., min_length=3, max_length=300, alias="razonSocial")

    # Responsable del proyecto
    directorResponsable: str = Field(
        ..., min_length=3, max_length=200, alias="directorResponsable"
    )

    # Imágenes del proyecto
    logo: Optional[str] = None
    logoPiePagina: Optional[str] = Field(None, alias="logoPiePagina")

    # Información geográfica (opcional)
    municipio: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, max_length=100)
    codigoINEGI: Optional[str] = Field(None, alias="codigoINEGI")

    # Estado del proyecto
    activo: bool = True

    # Timestamps
    fechaCreacion: datetime = Field(default_factory=datetime.utcnow, alias="fechaCreacion")
    fechaActualizacion: datetime = Field(
        default_factory=datetime.utcnow, alias="fechaActualizacion"
    )

    @field_validator("rfc")
    @classmethod
    def validar_rfc(cls, v: str) -> str:
        """Validar formato de RFC mexicano"""
        if not v:
            raise ValueError("El RFC es requerido")

        # Convertir a mayúsculas y eliminar espacios
        rfc = v.strip().upper()

        # RFC Persona Moral (12 caracteres)
        rfc_moral = re.compile(r"^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$")

        # RFC Persona Física (13 caracteres)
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
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str, datetime: lambda v: v.isoformat()}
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


class ProjectInDB(ProjectModel):
    """Modelo de proyecto como se almacena en la base de datos"""

    pass


class ProjectUpdate(BaseModel):
    """Modelo para actualización de proyecto (todos los campos opcionales)"""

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

        # Convertir a mayúsculas y eliminar espacios
        rfc = v.strip().upper()

        # RFC Persona Moral (12 caracteres)
        rfc_moral = re.compile(r"^[A-ZÑ&]{3}[0-9]{6}[A-Z0-9]{3}$")

        # RFC Persona Física (13 caracteres)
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
                "nombre": "Proyecto Actualizado",
                "descripcion": "Nueva descripción del proyecto",
            }
        }
