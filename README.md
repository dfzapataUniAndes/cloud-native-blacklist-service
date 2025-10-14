# Cloud Native Blacklist Service

Microservicio Flask para administrar una lista negra de correos electrónicos mediante API REST.

## Características

- **Agregar emails** a la lista negra por aplicación
- **Consultar** si un email está bloqueado
- **Listar** todos los emails bloqueados por aplicación
- **Validación** de formato de email
- **Base de datos** PostgreSQL

## API Endpoints

### 1. Health Check
```
GET /health
```

### 2. Agregar email a lista negra
```
POST /blacklists
Content-Type: application/json

{
  "email": "usuario@ejemplo.com",
  "app_uuid": "12345678-1234-1234-1234-123456789012",
  "blocked_reason": "Spam reportado"
}
```

### 3. Consultar email específico
```
GET /blacklists/usuario@ejemplo.com?app_uuid=12345678-1234-1234-1234-123456789012
```

### 4. Listar todos los emails bloqueados
```
GET /blacklists?app_uuid=12345678-1234-1234-1234-123456789012
```

## Configuración para AWS

### Variables de Entorno (Elastic Beanstalk)
- `DATABASE_URL`: URL de conexión a RDS PostgreSQL

### Archivos de Configuración
- `.ebextensions/`: Configuraciones de Elastic Beanstalk
- `application.py`: Punto de entrada para EB
- `requirements.txt`: Dependencias Python

## Despliegue Manual en AWS

### 1. Crear RDS PostgreSQL
- Engine: PostgreSQL 14
- Instance: db.t3.micro (Free Tier)
- Database: blacklist_db

### 2. Configurar Security Groups
- RDS: Permitir puerto 5432 desde Elastic Beanstalk
- EB: Permitir HTTP/HTTPS

### 3. Desplegar en Elastic Beanstalk
1. Crear aplicación Python 3.8
2. Subir código como ZIP
3. Configurar variable DATABASE_URL
4. Desplegar

## Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar base de datos local
export DATABASE_URL="postgresql://postgres:password@localhost:5432/blacklist_db"

# Ejecutar aplicación
python app.py
```

## Estructura del Proyecto

```
cloud-native-blacklist-service/
├── app.py                 # Aplicación Flask principal
├── application.py         # Punto de entrada para EB
├── requirements.txt       # Dependencias Python
├── .env.example          # Variables de entorno ejemplo
├── .ebextensions/        # Configuraciones EB
│   ├── 01_packages.config
│   └── 02_python.config
└── README.md             # Documentación
```