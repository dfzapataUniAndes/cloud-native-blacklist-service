# Estrategias de Despliegue AWS Elastic Beanstalk

## Configuración Base
- **Auto Scaling Group**: Mínimo 3, Máximo 6 instancias
- **Instance Type**: t3.micro (Free Tier)
- **Load Balancer**: Application Load Balancer

## Estrategia 1: All at Once

### Configuración
```
Deployment policy: All at once
Rolling deployments: Disabled
```

### Proceso
1. Todas las instancias se actualizan simultáneamente
2. Servicio no disponible durante despliegue
3. Rollback rápido si hay errores

### Validación
- Health check: `GET /health`
- Verificar todas las instancias en Load Balancer
- Probar endpoints con Postman

### Métricas Esperadas
- **Tiempo**: 3-5 minutos
- **Instancias**: Mismas 3 instancias
- **Downtime**: Sí (2-3 minutos)

## Estrategia 2: Rolling

### Configuración
```
Deployment policy: Rolling
Batch size: 1 instance
```

### Proceso
1. Actualiza 1 instancia a la vez
2. Espera health check antes de continuar
3. Mantiene servicio disponible

### Validación
- Monitorear instancias una por una
- Verificar health checks
- Confirmar tráfico balanceado

### Métricas Esperadas
- **Tiempo**: 8-12 minutos
- **Instancias**: Mismas 3 instancias
- **Downtime**: No

## Estrategia 3: Rolling with Additional Batch

### Configuración
```
Deployment policy: Rolling with additional batch
Batch size: 2 instances
```

### Proceso
1. Crea 2 instancias adicionales
2. Actualiza en lotes de 2
3. Termina instancias antiguas

### Validación
- Verificar 5 instancias durante despliegue
- Confirmar regreso a 3 instancias
- Probar capacidad adicional

### Métricas Esperadas
- **Tiempo**: 10-15 minutos
- **Instancias**: 5 durante despliegue, 3 final
- **Downtime**: No

## Estrategia 4: Immutable

### Configuración
```
Deployment policy: Immutable
```

### Proceso
1. Crea Auto Scaling Group completamente nuevo
2. Despliega en nuevas instancias
3. Cambia tráfico cuando está listo

### Validación
- Verificar 6 instancias durante despliegue
- Confirmar cambio de tráfico
- Validar terminación de instancias antiguas

### Métricas Esperadas
- **Tiempo**: 12-18 minutos
- **Instancias**: 6 durante despliegue, 3 final
- **Downtime**: No

## Documentación Requerida por Estrategia

### Capturas Necesarias
1. Configuración de deployment policy
2. Instancias durante despliegue
3. Health checks en progreso
4. Load balancer targets
5. Logs de despliegue
6. Métricas de tiempo

### Hallazgos a Documentar
- Tiempo exacto de despliegue
- Comportamiento de instancias
- Disponibilidad del servicio
- Consumo de recursos
- Facilidad de rollback