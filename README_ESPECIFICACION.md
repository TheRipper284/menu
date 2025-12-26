# 📋 ESPECIFICACIÓN COMPLETA DEL SISTEMA
## Sistema de Gestión de Pedidos para Restaurante de Pizza

---

## 📚 DOCUMENTACIÓN DISPONIBLE

Este proyecto incluye la documentación completa para desarrollar el sistema desde cero. A continuación encontrarás todos los documentos necesarios:

### 1. 📄 [ESPECIFICACION_REQUISITOS.md](./ESPECIFICACION_REQUISITOS.md)
**Documento principal de requisitos**

Este es el documento que debes entregar como "cliente" al desarrollador. Contiene:
- ✅ Descripción completa del proyecto
- ✅ Objetivos y alcance
- ✅ **Requisitos funcionales detallados** (RF-001 a RF-031)
- ✅ **Modelo de base de datos completo** con diagramas
- ✅ Requisitos no funcionales
- ✅ Tecnologías requeridas
- ✅ Estructura del proyecto
- ✅ Casos de uso principales
- ✅ Estados y transiciones
- ✅ Criterios de aceptación
- ✅ Entregables esperados

**📌 Uso**: Entregar este documento al desarrollador como especificación inicial del proyecto.

---

### 2. 🗄️ [SCHEMA_DATABASE.sql](./SCHEMA_DATABASE.sql)
**Esquema completo de base de datos**

Script SQL listo para ejecutar que incluye:
- ✅ Creación de todas las tablas
- ✅ Relaciones y foreign keys
- ✅ Índices para optimización
- ✅ Constraints y validaciones
- ✅ Datos iniciales (seed)
- ✅ Vistas útiles
- ✅ Comentarios y documentación

**📌 Uso**: Ejecutar este script para crear la base de datos desde cero.

**Compatible con**: SQLite (desarrollo), PostgreSQL (producción), MySQL

---

### 3. 🔧 [INSTRUCCIONES_INSTALACION.md](./INSTRUCCIONES_INSTALACION.md)
**Guía paso a paso de instalación**

Instrucciones detalladas para:
- ✅ Instalación de dependencias
- ✅ Configuración del entorno
- ✅ Creación de base de datos
- ✅ Carga de datos iniciales
- ✅ Configuración para producción
- ✅ Solución de problemas comunes
- ✅ Checklist de instalación

**📌 Uso**: Seguir estas instrucciones para instalar y configurar el sistema.

---

### 4. 🔄 [DIAGRAMA_FLUJO.md](./DIAGRAMA_FLUJO.md)
**Diagramas de flujo del sistema**

Diagramas en formato Mermaid que muestran:
- ✅ Flujo general del sistema
- ✅ Flujo del cliente (pedidos)
- ✅ Flujo del mesero
- ✅ Flujo de cocina
- ✅ Flujo de administración
- ✅ Estados y transiciones
- ✅ Integración con Socket.IO

**📌 Uso**: Referencia visual para entender el flujo del sistema.

