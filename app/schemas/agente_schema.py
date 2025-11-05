from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
import re

class AgenteBase(BaseModel):
    """Schema base de agente"""
    nombre: str = Field(..., min_length=2, max_length=255, description="Nombre del agente")
    apellidos: str = Field(..., min_length=2, max_length=255, description="Apellidos del agente")
    credencial: Optional[str] = Field(None, max_length=50, description="Número de credencial único")
    oficio: Optional[str] = Field(None, max_length=50, description="Número de oficio")
    vigencia_inicial: Optional[date] = Field(None, description="Fecha inicial de vigencia del oficio")
    vigencia_final: Optional[date] = Field(None, description="Fecha final de vigencia del oficio")
    foto_url: Optional[str] = Field(None, max_length=500, description="URL de la foto para gafete")
    telefono: Optional[str] = Field(None, max_length=15, description="Teléfono de contacto")
    email: Optional[str] = Field(None, max_length=255, description="Correo electrónico")
    estatus: Optional[str] = Field("activo", max_length=50, description="Estado: activo, bloqueado, suspendido")

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        telefono = re.sub(r'\D', '', v)
        if len(telefono) < 10:
            raise ValueError("El teléfono debe tener al menos 10 dígitos")
        return telefono

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: Optional[str]) -> Optional[str]:
        """Validar formato de email con @ y dominio válido"""
        if v is None or v == "":
            return None

        email = v.strip().lower()

        # Validar formato básico de email con @ y dominio
        email_pattern = re.compile(
            r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        )

        if not email_pattern.match(email):
            raise ValueError(
                "Email inválido. Debe contener @ y un dominio válido (ej: usuario@ejemplo.com)"
            )

        return email

    @field_validator("estatus")
    @classmethod
    def validar_estatus(cls, v: Optional[str]) -> str:
        if v is None:
            return "activo"
        estatus_validos = ["activo", "bloqueado", "suspendido"]
        if v.lower() not in estatus_validos:
            raise ValueError(f"Estatus debe ser uno de: {', '.join(estatus_validos)}")
        return v.lower()

    @field_validator("vigencia_final")
    @classmethod
    def validar_vigencias(cls, v: Optional[date], info) -> Optional[date]:
        """Validar que vigencia_final sea mayor (no igual) a vigencia_inicial"""
        if v is None:
            return None

        # Obtener vigencia_inicial de los datos
        vigencia_inicial = info.data.get("vigencia_inicial")

        if vigencia_inicial and v <= vigencia_inicial:
            raise ValueError("La fecha final de vigencia debe ser mayor (no igual) a la fecha inicial")

        return v


class AgenteCreate(AgenteBase):
    """Schema para crear agente"""
    pass


class AgenteUpdate(BaseModel):
    """Schema para actualizar agente (todos opcionales)"""
    nombre: Optional[str] = Field(None, min_length=2, max_length=255)
    apellidos: Optional[str] = Field(None, min_length=2, max_length=255)
    credencial: Optional[str] = Field(None, max_length=50)
    oficio: Optional[str] = Field(None, max_length=50)
    vigencia_inicial: Optional[date] = None
    vigencia_final: Optional[date] = None
    foto_url: Optional[str] = Field(None, max_length=500)
    telefono: Optional[str] = Field(None, max_length=15)
    email: Optional[str] = Field(None, max_length=255)
    estatus: Optional[str] = Field(None, max_length=50)

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        telefono = re.sub(r'\D', '', v)
        if len(telefono) < 10:
            raise ValueError("El teléfono debe tener al menos 10 dígitos")
        return telefono

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: Optional[str]) -> Optional[str]:
        """Validar formato de email con @ y dominio válido"""
        if v is None or v == "":
            return None

        email = v.strip().lower()

        # Validar formato básico de email con @ y dominio
        email_pattern = re.compile(
            r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        )

        if not email_pattern.match(email):
            raise ValueError(
                "Email inválido. Debe contener @ y un dominio válido (ej: usuario@ejemplo.com)"
            )

        return email

    @field_validator("estatus")
    @classmethod
    def validar_estatus(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        estatus_validos = ["activo", "inactivo", "suspendido"]
        if v.lower() not in estatus_validos:
            raise ValueError(f"Estatus debe ser uno de: {', '.join(estatus_validos)}")
        return v.lower()


class AgenteResponse(AgenteBase):
    """Schema de respuesta de agente"""
    id: int
    fecha_registro: datetime

    class Config:
        from_attributes = True


class AgenteListResponse(BaseModel):
    """Schema para listar agentes"""
    id: int
    nombre: str
    apellidos: str
    credencial: Optional[str]
    oficio: Optional[str]
    vigencia_inicial: Optional[date]
    vigencia_final: Optional[date]
    estatus: str
    fecha_registro: datetime

    class Config:
        from_attributes = True
