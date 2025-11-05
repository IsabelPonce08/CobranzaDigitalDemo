# 🏛️ Cobranza Digital - BackEnd

API REST profesional para la gestión de proyectos municipales con FastAPI y MySQL.

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.9+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-teal)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

## 📋 Descripción

Sistema completo de gestión de proyectos municipales con soporte para:
- ✅ CRUD completo de proyectos
- 📊 Sistema de logging y monitoreo
- 🔍 Validación de datos (RFC, códigos INEGI)
- 🗄️ Base de datos MySQL con SQLAlchemy
- 📝 Documentación automática con Swagger
- 🚀 API REST con FastAPI

## 🚀 Inicio Rápido

### Requisitos Previos
- Python 3.9 o superior
- MySQL 8.0 o superior
- pip (gestor de paquetes de Python)

### 1. Clonar el Repositorio
```bash
git clone https://github.com/GerryEspinoza126/Cobranza-Digital-BackEnd.git
cd Cobranza-Digital-BackEnd
```

### 2. Crear Entorno Virtual
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar Base de Datos

**Crear base de datos en MySQL:**
```sql
CREATE DATABASE cobranza_digital CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

**Configurar variables de entorno:**

Copiar `.env.example` a `.env` y configurar:
```env
# Base de datos
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=cobranza_digital

# Servidor
PORT=3000
NODE_ENV=development
```

### 5. Iniciar el Servidor
```bash
python main.py
```

El servidor estará disponible en:
- **API**: http://localhost:3000
- **Documentación**: http://localhost:3000/docs
- **Health Check**: http://localhost:3000/health

## 📚 Documentación de la API

### Endpoints Principales

#### **GET** `/api/proyectos/`
Obtener lista de proyectos con paginación y filtros.

**Query Parameters:**
- `page` - Número de página (default: 1)
- `limit` - Resultados por página (default: 10)
- `search` - Búsqueda por texto
- `estado` - Filtrar por estado
- `municipio` - Filtrar por municipio

**Respuesta:**
```json
[
  {
    "id": 1,
    "nombre": "Proyecto Municipal",
    "rfc": "PMU010101ABC",
    "razon_social": "Proyecto Municipal S.A.",
    "director_responsable": "Ing. Juan Pérez",
    "municipio": "Guadalajara",
    "estado": "Jalisco",
    "codigo_inegi": "14039",
    "activo": true,
    "fecha_creacion": "2025-10-14T12:00:00",
    "fecha_actualizacion": "2025-10-14T12:00:00"
  }
]
```

#### **POST** `/api/proyectos/`
Crear nuevo proyecto.

**Body:**
```json
{
  "nombre": "Nombre del Proyecto",
  "descripcion": "Descripción detallada",
  "rfc": "RFC010101ABC",
  "razon_social": "Razón Social S.A.",
  "director_responsable": "Nombre del Director",
  "municipio": "Municipio",
  "estado": "Estado",
  "codigo_inegi": "12345"
}
```

#### **GET** `/api/proyectos/{id}`
Obtener proyecto por ID.

#### **PUT** `/api/proyectos/{id}`
Actualizar proyecto existente.

#### **DELETE** `/api/proyectos/{id}`
Eliminar proyecto (soft delete).

## 🏗️ Estructura del Proyecto

```
Cobranza-Digital-BackEnd/
├── app/
│   ├── config/
│   │   ├── config.py          # Configuración de la aplicación
│   │   └── database.py        # Conexión a MySQL
│   ├── controllers/
│   │   └── proyecto_controller.py  # Lógica de negocio
│   ├── middlewares/
│   │   ├── logging_middleware.py   # Middleware de logging
│   │   └── upload_middleware.py    # Subida de archivos
│   ├── models/
│   │   └── models.py          # Modelos SQLAlchemy
│   ├── routes/
│   │   └── proyecto_routes.py # Rutas de la API
│   ├── schemas/
│   │   └── proyecto_schema.py # Esquemas Pydantic
│   └── utils/
│       ├── monitoring_logger.py    # Sistema de logging
│       └── response_util.py   # Utilidades de respuesta
├── logs/
│   ├── api_requests.log       # Logs de peticiones HTTP
│   ├── errors.log             # Logs de errores
│   ├── audit.log              # Logs de auditoría
│   └── system_monitor.log     # Logs del sistema
├── uploads/                   # Archivos subidos
├── main.py                    # Punto de entrada
├── requirements.txt           # Dependencias
├── .env.example              # Ejemplo de configuración
└── README.md                 # Este archivo
```

## 📊 Sistema de Logging

El sistema incluye logging automático con 4 tipos de logs:

### 1. **api_requests.log**
Registro de todas las peticiones HTTP:
```json
{
  "method": "POST",
  "path": "/api/proyectos/",
  "status_code": 201,
  "response_time_ms": 45.23,
  "timestamp": "2025-10-14T12:00:00",
  "ip": "127.0.0.1"
}
```

### 2. **errors.log**
Registro de errores y excepciones:
```json
{
  "error_type": "ValidationError",
  "message": "RFC inválido",
  "timestamp": "2025-10-14T12:00:00",
  "context": {...}
}
```

### 3. **audit.log**
Auditoría de operaciones importantes:
```json
{
  "action": "CREATE",
  "resource": "proyecto",
  "resource_id": "123",
  "timestamp": "2025-10-14T12:00:00",
  "details": {...}
}
```

### 4. **system_monitor.log**
Eventos del sistema:
```json
{
  "event_type": "STARTUP",
  "message": "Sistema iniciado",
  "timestamp": "2025-10-14T12:00:00"
}
```

**Ver logs en tiempo real:**
```bash
# Windows
Get-Content logs\api_requests.log -Wait -Tail 50

