"""
Modelos de Base de Datos - SQLAlchemy
Sistema Integral de Cobranza Digital
Basado en el schema DBML completo
"""

from sqlalchemy import (
    Column, Integer, String, Boolean, Text, DECIMAL, Date, DateTime,
    ForeignKey, UniqueConstraint, Index
)
from datetime import datetime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.config.database import Base


# ============================================
# MÓDULO DE GESTIÓN DE USUARIOS Y ROLES
# ============================================

class Usuario(Base):
    """Tabla de usuarios del sistema"""
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    rol = Column(String(50))  # Administrador, Digitalizador, Consultor, Reportes/Dirección
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    proyectos = relationship("UsuarioProyecto", back_populates="usuario", cascade="all, delete-orphan")
    historial_cuentas = relationship("HistorialCuenta", back_populates="usuario")
    pagos_registrados = relationship("Pago", back_populates="usuario_registro")
    cuentas_asignadas = relationship("Cuenta", back_populates="agente_asignado", foreign_keys="[Cuenta.agente_asignado_id]")
    plantillas_creadas = relationship("Plantilla", back_populates="creado_por_usuario")
    documentos_generados = relationship("DocumentoGenerado", back_populates="usuario_generador")
    documentos_asignados = relationship("DocumentoAsignado", back_populates="asignado_por_usuario", foreign_keys="[DocumentoAsignado.asignado_por]")


# ============================================
# MÓDULO DE PROYECTOS
# ============================================

class Proyecto(Base):
    """Tabla de proyectos municipales - Simplificada con campos esenciales"""
    __tablename__ = "proyectos"

    id = Column(Integer, primary_key=True, index=True)

    # Campos principales
    nombre = Column(String(255), nullable=False, index=True)
    descripcion = Column(Text)

    # RFC y Razón Social
    rfc = Column(String(13))
    razon_social = Column(String(255))

    # Director Responsable
    director_responsable = Column(String(255))

    # Logos y recursos visuales
    logo_institucional = Column(String(500))  # Logo superior
    logo_pie_pagina = Column(String(500))     # Logo inferior
    pagina_web = Column(String(500))          # URL de la página web
    color_proyecto = Column(String(7))        # Color en formato HEX (#RRGGBB)

    # Campos opcionales de ubicación
    municipio = Column(String(100))
    estado = Column(String(100))
    codigo_inegi = Column(String(20))

    # Metadatos
    activo = Column(Boolean, default=True, index=True)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())
    fecha_actualizacion = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relaciones
    usuarios = relationship("UsuarioProyecto", back_populates="proyecto", cascade="all, delete-orphan")
    cuentas = relationship("Cuenta", back_populates="proyecto")
    facturas = relationship("Factura", back_populates="proyecto")
    documentos_generados = relationship("DocumentoGenerado", back_populates="proyecto")


class UsuarioProyecto(Base):
    """Relación muchos a muchos entre usuarios y proyectos"""
    __tablename__ = "usuarios_proyectos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id", ondelete="CASCADE"), nullable=False)
    perfil = Column(String(100))  # Rol específico en este proyecto: Gestor, Supervisor, Coordinador
    fecha_asignacion = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    usuario = relationship("Usuario", back_populates="proyectos")
    proyecto = relationship("Proyecto", back_populates="usuarios")

    # Constraints
    __table_args__ = (
        UniqueConstraint("usuario_id", "proyecto_id", name="uq_usuario_proyecto"),
    )


# ============================================
# MÓDULO DE CONTROL - CORAZÓN DEL SISTEMA
# ============================================

class Agente(Base):
    """Tabla de agentes/notificadores de cobranza"""
    __tablename__ = "agentes"

    id = Column(Integer, primary_key=True, index=True)

    # Información básica del agente
    nombre = Column(String(255), nullable=False)
    apellidos = Column(String(255), nullable=False)

    # Credencial y oficio
    credencial = Column(String(50), unique=True, index=True)
    oficio = Column(String(50), nullable=True)

    # Vigencia del oficio
    vigencia_inicial = Column(Date, nullable=True)
    vigencia_final = Column(Date, nullable=True)

    # Foto para gafete
    foto_url = Column(String(500))

    # Datos de contacto
    telefono = Column(String(15))
    email = Column(String(255))

    # Estado del agente
    estatus = Column(String(50), default="activo", index=True)  # activo, inactivo, suspendido

    # Timestamps
    fecha_registro = Column(DateTime, default=datetime.utcnow, server_default=func.now(), nullable=False)


