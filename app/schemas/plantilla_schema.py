"""
Schemas Pydantic para el módulo de Plantillas y Documentos
Sistema Integral de Cobranza Digital
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal


# ============================================
# SCHEMAS PARA TAMAÑOS DE PÁGINA
# ============================================

class TamanoPaginaBase(BaseModel):
    """Schema base de tamaño de página"""
    nombre: str = Field(..., min_length=2, max_length=50, description="Nombre del tamaño (Carta, Legal, etc.)")
    descripcion: Optional[str] = Field(None, max_length=255, description="Descripción del tamaño")
    ancho_mm: Decimal = Field(..., gt=0, description="Ancho en milímetros")
    alto_mm: Decimal = Field(..., gt=0, description="Alto en milímetros")
    activo: Optional[bool] = Field(True, description="Estado activo/inactivo")


class TamanoPaginaCreate(TamanoPaginaBase):
    """Schema para crear tamaño de página"""
    pass


class TamanoPaginaUpdate(BaseModel):
    """Schema para actualizar tamaño de página"""
    nombre: Optional[str] = Field(None, min_length=2, max_length=50)
    descripcion: Optional[str] = Field(None, max_length=255)
    ancho_mm: Optional[Decimal] = Field(None, gt=0)
    alto_mm: Optional[Decimal] = Field(None, gt=0)
    activo: Optional[bool] = None


class TamanoPaginaResponse(TamanoPaginaBase):
    """Schema de respuesta de tamaño de página"""
    id: int
    fecha_creacion: datetime

    class Config:
        from_attributes = True


# ============================================
# SCHEMAS PARA VARIABLES DINÁMICAS
# ============================================

class VariableDinamicaBase(BaseModel):
    """Schema base de variable dinámica"""
    nombre: str = Field(..., min_length=2, max_length=100, description="Nombre de la variable (sin #)")
    descripcion: Optional[str] = Field(None, max_length=255, description="Descripción de la variable")
    tipo_dato: str = Field(..., description="Tipo de dato: texto, numero, fecha, moneda, booleano")
    ejemplo: Optional[str] = Field(None, max_length=255, description="Ejemplo de uso")
    categoria: str = Field(..., description="Categoría: contribuyente, cuenta, proyecto, agente, fecha")
    activa: Optional[bool] = Field(True, description="Estado activo/inactivo")

    @field_validator("tipo_dato")
    @classmethod
    def validar_tipo_dato(cls, v: str) -> str:
        tipos_validos = ["texto", "numero", "fecha", "moneda", "booleano"]
        if v.lower() not in tipos_validos:
            raise ValueError(f"Tipo de dato debe ser uno de: {', '.join(tipos_validos)}")
        return v.lower()

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: str) -> str:
        categorias_validas = ["contribuyente", "cuenta", "proyecto", "agente", "fecha", "sistema"]
        if v.lower() not in categorias_validas:
            raise ValueError(f"Categoría debe ser una de: {', '.join(categorias_validas)}")
        return v.lower()

    @field_validator("nombre")
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        """Convertir a mayúsculas y validar formato"""
        nombre = v.strip().upper().replace(" ", "_")
        if not nombre.replace("_", "").isalnum():
            raise ValueError("El nombre solo puede contener letras, números y guiones bajos")
        return nombre


class VariableDinamicaCreate(VariableDinamicaBase):
    """Schema para crear variable dinámica"""
    pass


class VariableDinamicaUpdate(BaseModel):
    """Schema para actualizar variable dinámica"""
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=255)
    tipo_dato: Optional[str] = None
    ejemplo: Optional[str] = Field(None, max_length=255)
    categoria: Optional[str] = None
    activa: Optional[bool] = None

    @field_validator("tipo_dato")
    @classmethod
    def validar_tipo_dato(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        tipos_validos = ["texto", "numero", "fecha", "moneda", "booleano"]
        if v.lower() not in tipos_validos:
            raise ValueError(f"Tipo de dato debe ser uno de: {', '.join(tipos_validos)}")
        return v.lower()

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        categorias_validas = ["contribuyente", "cuenta", "proyecto", "agente", "fecha", "sistema"]
        if v.lower() not in categorias_validas:
            raise ValueError(f"Categoría debe ser una de: {', '.join(categorias_validas)}")
        return v.lower()


class VariableDinamicaResponse(VariableDinamicaBase):
    """Schema de respuesta de variable dinámica"""
    id: int
    fecha_creacion: datetime

    class Config:
        from_attributes = True


# ============================================
# SCHEMAS PARA PLANTILLAS
# ============================================

class PlantillaBase(BaseModel):
    """Schema base de plantilla"""
    codigo: str = Field(..., min_length=2, max_length=50, description="Código único de la plantilla")
    nombre: str = Field(..., min_length=3, max_length=255, description="Nombre de la plantilla")
    descripcion: Optional[str] = Field(None, description="Descripción detallada")
    tipo: str = Field(..., description="Tipo: oficio, notificacion, carta, citatorio, requerimiento, acta")
    categoria: str = Field(..., description="Categoría: administrativa, judicial, informativa, legal")
    folio_prefijo: Optional[str] = Field(None, max_length=20, description="Prefijo para el folio")
    concepto: Optional[str] = Field(None, max_length=255, description="Concepto o asunto")
    contenido_html: str = Field(..., description="Contenido HTML del Rich Text Editor")
    tamano_pagina_id: int = Field(..., description="ID del tamaño de página")
    variables_utilizadas: Optional[str] = Field(None, description="JSON array de IDs de variables")
    estilos_css: Optional[str] = Field(None, description="CSS personalizado")
    encabezado_html: Optional[str] = Field(None, description="HTML del encabezado")
    pie_pagina_html: Optional[str] = Field(None, description="HTML del pie de página")
    activa: Optional[bool] = Field(True, description="Estado activo/inactivo")

    @field_validator("tipo")
    @classmethod
    def validar_tipo(cls, v: str) -> str:
        tipos_validos = ["oficio", "notificacion", "carta", "citatorio", "requerimiento", "acta"]
        if v.lower() not in tipos_validos:
            raise ValueError(f"Tipo debe ser uno de: {', '.join(tipos_validos)}")
        return v.lower()

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: str) -> str:
        categorias_validas = ["administrativa", "judicial", "informativa", "legal"]
        if v.lower() not in categorias_validas:
            raise ValueError(f"Categoría debe ser una de: {', '.join(categorias_validas)}")
        return v.lower()

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, v: str) -> str:
        """Convertir a mayúsculas y validar formato"""
        codigo = v.strip().upper().replace(" ", "-")
        if not codigo.replace("-", "").replace("_", "").isalnum():
            raise ValueError("El código solo puede contener letras, números, guiones y guiones bajos")
        return codigo


class PlantillaCreate(PlantillaBase):
    """Schema para crear plantilla"""
    creado_por: int = Field(..., description="ID del usuario creador")


class PlantillaUpdate(BaseModel):
    """Schema para actualizar plantilla"""
    codigo: Optional[str] = Field(None, min_length=2, max_length=50)
    nombre: Optional[str] = Field(None, min_length=3, max_length=255)
    descripcion: Optional[str] = None
    tipo: Optional[str] = None
    categoria: Optional[str] = None
    folio_prefijo: Optional[str] = Field(None, max_length=20)
    concepto: Optional[str] = Field(None, max_length=255)
    contenido_html: Optional[str] = None
    tamano_pagina_id: Optional[int] = None
    variables_utilizadas: Optional[str] = None
    estilos_css: Optional[str] = None
    encabezado_html: Optional[str] = None
    pie_pagina_html: Optional[str] = None
    activa: Optional[bool] = None

    @field_validator("tipo")
    @classmethod
    def validar_tipo(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        tipos_validos = ["oficio", "notificacion", "carta", "citatorio", "requerimiento", "acta"]
        if v.lower() not in tipos_validos:
            raise ValueError(f"Tipo debe ser uno de: {', '.join(tipos_validos)}")
        return v.lower()

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        categorias_validas = ["administrativa", "judicial", "informativa", "legal"]
        if v.lower() not in categorias_validas:
            raise ValueError(f"Categoría debe ser una de: {', '.join(categorias_validas)}")
        return v.lower()


class PlantillaResponse(PlantillaBase):
    """Schema de respuesta de plantilla"""
    id: int
    version: int
    creado_por: int
    fecha_creacion: datetime
    ultima_actualizacion: datetime
    tamano_pagina: Optional[TamanoPaginaResponse] = None

    class Config:
        from_attributes = True


class PlantillaListResponse(BaseModel):
    """Schema para listar plantillas (versión simplificada)"""
    id: int
    codigo: str
    nombre: str
    tipo: str
    categoria: str
    activa: bool
    version: int
    fecha_creacion: datetime

    class Config:
        from_attributes = True


# ============================================
# SCHEMAS PARA PROCESOS
# ============================================

class ProcesoBase(BaseModel):
    """Schema base de proceso"""
    nombre: str = Field(..., min_length=3, max_length=255, description="Nombre del proceso")
    descripcion: Optional[str] = Field(None, description="Descripción del proceso")
    tipo_adeudo: Optional[str] = Field(None, max_length=50, description="Tipo de adeudo aplicable")
    activo: Optional[bool] = Field(True, description="Estado activo/inactivo")


class ProcesoCreate(ProcesoBase):
    """Schema para crear proceso"""
    pass


class ProcesoUpdate(BaseModel):
    """Schema para actualizar proceso"""
    nombre: Optional[str] = Field(None, min_length=3, max_length=255)
    descripcion: Optional[str] = None
    tipo_adeudo: Optional[str] = Field(None, max_length=50)
    activo: Optional[bool] = None


class ProcesoPlantillaBase(BaseModel):
    """Schema base de relación proceso-plantilla"""
    plantilla_id: int = Field(..., description="ID de la plantilla")
    secuencia: int = Field(..., ge=1, description="Orden de ejecución (1, 2, 3...)")
    dias_espera: Optional[int] = Field(0, ge=0, description="Días de espera desde documento anterior")
    porcentaje_avance: Optional[Decimal] = Field(None, ge=0, le=100, description="Porcentaje de avance (0-100)")
    status_impresion: Optional[str] = Field("pendiente", description="Estado de impresión")
    status_ejecucion: Optional[str] = Field("no_iniciado", description="Estado de ejecución")
    requiere_aprobacion: Optional[bool] = Field(False, description="Requiere aprobación")
    genera_notificacion: Optional[bool] = Field(True, description="Genera notificación")

    @field_validator("status_impresion")
    @classmethod
    def validar_status_impresion(cls, v: str) -> str:
        estados_validos = ["pendiente", "en_proceso", "completado", "cancelado"]
        if v.lower() not in estados_validos:
            raise ValueError(f"Status de impresión debe ser uno de: {', '.join(estados_validos)}")
        return v.lower()

    @field_validator("status_ejecucion")
    @classmethod
    def validar_status_ejecucion(cls, v: str) -> str:
        estados_validos = ["no_iniciado", "en_ejecucion", "finalizado"]
        if v.lower() not in estados_validos:
            raise ValueError(f"Status de ejecución debe ser uno de: {', '.join(estados_validos)}")
        return v.lower()


class ProcesoPlantillaCreate(ProcesoPlantillaBase):
    """Schema para crear relación proceso-plantilla"""
    pass


class ProcesoPlantillaUpdate(BaseModel):
    """Schema para actualizar relación proceso-plantilla"""
    secuencia: Optional[int] = Field(None, ge=1)
    dias_espera: Optional[int] = Field(None, ge=0)
    porcentaje_avance: Optional[Decimal] = Field(None, ge=0, le=100)
    status_impresion: Optional[str] = None
    status_ejecucion: Optional[str] = None
    requiere_aprobacion: Optional[bool] = None
    genera_notificacion: Optional[bool] = None


class ProcesoPlantillaResponse(ProcesoPlantillaBase):
    """Schema de respuesta de relación proceso-plantilla"""
    id: int
    proceso_id: int
    plantilla: Optional[PlantillaListResponse] = None

    class Config:
        from_attributes = True


class ProcesoResponse(ProcesoBase):
    """Schema de respuesta de proceso"""
    id: int
    fecha_creacion: datetime
    ultima_actualizacion: datetime
    plantillas: List[ProcesoPlantillaResponse] = []

    class Config:
        from_attributes = True


class ProcesoCreateWithPlantillas(ProcesoBase):
    """Schema para crear proceso con plantillas"""
    plantillas: List[ProcesoPlantillaCreate] = Field([], description="Lista de plantillas del proceso")


# ============================================
# SCHEMAS PARA VISTA PRELIMINAR DE PDF
# ============================================

class PlantillaPreviewRequest(BaseModel):
    """Schema para solicitar vista preliminar de plantilla"""
    plantilla_id: int = Field(..., description="ID de la plantilla")
    variables_reales: dict = Field(..., description="Diccionario con valores reales de variables")


class PlantillaPreviewResponse(BaseModel):
    """Schema de respuesta de vista preliminar"""
    success: bool
    html_renderizado: str = Field(..., description="HTML con variables reemplazadas")
    pdf_url: Optional[str] = Field(None, description="URL del PDF generado temporalmente")
    mensaje: Optional[str] = None


# ============================================
# SCHEMAS PARA EXPORTACIÓN DE DOCUMENTOS
# ============================================

class DocumentoExportRequest(BaseModel):
    """Schema para exportar documento"""
    plantilla_id: int = Field(..., description="ID de la plantilla")
    cuenta_id: Optional[int] = Field(None, description="ID de la cuenta asociada")
    variables_reales: dict = Field(..., description="Diccionario con valores reales de variables")
    formato: str = Field("pdf", description="Formato de exportación: pdf, html, docx")

    @field_validator("formato")
    @classmethod
    def validar_formato(cls, v: str) -> str:
        formatos_validos = ["pdf", "html", "docx"]
        if v.lower() not in formatos_validos:
            raise ValueError(f"Formato debe ser uno de: {', '.join(formatos_validos)}")
        return v.lower()


# ============================================
# SCHEMAS PARA GENERACIÓN AUTOMÁTICA CON IDs
# ============================================

class DocumentoAutoRequest(BaseModel):
    """Schema para generación automática de documento con cálculo de variables"""
    plantilla_id: int = Field(..., description="ID de la plantilla")
    cuenta_id: Optional[int] = Field(None, description="ID de la cuenta")
    proyecto_id: Optional[int] = Field(None, description="ID del proyecto")
    agente_id: Optional[int] = Field(None, description="ID del agente")
    variables_extra: Optional[dict] = Field({}, description="Variables adicionales personalizadas")
    generar_pdf: Optional[bool] = Field(False, description="Si se debe generar PDF o solo preview")

    class Config:
        json_schema_extra = {
            "example": {
                "plantilla_id": 1,
                "cuenta_id": 123,
                "proyecto_id": 1,
                "agente_id": 45,
                "variables_extra": {
                    "NUMERO_OFICIO": "OF/2025/001234"
                },
                "generar_pdf": False
            }
        }