# Linux/Mac
tail -f logs/api_requests.log
```

## 🔧 Configuración

### Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `DB_HOST` | Host de MySQL | localhost |
| `DB_PORT` | Puerto de MySQL | 3306 |
| `DB_USER` | Usuario de MySQL | root |
| `DB_PASSWORD` | Contraseña de MySQL | (vacío) |
| `DB_NAME` | Nombre de la base de datos | cobranza_digital |
| `PORT` | Puerto del servidor | 3000 |
| `NODE_ENV` | Entorno de ejecución | development |

### Configuración de MySQL

**Crear usuario (opcional):**
```sql
CREATE USER 'cobranza_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON cobranza_digital.* TO 'cobranza_user'@'localhost';
FLUSH PRIVILEGES;
```

## 🧪 Pruebas

### Probar la API con curl

**Health Check:**
```bash
curl http://localhost:3000/health
```

**Listar proyectos:**
```bash
curl http://localhost:3000/api/proyectos/
```

**Crear proyecto:**
```bash
curl -X POST http://localhost:3000/api/proyectos/ \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Proyecto Test",
    "descripcion": "Descripción de prueba",
    "rfc": "TST010101ABC",
    "razon_social": "Test S.A.",
    "director_responsable": "Director Test",
    "municipio": "Ciudad",
    "estado": "Estado",
    "codigo_inegi": "12345"
  }'
```

### Usar Swagger UI

Visita http://localhost:3000/docs para probar la API de forma interactiva.

## 📦 Dependencias Principales

- **FastAPI** - Framework web moderno y rápido
- **SQLAlchemy** - ORM para Python
- **Pydantic** - Validación de datos
- **aiomysql** - Driver MySQL asíncrono
- **python-dotenv** - Gestión de variables de entorno
- **uvicorn** - Servidor ASGI

## 🔐 Validaciones

### RFC
- Formato válido de RFC mexicano
- 12 caracteres (personas morales)
- 13 caracteres (personas físicas)

### Código INEGI
- Formato numérico
- Longitud válida según catálogo

### Campos Requeridos
- `nombre` - Nombre del proyecto
- `rfc` - RFC del proyecto
- `razon_social` - Razón social
- `director_responsable` - Nombre del director

## 🚀 Deployment

### Producción con Gunicorn

```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3000
```

### Docker (Opcional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 3000
CMD ["python", "main.py"]
```

## 📝 Notas Importantes

1. **Seguridad**: Cambia el `JWT_SECRET` en producción
2. **CORS**: Ajusta `CORS_ORIGINS` según tus necesidades
3. **Logs**: Los logs se rotan automáticamente
4. **Backups**: Realiza backups regulares de la base de datos

## 🤝 Contribución

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👥 Autores

- **Equipo de Desarrollo** - Desarrollo inicial

## 🙏 Agradecimientos

- FastAPI por el excelente framework
- SQLAlchemy por el ORM robusto
- Comunidad de Python por el soporte

---

**⭐ Si este proyecto te fue útil, considera darle una estrella en GitHub**

Para más información, consulta la [documentación completa](http://localhost:3000/docs) o abre un issue.