class Cuenta(Base):
    """Tabla de cuentas por cobrar - Corazón del sistema"""
    __tablename__ = "cuentas"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False)
    folio = Column(String(50), unique=True, index=True)
    contribuyente_nombre = Column(String(255))
    contribuyente_rfc = Column(String(13))
    contribuyente_direccion = Column(Text)
    tipo_adeudo = Column(String(50))  # predial, agua, multa, traslado_dominio, otros
    monto_original = Column(DECIMAL(10, 2))
    monto_actualizado = Column(DECIMAL(10, 2))
    monto_pendiente = Column(DECIMAL(10, 2))
    fecha_vencimiento = Column(Date)
    estatus = Column(String(50), index=True)  # vigente, vencida, en_gestion, legal, pagada
    agente_asignado_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    fecha_asignacion = Column(DateTime)
    prioridad = Column(String(20))  # baja, media, alta, urgente
    notas = Column(Text)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())
    ultima_actualizacion = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="cuentas")
    agente_asignado = relationship("Usuario", back_populates="cuentas_asignadas", foreign_keys=[agente_asignado_id])
    detalles = relationship("DetalleCuenta", back_populates="cuenta", cascade="all, delete-orphan")
    historial = relationship("HistorialCuenta", back_populates="cuenta", cascade="all, delete-orphan")
    pagos = relationship("Pago", back_populates="cuenta")
    documentos_generados = relationship("DocumentoGenerado", back_populates="cuenta")
    documentos_asignados = relationship("DocumentoAsignado", back_populates="cuenta")
    notificaciones = relationship("Notificacion", back_populates="cuenta")


class DetalleCuenta(Base):
    """Detalles de la cuenta (impuestos, multas, gastos, etc.)"""
    __tablename__ = "Detalle_Cuenta"

    id = Column(Integer, primary_key=True, index=True)
    cuentas_id = Column(Integer, ForeignKey("cuentas.id", ondelete="RESTRICT"), nullable=False)
    impuestos = Column(DECIMAL(10, 2))
    multas = Column(DECIMAL(10, 2))
    gastos = Column(DECIMAL(10, 2))
    bimestres = Column(Integer)
    años = Column(Integer)

    # Relaciones
    cuenta = relationship("Cuenta", back_populates="detalles")


class HistorialCuenta(Base):
    """Historial de cambios en las cuentas"""
    __tablename__ = "historial_cuentas"

    id = Column(Integer, primary_key=True, index=True)
    cuenta_id = Column(Integer, ForeignKey("cuentas.id", ondelete="CASCADE"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    accion = Column(String(100))  # Creación, Edición, Asignación, Pago, Cambio de estatus
    descripcion = Column(Text)
    monto_afectado = Column(DECIMAL(10, 2))
    estatus_anterior = Column(String(50))
    estatus_nuevo = Column(String(50))
    fecha_accion = Column(DateTime, server_default=func.current_timestamp(), index=True)

    # Relaciones
    cuenta = relationship("Cuenta", back_populates="historial")
    usuario = relationship("Usuario", back_populates="historial_cuentas")


# ============================================
# MÓDULO DE PAGOS
# ============================================

class Pago(Base):
    """Registro de pagos recibidos"""
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    cuenta_id = Column(Integer, ForeignKey("cuentas.id", ondelete="RESTRICT"), nullable=False)
    folio_pago = Column(String(50), unique=True, index=True)
    monto_pagado = Column(DECIMAL(10, 2), nullable=False)
    fecha_pago = Column(Date, nullable=False, index=True)
    metodo_pago = Column(String(50))  # efectivo, transferencia, tarjeta, cheque, otro
    referencia_bancaria = Column(String(100))
    comprobante_url = Column(String(500))
    notas = Column(Text)
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    fecha_registro = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    cuenta = relationship("Cuenta", back_populates="pagos")
    usuario_registro = relationship("Usuario", back_populates="pagos_registrados")


# ============================================
# MÓDULO DE FACTURACIÓN
# ============================================

class Factura(Base):
    """Facturas emitidas"""
    __tablename__ = "facturas"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False)
    folio_factura = Column(String(50), unique=True, nullable=False, index=True)
    fecha_emision = Column(Date, nullable=False, index=True)
    lugar_expedicion = Column(String(255))
    cliente_rfc = Column(String(13), nullable=False)
    cliente_nombre = Column(String(255), nullable=False)
    cliente_direccion = Column(Text)
    subtotal = Column(DECIMAL(10, 2), nullable=False)
    iva = Column(DECIMAL(10, 2), nullable=False)
    total = Column(DECIMAL(10, 2), nullable=False)
    metodo_pago = Column(String(50))
    forma_pago = Column(String(50))
    xml_url = Column(String(500))
    pdf_url = Column(String(500))
    estatus = Column(String(50))  # activa, cancelada
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="facturas")
    conceptos = relationship("ConceptoFactura", back_populates="factura", cascade="all, delete-orphan")


