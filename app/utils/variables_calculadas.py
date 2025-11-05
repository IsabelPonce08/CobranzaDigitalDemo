"""
Utilidad para calcular variables compuestas/derivadas
Sistema Integral de Cobranza Digital

Permite crear variables calculadas a partir de otras variables o datos de BD
"""

from typing import Dict, Any
from datetime import datetime
import locale


class VariablesCalculadas:
    """Clase para calcular variables compuestas automáticamente"""

    @staticmethod
    def calcular_desde_cuenta(cuenta_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcular variables derivadas desde los datos de una cuenta

        Args:
            cuenta_data: Diccionario con datos de la cuenta de la base de datos

        Returns:
            Dict con variables calculadas listas para la plantilla
        """
        variables = {}

        # ==== NOMBRE COMPLETO DEL CONTRIBUYENTE ====
        # Combina nombre + apellido_paterno + apellido_materno
        if 'contribuyente_nombre' in cuenta_data:
            nombre = cuenta_data.get('contribuyente_nombre', '').strip()
            apellido_paterno = cuenta_data.get('contribuyente_apellido_paterno', '').strip()
            apellido_materno = cuenta_data.get('contribuyente_apellido_materno', '').strip()

            nombre_completo = f"{nombre} {apellido_paterno} {apellido_materno}".strip()
            variables['NOMBRE_CONTRIBUYENTE'] = nombre_completo

            # También por separado
            variables['NOMBRE'] = nombre
            variables['APELLIDO_PATERNO'] = apellido_paterno
            variables['APELLIDO_MATERNO'] = apellido_materno

        # ==== DIRECCIÓN COMPLETA ====
        # Combina calle + número + colonia + cp + ciudad
        if 'direccion_calle' in cuenta_data:
            calle = cuenta_data.get('direccion_calle', '')
            numero = cuenta_data.get('direccion_numero', '')
            colonia = cuenta_data.get('direccion_colonia', '')
            cp = cuenta_data.get('direccion_cp', '')
            ciudad = cuenta_data.get('direccion_ciudad', '')
            estado = cuenta_data.get('direccion_estado', '')

            direccion_partes = []
            if calle:
                direccion_partes.append(f"Calle {calle}")
            if numero:
                direccion_partes.append(f"No. {numero}")
            if colonia:
                direccion_partes.append(f"Col. {colonia}")
            if cp:
                direccion_partes.append(f"C.P. {cp}")
            if ciudad:
                direccion_partes.append(ciudad)
            if estado:
                direccion_partes.append(estado)

            variables['DIRECCION_CONTRIBUYENTE'] = ", ".join(direccion_partes)

        # ==== MONTOS FORMATEADOS ====
        if 'monto_original' in cuenta_data:
            variables['MONTO_ORIGINAL'] = VariablesCalculadas.formatear_moneda(
                cuenta_data.get('monto_original', 0)
            )

        if 'monto_actualizado' in cuenta_data:
            variables['MONTO_ACTUALIZADO'] = VariablesCalculadas.formatear_moneda(
                cuenta_data.get('monto_actualizado', 0)
            )

        if 'monto_pendiente' in cuenta_data:
            variables['MONTO_PENDIENTE'] = VariablesCalculadas.formatear_moneda(
                cuenta_data.get('monto_pendiente', 0)
            )

        # ==== FECHAS FORMATEADAS ====
        if 'fecha_vencimiento' in cuenta_data:
            variables['FECHA_VENCIMIENTO'] = VariablesCalculadas.formatear_fecha(
                cuenta_data.get('fecha_vencimiento')
            )

        # ==== OTRAS VARIABLES DIRECTAS ====
        variables['FOLIO'] = cuenta_data.get('folio', '')
        variables['RFC_CONTRIBUYENTE'] = cuenta_data.get('contribuyente_rfc', '')
        variables['TIPO_ADEUDO'] = cuenta_data.get('tipo_adeudo', '')

        return variables

    @staticmethod
    def calcular_desde_proyecto(proyecto_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcular variables derivadas desde los datos de un proyecto

        Args:
            proyecto_data: Diccionario con datos del proyecto

        Returns:
            Dict con variables calculadas
        """
        variables = {}

        # ==== NOMBRE DEL MUNICIPIO ====
        if 'nombre' in proyecto_data:
            variables['NOMBRE_MUNICIPIO'] = proyecto_data.get('nombre', '')

        # ==== DIRECTOR RESPONSABLE ====
        if 'director_responsable' in proyecto_data:
            variables['DIRECTOR_RESPONSABLE'] = proyecto_data.get('director_responsable', '')

        # ==== RFC Y RAZÓN SOCIAL ====
        variables['RFC_MUNICIPIO'] = proyecto_data.get('rfc', '')
        variables['RAZON_SOCIAL'] = proyecto_data.get('razon_social', '')

        # ==== UBICACIÓN ====
        municipio = proyecto_data.get('municipio', '')
        estado = proyecto_data.get('estado', '')

        if municipio and estado:
            variables['LUGAR_EXPEDICION'] = f"{municipio}, {estado}"
        elif estado:
            variables['LUGAR_EXPEDICION'] = estado
        else:
            variables['LUGAR_EXPEDICION'] = municipio

        variables['ESTADO'] = estado
        variables['MUNICIPIO'] = municipio

        return variables

    @staticmethod
    def calcular_desde_agente(agente_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcular variables derivadas desde los datos de un agente

        Args:
            agente_data: Diccionario con datos del agente

        Returns:
            Dict con variables calculadas
        """
        variables = {}

        # ==== NOMBRE COMPLETO DEL AGENTE ====
        if 'nombre' in agente_data and 'apellidos' in agente_data:
            nombre = agente_data.get('nombre', '').strip()
            apellidos = agente_data.get('apellidos', '').strip()
            variables['NOMBRE_AGENTE'] = f"{nombre} {apellidos}".strip()

        # ==== CREDENCIAL Y OFICIO ====
        variables['CREDENCIAL_AGENTE'] = agente_data.get('credencial', '')
        variables['OFICIO_AGENTE'] = agente_data.get('oficio', '')

        return variables

    @staticmethod
    def calcular_fechas_sistema() -> Dict[str, Any]:
        """
        Calcular variables de fechas del sistema

        Returns:
            Dict con fechas formateadas
        """
        variables = {}

        hoy = datetime.now()

        # Fecha actual en formato largo
        variables['FECHA_ACTUAL'] = VariablesCalculadas.formatear_fecha(hoy)

        # Fecha actual en formato corto
        variables['FECHA_ACTUAL_CORTA'] = hoy.strftime("%d/%m/%Y")

        # Año actual
        variables['ANIO_ACTUAL'] = str(hoy.year)

        # Mes y año
        try:
            locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
        except:
            try:
                locale.setlocale(locale.LC_TIME, 'Spanish_Spain.1252')
            except:
                pass

        variables['MES_ANIO'] = hoy.strftime("%B de %Y").capitalize()

        return variables

    @staticmethod
    def formatear_moneda(monto: float) -> str:
        """
        Formatear un monto como moneda mexicana

        Args:
            monto: Monto numérico

        Returns:
            String formateado como $1,234.56
        """
        try:
            monto_float = float(monto)
            return f"${monto_float:,.2f}"
        except (ValueError, TypeError):
            return "$0.00"

    @staticmethod
    def formatear_fecha(fecha) -> str:
        """
        Formatear una fecha en formato largo español

        Args:
            fecha: datetime, date o string

        Returns:
            String formateado como "15 de enero de 2025"
        """
        if not fecha:
            return ""

        try:
            # Si es string, intentar convertir
            if isinstance(fecha, str):
                from dateutil import parser
                fecha = parser.parse(fecha)

            # Configurar locale español
            try:
                locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
            except:
                try:
                    locale.setlocale(locale.LC_TIME, 'Spanish_Spain.1252')
                except:
                    pass

            # Formato: "15 de enero de 2025"
            return fecha.strftime("%d de %B de %Y")

        except Exception:
            return str(fecha)

    @staticmethod
    def combinar_todas(
        cuenta_data: Dict[str, Any] = None,
        proyecto_data: Dict[str, Any] = None,
        agente_data: Dict[str, Any] = None,
        variables_extra: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Combinar todas las variables calculadas de diferentes fuentes

        Args:
            cuenta_data: Datos de la cuenta
            proyecto_data: Datos del proyecto
            agente_data: Datos del agente
            variables_extra: Variables adicionales personalizadas

        Returns:
            Dict con todas las variables combinadas
        """
        variables = {}

        # Calcular desde cada fuente
        if cuenta_data:
            variables.update(VariablesCalculadas.calcular_desde_cuenta(cuenta_data))

        if proyecto_data:
            variables.update(VariablesCalculadas.calcular_desde_proyecto(proyecto_data))

        if agente_data:
            variables.update(VariablesCalculadas.calcular_desde_agente(agente_data))

        # Agregar fechas del sistema
        variables.update(VariablesCalculadas.calcular_fechas_sistema())

        # Agregar variables extra (sobrescribe si hay duplicados)
        if variables_extra:
            variables.update(variables_extra)

        return variables


# ==== FUNCIONES DE UTILIDAD ====

def preparar_variables_para_documento(
    cuenta_id: int = None,
    proyecto_id: int = None,
    agente_id: int = None,
    variables_personalizadas: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Función helper para preparar todas las variables para un documento

    Esta función se llamará desde el endpoint de generación de documentos
    para obtener automáticamente todas las variables necesarias

    Args:
        cuenta_id: ID de la cuenta
        proyecto_id: ID del proyecto
        agente_id: ID del agente
        variables_personalizadas: Variables adicionales del usuario

    Returns:
        Dict con todas las variables listas para la plantilla
    """
    # TODO: Aquí se harían las queries a la BD para obtener los datos
    # Por ahora retorna variables de ejemplo

    cuenta_data = {
        'contribuyente_nombre': 'Juan',
        'contribuyente_apellido_paterno': 'Pérez',
        'contribuyente_apellido_materno': 'García',
        'folio': '2024-001234',
        'monto_pendiente': 15000.50,
        'tipo_adeudo': 'Impuesto Predial'
    }

    proyecto_data = {
        'nombre': 'H. Ayuntamiento de Guadalajara',
        'municipio': 'Guadalajara',
        'estado': 'Jalisco',
        'director_responsable': 'Lic. María González López'
    }

    return VariablesCalculadas.combinar_todas(
        cuenta_data=cuenta_data,
        proyecto_data=proyecto_data,
        variables_extra=variables_personalizadas
    )
