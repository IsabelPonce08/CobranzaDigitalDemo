"""
Configuración de la aplicación
Sistema Integral de Cobranza Digital
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuración de la aplicación usando Pydantic Settings"""

    # Configuración del servidor
    APP_NAME: str = "Sistema Integral de Cobranza Digital"
    APP_VERSION: str = "2.0.0"
    NODE_ENV: str = "development"
    PORT: int = 3000
    HOST: str = "0.0.0.0"

    # URL base de la aplicación
    BASE_URL: str = "http://localhost:3000"

    # Configuración de MySQL
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "EmBwuv7Yv7HzD7W+*"
    DB_NAME: str = "cobranza_digital"
    DB_ECHO: bool = False  # Mostrar queries SQL en consola (desarrollo)

    # URL de conexión construida automáticamente
    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def DATABASE_URL_SYNC(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Configuración de archivos subidos
    UPLOAD_DIR: str = "uploads"
    LOGO_DIR: str = "uploads/logos"
    FOOTER_LOGO_DIR: str = "uploads/footer-logos"
    DOCUMENTOS_DIR: str = "uploads/documentos"
    COMPROBANTES_DIR: str = "uploads/comprobantes"
    EVIDENCIAS_DIR: str = "uploads/evidencias"
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_FILE_TYPES: str = "image/jpeg,image/jpg,image/png,application/pdf"
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/jpg", "image/png"]
    ALLOWED_DOCUMENT_TYPES: list = ["application/pdf", "application/xml"]
    ALLOWED_EXTENSIONS: list = [".jpg", ".jpeg", ".png", ".pdf", ".xml"]

    # Configuración de CORS
    CORS_ORIGINS: list = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]

    # Configuración de paginación
    DEFAULT_PAGE: int = 1
    DEFAULT_LIMIT: int = 10
    MAX_LIMIT: int = 100

    # Configuración de seguridad
    JWT_SECRET: str = "tu-secreto-super-seguro-cambiame-en-produccion"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24 horas

    # Configuración de hashing de contraseñas
    PWD_CONTEXT_SCHEMES: list = ["bcrypt"]
    PWD_CONTEXT_DEPRECATED: str = "auto"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Instancia global de configuración
settings = Settings()