class ConceptoFactura(Base):
    """Líneas de detalle de las facturas"""
    __tablename__ = "conceptos_factura"

    id = Column(Integer, primary_key=True, index=True)
    factura_id = Column(Integer, ForeignKey("facturas.id", ondelete="CASCADE"), nullable=False)
    descripcion = Column(Text, nullable=False)
    cantidad = Column(DECIMAL(10, 2), nullable=False)
    precio_unitario = Column(DECIMAL(10, 2), nullable=False)
    importe = Column(DECIMAL(10, 2), nullable=False)

    # Relaciones
    factura = relationship("Factura", back_populates="conceptos")


# ============================================
# MÓDULO DE PLANTILLAS Y DOCUMENTOS
# ============================================

class TamanoPagina(Base):
    """Tamaños de página para documentos (Carta, Legal, Oficio, etc.)"""
    __tablename__ = "tamanos_pagina"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, nullable=False, index=True)  # Carta, Legal, Oficio, A4, etc.
    descripcion = Column(String(255))
    ancho_mm = Column(DECIMAL(6, 2), nullable=False)  # Ancho en milímetros
    alto_mm = Column(DECIMAL(6, 2), nullable=False)   # Alto en milímetros
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    plantillas = relationship("Plantilla", back_populates="tamano_pagina")


class VariableDinamica(Base):
    """Variables dinámicas disponibles para usar en plantillas (#VARIABLE#)"""
    __tablename__ = "variables_dinamicas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False, index=True)  # NOMBRE_CONTRIBUYENTE, FOLIO, etc.
    descripcion = Column(String(255))
    tipo_dato = Column(String(50))  # texto, numero, fecha, moneda, booleano
    ejemplo = Column(String(255))  # Ejemplo de uso
    categoria = Column(String(50))  # contribuyente, cuenta, proyecto, agente, fecha
    activa = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())


class Plantilla(Base):
    """Plantillas de documentos (oficios, notificaciones, cartas, etc.)"""
    __tablename__ = "plantillas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, index=True)  # Código único de la plantilla
    nombre = Column(String(255), nullable=False)
    descripcion = Column(Text)  # Descripción detallada de la plantilla
    tipo = Column(String(50))  # oficio, notificacion, carta, citatorio, requerimiento, acta
    categoria = Column(String(50))  # administrativa, judicial, informativa, legal
    folio_prefijo = Column(String(20))  # Prefijo para el folio (ej: "OF-", "NOT-")
    concepto = Column(String(255))  # Concepto o asunto del documento

    # Contenido y diseño
    contenido_html = Column(Text)  # HTML del Rich Text Editor con variables dinámicas #VARIABLE#

    # Tamaño de página
    tamano_pagina_id = Column(Integer, ForeignKey("tamanos_pagina.id", ondelete="RESTRICT"), nullable=False)

    # Variables utilizadas en esta plantilla (JSON array de IDs)
    variables_utilizadas = Column(Text)  # JSON: [1, 2, 3, ...] IDs de variables_dinamicas

    # Configuración de estilo
    estilos_css = Column(Text)  # CSS personalizado para la plantilla
    encabezado_html = Column(Text)  # HTML del encabezado (logo, membrete)
    pie_pagina_html = Column(Text)  # HTML del pie de página

    # Estado y control
    activa = Column(Boolean, default=True, index=True)
    version = Column(Integer, default=1)  # Control de versiones

    # Auditoría
    creado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())
    ultima_actualizacion = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relaciones
    creado_por_usuario = relationship("Usuario", back_populates="plantillas_creadas")
    tamano_pagina = relationship("TamanoPagina", back_populates="plantillas")
    documentos_generados = relationship("DocumentoGenerado", back_populates="plantilla")
    procesos = relationship("ProcesoPlantilla", back_populates="plantilla")


