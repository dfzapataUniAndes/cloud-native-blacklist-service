# Guía de Despliegue Manual en AWS

## Paso 1: Crear Base de Datos RDS PostgreSQL

1. **Acceder a RDS Console**
   - Ir a AWS Console > RDS > Create database

2. **Configuración de Base de Datos**
   - Engine: PostgreSQL
   - Version: 14.9
   - Template: Free tier
   - DB instance identifier: `blacklist-db`
   - Master username: `postgres`
   - Master password: `[tu-password-seguro]`

3. **Configuración de Instancia**
   - DB instance class: db.t3.micro
   - Storage: 20 GB gp2
   - Enable storage autoscaling: No

4. **Conectividad**
   - VPC: Default VPC
   - Subnet group: default
   - Public access: Yes (para pruebas académicas)
   - VPC security group: Crear nuevo `blacklist-db-sg`

5. **Configuración Adicional**
   - Initial database name: `blacklist_db`
   - Backup retention: 1 day
   - Monitoring: Deshabilitado

## Paso 2: Configurar Security Groups

### Security Group para RDS
- **Nombre**: `blacklist-db-sg`
- **Inbound Rules**:
  - Type: PostgreSQL
  - Port: 5432
  - Source: Security Group de Elastic Beanstalk

### Security Group para Elastic Beanstalk
- **Nombre**: `blacklist-eb-sg`
- **Inbound Rules**:
  - Type: HTTP, Port: 80, Source: 0.0.0.0/0
  - Type: HTTPS, Port: 443, Source: 0.0.0.0/0

## Paso 3: Preparar Código para Despliegue

1. **Crear archivo ZIP**
   ```bash
   # Incluir todos los archivos excepto .git, __pycache__, etc.
   zip -r blacklist-service.zip . -x "*.git*" "*__pycache__*" "*.pyc"
   ```

2. **Archivos requeridos en ZIP**:
   - `app.py`
   - `application.py`
   - `requirements.txt`
   - `.ebextensions/`

## Paso 4: Crear Aplicación Elastic Beanstalk

1. **Acceder a EB Console**
   - AWS Console > Elastic Beanstalk > Create application

2. **Configuración de Aplicación**
   - Application name: `cloud-native-blacklist-service`
   - Platform: Python
   - Platform version: Python 3.8 running on 64bit Amazon Linux 2
   - Application code: Upload your code
   - Source code origin: Local file (subir ZIP)

3. **Configurar Presets**
   - Configuration presets: Single instance (free tier eligible)

## Paso 5: Configurar Variables de Entorno

1. **En EB Console**
   - Configuration > Software > Environment properties

2. **Agregar Variables**:
   ```
   DATABASE_URL = postgresql://postgres:[password]@[rds-endpoint]:5432/blacklist_db
   FLASK_ENV = production
   ```

3. **Obtener RDS Endpoint**
   - RDS Console > Databases > blacklist-db > Connectivity & security

## Paso 6: Desplegar y Verificar

1. **Deploy**
   - Click "Create application"
   - Esperar 5-10 minutos

2. **Verificar Health**
   - URL: `http://[eb-url]/health`
   - Debe retornar: `{"status": "healthy", "service": "blacklist-service"}`

3. **Probar API**
   - Usar `test_api.py` cambiando BASE_URL por la URL de EB

## Paso 7: Documentar Despliegue

### Capturas Requeridas
1. RDS Database creada y disponible
2. Elastic Beanstalk application desplegada
3. Security Groups configurados
4. Variables de entorno configuradas
5. Health check exitoso
6. Prueba de API funcionando

### Tiempos Estimados
- Crear RDS: 10-15 minutos
- Configurar Security Groups: 5 minutos
- Crear EB Application: 8-12 minutos
- Configurar variables: 2 minutos
- **Total**: ~30-35 minutos

### Estrategia de Despliegue
- **Tipo**: Blue/Green manual
- **Rollback**: Mantener versión anterior en S3
- **Monitoreo**: CloudWatch logs habilitados
- **Health checks**: Endpoint `/health`

## Troubleshooting

### Error de Conexión a Base de Datos
- Verificar Security Groups
- Confirmar DATABASE_URL correcta
- Revisar logs en EB Console

### Error 502 Bad Gateway
- Revisar logs de aplicación
- Verificar que `application.py` existe
- Confirmar dependencias en `requirements.txt`