**Visualización**: Los diagramas se pueden ver en:
- GitHub (renderizado automático)
- VS Code con extensión Mermaid
- [mermaid.live](https://mermaid.live)

---

## 🎯 CÓMO USAR ESTA DOCUMENTACIÓN

### Si eres el CLIENTE (solicitando el desarrollo):

1. **Revisa** `ESPECIFICACION_REQUISITOS.md`
   - Asegúrate de que todos los requisitos sean correctos
   - Agrega o modifica requisitos según tus necesidades
   - Aprobar el documento antes de entregarlo

2. **Entrega** `ESPECIFICACION_REQUISITOS.md` al desarrollador
   - Este es tu documento de requisitos oficial
   - Incluye también `SCHEMA_DATABASE.sql` como referencia

3. **Durante el desarrollo**, usa `DIAGRAMA_FLUJO.md` para:
   - Verificar que el flujo implementado sea correcto
   - Explicar el sistema a nuevos usuarios
   - Documentar cambios futuros

### Si eres el DESARROLLADOR (recibiendo el proyecto):

1. **Lee completamente** `ESPECIFICACION_REQUISITOS.md`
   - Entiende todos los requisitos funcionales
   - Revisa el modelo de base de datos
   - Identifica las tecnologías a usar

2. **Sigue** `INSTRUCCIONES_INSTALACION.md`
   - Configura el entorno de desarrollo
   - Crea la base de datos usando `SCHEMA_DATABASE.sql`
   - Verifica que todo funcione

3. **Usa** `DIAGRAMA_FLUJO.md` como referencia
   - Implementa los flujos según los diagramas
   - Verifica que las transiciones de estado sean correctas

4. **Desarrolla** siguiendo la estructura del proyecto especificada

---

## 📊 RESUMEN DEL SISTEMA

### Módulos Principales

1. **Módulo Cliente** (`/`)
   - Pedidos autónomos desde tablets
   - Selección de productos con personalización
   - Pantalla de espera con actualización en tiempo real
   - Cierre de cuenta

2. **Módulo Mesero** (`/mesero`)
   - Dashboard visual de mesas
   - Asignación de mesas
   - Gestión de pedidos por mesa

3. **Módulo Cocina** (`/cocina`)
   - Dashboard tipo Kanban
   - Visualización de pedidos pendientes
   - Marcar pedidos como listos

4. **Módulo Administración** (`/admin`)
   - Gestión completa del sistema
   - CRUD de productos, mesas, usuarios
   - Aplicación de descuentos
   - División de cuentas
   - Reportes de ventas
   - Gestión de inventario y promociones

5. **Módulo Autenticación** (`/auth`)
   - Login/Logout
   - Control de acceso por roles

### Base de Datos

**Tablas principales**:
- `usuarios` - Usuarios del sistema
- `categorias` - Categorías de productos
- `tamanos` - Tamaños disponibles
- `productos` - Productos del menú
- `producto_precios` - Precios por tamaño
- `mesas` - Mesas del restaurante
- `pedidos` - Pedidos completos
- `pedido_detalles` - Items de cada pedido
- `promociones_2x1` - Promociones 2x1
- `promociones_combinadas` - Promociones combinadas
- `insumos` - Control de inventario
- `recetas` - Recetas de productos
- `logs` - Auditoría

### Tecnologías

- **Backend**: Flask (Python)
- **Base de Datos**: SQLite (dev) / PostgreSQL (prod)
- **ORM**: SQLAlchemy
- **Migraciones**: Flask-Migrate (Alembic)
- **WebSockets**: Flask-SocketIO
- **Autenticación**: Flask-Login, Flask-Bcrypt
- **Frontend**: Jinja2, JavaScript, CSS

---

## ✅ CHECKLIST DE DESARROLLO

### Fase 1: Configuración Inicial
- [ ] Leer especificación completa
- [ ] Configurar entorno de desarrollo
- [ ] Crear estructura del proyecto
- [ ] Instalar dependencias
- [ ] Crear base de datos
- [ ] Cargar datos iniciales

### Fase 2: Modelos y Base de Datos
- [ ] Implementar todos los modelos
- [ ] Crear relaciones entre modelos
- [ ] Configurar migraciones
- [ ] Probar CRUD básico

### Fase 3: Autenticación
- [ ] Implementar login/logout
- [ ] Sistema de roles
- [ ] Control de acceso
- [ ] Decoradores de permisos

### Fase 4: Módulo Cliente
- [ ] Landing page
- [ ] Flujo de selección de productos
- [ ] Resumen y confirmación
- [ ] Pantalla de espera
- [ ] Cierre de cuenta

### Fase 5: Módulo Mesero
- [ ] Dashboard de mesas
- [ ] Asignación de mesas
- [ ] Vista de pedidos

### Fase 6: Módulo Cocina
- [ ] Dashboard tipo Kanban
- [ ] Visualización de pedidos
- [ ] Marcar como listo

### Fase 7: Módulo Admin
- [ ] Dashboard administrativo
- [ ] CRUD de productos
- [ ] CRUD de mesas
- [ ] Gestión de pedidos
- [ ] Aplicación de descuentos
- [ ] División de cuentas
- [ ] Gestión de inventario
- [ ] Gestión de promociones
- [ ] Reportes

### Fase 8: Tiempo Real
- [ ] Configurar Socket.IO
- [ ] Notificaciones de cambios de estado
- [ ] Actualización automática de interfaces

### Fase 9: Testing y Ajustes
- [ ] Probar todos los flujos
- [ ] Verificar validaciones
- [ ] Probar en diferentes dispositivos
- [ ] Optimizar rendimiento

### Fase 10: Documentación y Entrega
- [ ] Documentar código
- [ ] Crear manual de usuario
- [ ] Preparar para producción
- [ ] Entregar sistema completo

---

## 🔗 ESTRUCTURA DE ARCHIVOS

```
pizza_system/
├── ESPECIFICACION_REQUISITOS.md    ← Documento principal de requisitos
├── SCHEMA_DATABASE.sql              ← Esquema de base de datos
├── INSTRUCCIONES_INSTALACION.md     ← Guía de instalación
├── DIAGRAMA_FLUJO.md                ← Diagramas de flujo
├── README_ESPECIFICACION.md         ← Este archivo (índice)
│
├── app/                              ← Código de la aplicación
│   ├── models/                       ← Modelos de base de datos
│   ├── routes/                       ← Rutas/Blueprints
│   ├── templates/                    ← Plantillas HTML
│   └── static/                       ← Archivos estáticos
│
├── migrations/                       ← Migraciones de Alembic
├── requirements.txt                  ← Dependencias
├── .env                              ← Variables de entorno
└── run.py                            ← Punto de entrada
```

---

## 📞 INFORMACIÓN ADICIONAL

### Versión del Documento
- **Versión**: 1.0
- **Fecha**: 2024
- **Estado**: Completo y listo para desarrollo

### Notas Importantes

1. **Base de Datos**: El esquema está optimizado para SQLite en desarrollo, pero es compatible con PostgreSQL para producción.

2. **Seguridad**: 
   - Las contraseñas deben ser hasheadas con bcrypt
   - Usar HTTPS en producción
   - Validar todos los inputs

3. **Rendimiento**:
   - Los índices están definidos en el esquema
   - Considerar caché para productos frecuentes
   - Optimizar queries con `joinedload` cuando sea necesario

4. **Escalabilidad**:
   - La estructura permite agregar más funcionalidades
   - Considerar separar en microservicios si crece mucho

---

## 🎓 RECURSOS ADICIONALES

### Documentación de Tecnologías
- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Flask-SocketIO Documentation](https://flask-socketio.readthedocs.io/)
- [Flask-Login Documentation](https://flask-login.readthedocs.io/)

### Herramientas Útiles
- [Mermaid Live Editor](https://mermaid.live) - Para ver/editar diagramas
- [Postman](https://www.postman.com/) - Para probar APIs
- [DB Browser for SQLite](https://sqlitebrowser.org/) - Para ver base de datos

---

## ✨ CONCLUSIÓN

Esta documentación proporciona todo lo necesario para desarrollar el sistema completo desde cero. El desarrollador tiene:
- ✅ Especificación detallada de requisitos
- ✅ Esquema completo de base de datos
- ✅ Instrucciones de instalación
- ✅ Diagramas de flujo como referencia

**¡Todo listo para comenzar el desarrollo!** 🚀

---

**¿Preguntas o dudas?** Revisa la documentación específica de cada módulo o consulta con el equipo de desarrollo.