class Proceso(Base):
    """Procesos de impresión secuencial - Define flujos de documentos"""
    __tablename__ = "procesos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False, index=True)  # Ej: "Proceso de Cobro Estándar"
    descripcion = Column(Text)
    tipo_adeudo = Column(String(50))  # predial, agua, multa, etc. (puede aplicar a varios)
    activo = Column(Boolean, default=True, index=True)
    fecha_creacion = Column(DateTime, server_default=func.current_timestamp())
    ultima_actualizacion = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relaciones
    plantillas = relationship("ProcesoPlantilla", back_populates="proceso", cascade="all, delete-orphan")


class ProcesoPlantilla(Base):
    """Relación entre procesos y plantillas con configuración de secuencia"""
    __tablename__ = "procesos_plantillas"

    id = Column(Integer, primary_key=True, index=True)
    proceso_id = Column(Integer, ForeignKey("procesos.id", ondelete="CASCADE"), nullable=False)
    plantilla_id = Column(Integer, ForeignKey("plantillas.id", ondelete="RESTRICT"), nullable=False)

    # Configuración de secuencia
    secuencia = Column(Integer, nullable=False)  # Orden de ejecución: 1, 2, 3...
    dias_espera = Column(Integer, default=0)  # Días de espera desde el documento anterior
    porcentaje_avance = Column(DECIMAL(5, 2))  # Porcentaje de avance en el proceso (0-100)

    # Estado de ejecución
    status_impresion = Column(String(50), default="pendiente")  # pendiente, en_proceso, completado, cancelado
    status_ejecucion = Column(String(50), default="no_iniciado")  # no_iniciado, en_ejecucion, finalizado

    # Configuración adicional
    requiere_aprobacion = Column(Boolean, default=False)
    genera_notificacion = Column(Boolean, default=True)

    # Relaciones
    proceso = relationship("Proceso", back_populates="plantillas")
    plantilla = relationship("Plantilla", back_populates="procesos")

    # Constraints
    __table_args__ = (
        UniqueConstraint("proceso_id", "secuencia", name="uq_proceso_secuencia"),
    )


class DocumentoGenerado(Base):
    """Documentos generados a partir de plantillas"""
    __tablename__ = "documentos_generados"

    id = Column(Integer, primary_key=True, index=True)
    plantilla_id = Column(Integer, ForeignKey("plantillas.id", ondelete="RESTRICT"), nullable=False)
    cuenta_id = Column(Integer, ForeignKey("cuentas.id", ondelete="SET NULL"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False)
    usuario_generador_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    folio_documento = Column(String(50), unique=True, index=True)
    nombre_documento = Column(String(255))
    pdf_url = Column(String(500))
    fecha_generacion = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    plantilla = relationship("Plantilla", back_populates="documentos_generados")
    cuenta = relationship("Cuenta", back_populates="documentos_generados")
    proyecto = relationship("Proyecto", back_populates="documentos_generados")
    usuario_generador = relationship("Usuario", back_populates="documentos_generados")
    asignaciones = relationship("DocumentoAsignado", back_populates="documento_generado")


class DocumentoAsignado(Base):
    """Documentos asignados a cuentas para notificación"""
    __tablename__ = "documentos_asignados"

    id = Column(Integer, primary_key=True, index=True)
    documento_generado_id = Column(Integer, ForeignKey("documentos_generados.id", ondelete="RESTRICT"), nullable=False)
    cuenta_id = Column(Integer, ForeignKey("cuentas.id", ondelete="RESTRICT"), nullable=False)
    notificador_id = Column(Integer, ForeignKey("notificadores.id", ondelete="SET NULL"))
    tipo_entrega = Column(String(50))  # notificacion_fisica, correo_electronico, whatsapp, mensajeria
    fecha_asignacion = Column(DateTime, server_default=func.current_timestamp())
    fecha_entrega_programada = Column(Date)
    fecha_entrega_real = Column(DateTime)
    estatus = Column(String(50))  # pendiente, asignado, en_ruta, entregado, fallido, cancelado
    asignado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)

    # Relaciones
    documento_generado = relationship("DocumentoGenerado", back_populates="asignaciones")
    cuenta = relationship("Cuenta", back_populates="documentos_asignados")
    notificador = relationship("Notificador", back_populates="documentos_asignados")
    asignado_por_usuario = relationship("Usuario", back_populates="documentos_asignados", foreign_keys=[asignado_por])
    notificaciones = relationship("Notificacion", back_populates="documento_asignado")


# ============================================
# MÓDULO DE NOTIFICADORES
# ============================================

class Notificador(Base):
    """Personal de notificación"""
    __tablename__ = "notificadores"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    apellidos = Column(String(255), nullable=False)
    credencial = Column(String(50), unique=True, index=True)
    foto_url = Column(String(500))
    telefono = Column(String(15))
    email = Column(String(255))
    estatus = Column(String(50), default="activo")  # activo, inactivo, suspendido
    fecha_registro = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    zonas = relationship("ZonaNotificador", back_populates="notificador", cascade="all, delete-orphan")
    notificaciones = relationship("Notificacion", back_populates="notificador")
    documentos_asignados = relationship("DocumentoAsignado", back_populates="notificador")


class ZonaNotificador(Base):
    """Zonas geográficas asignadas a notificadores"""
    __tablename__ = "zonas_notificadores"

    id = Column(Integer, primary_key=True, index=True)
    notificador_id = Column(Integer, ForeignKey("notificadores.id", ondelete="CASCADE"), nullable=False)
    colonia = Column(String(100))
    codigo_postal = Column(String(10))
    descripcion = Column(Text)

    # Relaciones
    notificador = relationship("Notificador", back_populates="zonas")


class Notificacion(Base):
    """Registro de notificaciones realizadas"""
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, index=True)
    cuenta_id = Column(Integer, ForeignKey("cuentas.id", ondelete="RESTRICT"), nullable=False)
    documento_asignado_id = Column(Integer, ForeignKey("documentos_asignados.id", ondelete="SET NULL"))
    notificador_id = Column(Integer, ForeignKey("notificadores.id", ondelete="RESTRICT"), nullable=False)
    fecha_notificacion = Column(DateTime, index=True)
    resultado = Column(String(50))  # exitosa, domicilio_cerrado, direccion_incorrecta, rechazada, otro
    observaciones = Column(Text)
    bloqueado = Column(Boolean, default=False)
    razon_bloqueo = Column(Text)

    # Relaciones
    cuenta = relationship("Cuenta", back_populates="notificaciones")
    documento_asignado = relationship("DocumentoAsignado", back_populates="notificaciones")
    notificador = relationship("Notificador", back_populates="notificaciones")
    evidencias = relationship("EvidenciaNotificacion", back_populates="notificacion", cascade="all, delete-orphan")


class EvidenciaNotificacion(Base):
    """Evidencias fotográficas de las notificaciones"""
    __tablename__ = "evidencias_notificacion"

    id = Column(Integer, primary_key=True, index=True)
    notificacion_id = Column(Integer, ForeignKey("notificaciones.id", ondelete="CASCADE"), nullable=False)
    foto_url = Column(String(500), nullable=False)
    latitud = Column(DECIMAL(10, 8))  # Coordenadas GPS
    longitud = Column(DECIMAL(11, 8))  # Coordenadas GPS
    fecha_captura = Column(DateTime, server_default=func.current_timestamp())

    # Relaciones
    notificacion = relationship("Notificacion", back_populates="evidencias")


# ============================================
# ÍNDICES ADICIONALES PARA OPTIMIZACIÓN
# ============================================

# Índices compuestos para búsquedas comunes
Index('idx_cuenta_proyecto_estatus', Cuenta.proyecto_id, Cuenta.estatus)
Index('idx_cuenta_agente_estatus', Cuenta.agente_asignado_id, Cuenta.estatus)
Index('idx_pago_cuenta_fecha', Pago.cuenta_id, Pago.fecha_pago)
Index('idx_factura_proyecto_fecha', Factura.proyecto_id, Factura.fecha_emision)
Index('idx_notificacion_cuenta_fecha', Notificacion.cuenta_id, Notificacion.fecha_notificacion)
