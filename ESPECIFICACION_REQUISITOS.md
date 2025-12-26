# ESPECIFICACIÓN DE REQUISITOS DEL SISTEMA
## Sistema de Gestión de Pedidos para Restaurante de Pizza

---

## 1. INFORMACIÓN GENERAL DEL PROYECTO

### 1.1 Descripción del Proyecto
Se requiere el desarrollo de un sistema web completo para la gestión de pedidos de un restaurante de pizza. El sistema debe permitir a los clientes realizar pedidos de forma autónoma mediante tablets/dispositivos, mientras que el personal del restaurante (meseros, cocina, administradores) gestiona los pedidos desde sus respectivos módulos.

### 1.2 Objetivos del Sistema
- **Automatizar el proceso de pedidos** desde la selección hasta el pago
- **Mejorar la experiencia del cliente** con interfaz intuitiva y actualizaciones en tiempo real
- **Optimizar la gestión operativa** del restaurante con dashboards especializados
- **Control de inventario** en tiempo real
- **Gestión de promociones** y descuentos
- **Reportes de ventas** para toma de decisiones

### 1.3 Alcance del Proyecto
El sistema incluirá:
- ✅ Módulo de cliente (pedidos autónomos)
- ✅ Módulo de mesero (gestión de mesas)
- ✅ Módulo de cocina (preparación de pedidos)
- ✅ Módulo de administración (gestión completa)
- ✅ Sistema de autenticación y roles
- ✅ Base de datos relacional
- ✅ Actualizaciones en tiempo real (WebSockets)
- ✅ Generación de códigos QR para mesas

---

## 2. REQUISITOS FUNCIONALES

### 2.1 Módulo de Cliente

#### RF-001: Página de Bienvenida
- **Descripción**: El cliente debe poder seleccionar el tipo de pedido al iniciar
- **Tipos de pedido**:
  - **MESA**: Pedido para consumir en el restaurante (requiere número de mesa)
  - **LLEVAR**: Pedido para llevar (requiere nombre del cliente)
  - **MIXTO**: Combinación de ambos
- **Validación**: Verificar si existe un pedido abierto para la mesa (continuar cuenta) o crear uno nuevo

#### RF-002: Selección de Tamaño
- **Descripción**: El cliente debe seleccionar el tamaño de la pizza antes de continuar
- **Tamaños disponibles**: Individual, Chica, Mediana, Grande, Familiar, H4
- **Flujo**: Después de seleccionar tamaño, redirigir a selección de especialidad

#### RF-003: Selección de Especialidad/Pizza
- **Descripción**: Mostrar todas las pizzas disponibles con imágenes y descripciones
- **Características**:
  - Mostrar ingredientes de cada pizza
  - Mostrar precios según el tamaño seleccionado
  - Opción de orilla rellena (con costo adicional según tamaño)
  - Campo de notas especiales (máximo 200 caracteres)
- **Precios de orilla rellena**:
  - Individual: $15
  - Chica: $20
  - Mediana: $25
  - Grande: $30
  - Familiar: $35
  - H4: $50

#### RF-004: Selección de Complementos
- **Descripción**: Preguntar si desea agregar complementos (alitas, gajos, spaghetti, etc.)
- **Si acepta**: Mostrar categoría de complementos
- **Opciones especiales**:
  - **Alitas**: Selección de sabor (Tradicional, Mango Habanero, BBQ)
  - **Gajos**: Selección de sabor (Parmesano, Fuego, Tradicional)
  - **Spaghetti al Horno**: Selección de hasta 3 ingredientes extra (pizzas como ingredientes)

#### RF-005: Selección de Bebidas
- **Descripción**: Preguntar si desea agregar bebidas
- **Si acepta**: Mostrar categoría de bebidas con precios

#### RF-006: Resumen del Pedido
- **Descripción**: Mostrar todos los items agregados agrupados por similitud
- **Funcionalidades**:
  - Agrupar items idénticos (mismo producto, tamaño, opciones)
  - Mostrar cantidad total de cada grupo
  - Mostrar subtotal por item y total general
  - Permitir eliminar items
  - Permitir agregar más items
  - Botón para confirmar pedido

#### RF-007: Confirmación y Envío a Cocina
- **Descripción**: Al confirmar, el pedido debe enviarse a cocina
- **Acciones**:
  - Cambiar estado del pedido a `EN_PROCESO`
  - Cambiar estado de todos los detalles a `PENDIENTE`
  - Emitir notificación en tiempo real a cocina
  - Redirigir a pantalla de espera

#### RF-008: Pantalla de Espera
- **Descripción**: Mostrar estado del pedido en tiempo real
- **Características**:
  - Mostrar todos los items del pedido
  - Actualización automática cuando cocina marca como listo
  - Acceso al menú para agregar más items
  - Botón para cerrar cuenta cuando el pedido esté listo

#### RF-009: Cierre de Cuenta
- **Descripción**: El cliente puede cerrar su cuenta cuando el pedido esté listo
- **Acciones**:
  - Calcular total real del pedido
  - Cambiar estado a `PAGADA`
  - Registrar fecha de pago
  - Limpiar sesión
  - Redirigir a página de bienvenida

### 2.2 Módulo de Mesero

#### RF-010: Dashboard de Mesas
- **Descripción**: Vista visual de todas las mesas del restaurante
- **Características**:
  - Mostrar estado de cada mesa (Disponible/Ocupada)
  - Mostrar información del pedido activo si está ocupada
  - Indicar si la mesa está asignada al mesero actual
  - Actualización en tiempo real

#### RF-011: Asignación de Mesas
- **Descripción**: El mesero puede asignarse a una mesa
- **Comportamiento**:
  - Si hay pedido activo: asignar mesero al pedido existente
  - Si no hay pedido: crear nuevo pedido y asignarlo al mesero
  - Notificar actualización en tiempo real

#### RF-012: Vista Detallada de Mesa
- **Descripción**: Ver detalles completos del pedido de una mesa
- **Información mostrada**:
  - Items del pedido
  - Estado del pedido
  - Total calculado
  - Opciones para modificar o cobrar

### 2.3 Módulo de Cocina

#### RF-013: Dashboard de Cocina
- **Descripción**: Vista organizada de pedidos por estado
- **Columnas**:
  1. **Nuevos Pedidos**: Pedidos con items en estado `PENDIENTE`
  2. **En Proceso**: Pedidos en estado `EN_PROCESO` sin items pendientes
  3. **Listos**: Pedidos en estado `SERVIDA` sin items pendientes (ordenados por fecha de listo)

#### RF-014: Visualización de Pedido
- **Descripción**: Ver detalles completos de un pedido
- **Características**:
  - Items agrupados por similitud
  - Mostrar todas las opciones y notas especiales
  - Mostrar cantidad de cada item
  - Información de la mesa/cliente

#### RF-015: Marcar Pedido como Listo
- **Descripción**: Cuando la cocina termina de preparar un pedido
- **Acciones**:
  - Cambiar estado de todos los items `PENDIENTE` a `LISTO`
  - Cambiar estado del pedido a `SERVIDA`
  - Registrar fecha de listo
  - Emitir notificación en tiempo real a cliente y mesero

### 2.4 Módulo de Administración

#### RF-016: Dashboard Administrativo
- **Descripción**: Vista general del sistema
- **Información mostrada**:
  - Pedidos activos
  - Mesas ocupadas/disponibles
  - Estadísticas rápidas
  - Accesos rápidos a módulos

#### RF-017: Gestión de Productos
- **Descripción**: CRUD completo de productos
- **Funcionalidades**:
  - Crear, editar, eliminar productos
  - Asignar categoría (Pizza, Complemento, Bebida)
  - Subir imagen del producto
  - Definir ingredientes, descripción
  - Especificar ml/grams para bebidas
  - Gestionar precios por tamaño

#### RF-018: Gestión de Categorías
- **Descripción**: CRUD de categorías de productos
- **Categorías principales**: Pizza, Complemento, Bebida

#### RF-019: Gestión de Tamaños
- **Descripción**: CRUD de tamaños disponibles
- **Campos**: Nombre, descripción, centímetros, rebanadas

#### RF-020: Gestión de Mesas
- **Descripción**: CRUD de mesas del restaurante
- **Funcionalidades**:
  - Crear, editar, eliminar mesas
  - Generar código QR para cada mesa
  - Ver estado de ocupación en tiempo real

#### RF-021: Gestión de Pedidos
- **Descripción**: Ver y gestionar todos los pedidos
- **Funcionalidades**:
  - Ver lista de pedidos con filtros por estado
  - Ver detalles completos de cualquier pedido
  - Aplicar descuentos (porcentaje o monto fijo)
  - Dividir cuentas (crear pedidos hijos)
  - Cobrar pedidos
  - Cancelar pedidos

#### RF-022: Aplicación de Descuentos
- **Descripción**: Aplicar descuentos a pedidos
- **Tipos de descuento**:
  - **Porcentaje**: Descuento del 0-100%
  - **Monto fijo**: Descuento en cantidad fija
- **Orden de aplicación**: Primero porcentaje, luego monto fijo

#### RF-023: División de Cuentas
- **Descripción**: Dividir un pedido en múltiples cuentas
- **Funcionalidades**:
  - Seleccionar items para cada cuenta dividida
  - Crear pedidos hijos vinculados al pedido padre
  - Cada cuenta puede cobrarse independientemente

#### RF-024: Gestión de Inventario
- **Descripción**: Control de insumos y recetas
- **Funcionalidades**:
  - CRUD de insumos (nombre, categoría, medida, cantidad)
  - Definir límite de alerta para cada insumo
  - Marcar insumos como contables o no contables
  - Definir recetas (qué insumos y cuánto se necesita por producto/tamaño)
  - Actualizar inventario al confirmar pedidos

#### RF-025: Gestión de Promociones
- **Descripción**: Gestionar promociones del restaurante
- **Tipos de promociones**:
  - **2x1**: Para pizzas de tamaños específicos
  - **Combinadas**: Pizza + producto adicional (bebida/complemento)
- **Funcionalidades**:
  - Activar/desactivar promociones
  - Definir precios de promoción
  - Permitir mitad y mitad en promociones combinadas

#### RF-026: Gestión de Usuarios
- **Descripción**: CRUD de usuarios del sistema
- **Roles disponibles**:
  - **admin**: Acceso completo
  - **mesero**: Gestión de mesas y pedidos
  - **cocina**: Dashboard de cocina
  - **cajero**: Cobro de pedidos
- **Funcionalidades**:
  - Crear, editar, eliminar usuarios
  - Asignar roles
  - Activar/desactivar usuarios
  - Cambiar contraseñas

#### RF-027: Reportes de Ventas
- **Descripción**: Generar reportes de ventas
- **Funcionalidades**:
  - Reporte por fecha
  - Reporte por producto
  - Reporte por mesero
  - Total de ventas
  - Exportar reportes

### 2.5 Sistema de Autenticación

#### RF-028: Login
- **Descripción**: Sistema de autenticación por usuario y contraseña
- **Validaciones**:
  - Verificar credenciales
  - Verificar que el usuario esté activo
  - Redirigir según rol después del login

#### RF-029: Control de Acceso
- **Descripción**: Restringir acceso según rol
- **Permisos por rol**:
  - **admin**: Acceso completo
  - **mesero**: Módulo mesero
  - **cocina**: Módulo cocina
  - **cajero**: Módulo mesero + cobro
  - **cliente**: Módulo cliente (sin autenticación)

#### RF-030: Logout
- **Descripción**: Cerrar sesión de usuario autenticado

### 2.6 Sistema de Tiempo Real

#### RF-031: Actualizaciones en Tiempo Real
- **Descripción**: Notificar cambios de estado en tiempo real
- **Eventos**:
  - Pedido confirmado → Notificar a cocina
  - Pedido servido → Notificar a cliente y mesero
  - Pedido pagado → Notificar a todos los módulos
  - Cambio de estado de mesa → Notificar a meseros

---

## 3. MODELO DE BASE DE DATOS

### 3.1 Diagrama Entidad-Relación

```mermaid
erDiagram
    USUARIOS ||--o{ PEDIDOS : "mesero_id"
    MESAS ||--o{ PEDIDOS : "mesa_id"
    PEDIDOS ||--|{ PEDIDO_DETALLES : "pedido_id"
    PEDIDO_DETALLES }o--|| PRODUCTO_PRECIOS : "producto_precio_id"
    PRODUCTO_PRECIOS }o--|| PRODUCTOS : "producto_id"
    PRODUCTO_PRECIOS }o--o| TAMANOS : "tamano_id"
    PRODUCTOS }o--|| CATEGORIAS : "categoria_id"
    PEDIDO_DETALLES }o--o| PRODUCTOS : "mitad_2_producto_id"
    TAMANOS ||--o{ PRODUCTO_PRECIOS : "tamano_id"
    TAMANOS ||--o{ PROMOCIONES_2X1 : "tamano_id"
    TAMANOS ||--o{ PROMOCIONES_COMBINADAS : "tamano_id"
    PRODUCTOS ||--o{ PROMOCIONES_COMBINADAS : "producto_adicional_id"
    PRODUCTOS ||--o{ RECETAS : "producto_id"
    TAMANOS ||--o{ RECETAS : "tamano_id"
    INSUMOS ||--o{ RECETAS : "insumo_id"
    PEDIDOS ||--o{ PEDIDOS : "pedido_padre_id"
```

### 3.2 Esquema de Base de Datos

#### Tabla: `usuarios`
```sql
CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    usuario VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) NOT NULL,  -- admin, mesero, cocina, cajero
    activo BOOLEAN DEFAULT TRUE
);
```

#### Tabla: `categorias`
```sql
CREATE TABLE categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) UNIQUE NOT NULL  -- Pizza, Complemento, Bebida
);
```

#### Tabla: `tamanos`
```sql
CREATE TABLE tamanos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) UNIQUE NOT NULL,  -- Ind, Ch, Md, Gd, Fm, H4
    descripcion VARCHAR(100),
    centimetros INTEGER,
    rebanadas INTEGER
);
```

#### Tabla: `productos`
```sql
CREATE TABLE productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id),
    descripcion VARCHAR(200),
    imagen_url VARCHAR(255),
    ingredientes TEXT,
    ml INTEGER,  -- Para bebidas
    grams INTEGER  -- Para productos
);
```

#### Tabla: `producto_precios`
```sql
CREATE TABLE producto_precios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL REFERENCES productos(id),
    tamano_id INTEGER REFERENCES tamanos(id),  -- NULL para productos sin tamaño
    precio FLOAT NOT NULL
);
```

#### Tabla: `mesas`
```sql
CREATE TABLE mesas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero VARCHAR(10) UNIQUE NOT NULL,
    disponible BOOLEAN DEFAULT TRUE
);
```

#### Tabla: `pedidos`
```sql
CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    tipo_pedido VARCHAR(20) NOT NULL,  -- MESA, LLEVAR, MIXTO
    cliente_nombre VARCHAR(100),
    mesa_id INTEGER REFERENCES mesas(id),
    estado VARCHAR(20) DEFAULT 'ABIERTA',  -- ABIERTA, PENDIENTE, EN_PROCESO, SERVIDA, PAGADA, CANCELADA
    total FLOAT DEFAULT 0.0,
    metodo_pago VARCHAR(20),  -- EFECTIVO, TARJETA, TRANSFERENCIA
    fecha_pago DATETIME,
    fecha_listo DATETIME,
    descuento_porcentaje FLOAT DEFAULT 0.0,
    descuento_monto FLOAT DEFAULT 0.0,
    es_cuenta_dividida BOOLEAN DEFAULT FALSE,
    pedido_padre_id INTEGER REFERENCES pedidos(id),
    mesero_id INTEGER REFERENCES usuarios(id)
);
```

#### Tabla: `pedido_detalles`
```sql
CREATE TABLE pedido_detalles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
    producto_precio_id INTEGER NOT NULL REFERENCES producto_precios(id),
    mitad_2_producto_id INTEGER REFERENCES productos(id),  -- Para mitad y mitad
    orilla_rellena BOOLEAN DEFAULT FALSE,
    cantidad INTEGER DEFAULT 1,
    subtotal FLOAT NOT NULL,
    notas VARCHAR(200),
    opcion_sabor VARCHAR(50),  -- Para alitas/gajos
    ingredientes_extra VARCHAR(200),  -- Para spaghetti
    estado VARCHAR(20) DEFAULT 'PENDIENTE',  -- PENDIENTE, LISTO, CANCELADO
    fecha_agregado DATETIME
);
```

#### Tabla: `promociones_2x1`
```sql
CREATE TABLE promociones_2x1 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tamano_id INTEGER NOT NULL REFERENCES tamanos(id),
    precio FLOAT NOT NULL,
    activa BOOLEAN DEFAULT TRUE
);
```

#### Tabla: `promociones_combinadas`
```sql
CREATE TABLE promociones_combinadas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(200),
    tamano_id INTEGER NOT NULL REFERENCES tamanos(id),
    permite_mitad_mitad BOOLEAN DEFAULT FALSE,
    producto_adicional_id INTEGER REFERENCES productos(id),
    precio FLOAT NOT NULL,
    activa BOOLEAN DEFAULT TRUE
);
```

#### Tabla: `insumos`
```sql
CREATE TABLE insumos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,  -- Carnes, Abarrotes, etc.
    medida VARCHAR(20) NOT NULL,  -- kg, lt, pza
    cantidad_actual FLOAT DEFAULT 0.0,
    cantidad_ultima_entrada FLOAT DEFAULT 0.0,
    limite_alerta FLOAT DEFAULT 5.0,
    es_contable BOOLEAN DEFAULT TRUE,
    disponible BOOLEAN DEFAULT TRUE
);
```

#### Tabla: `recetas`
```sql
CREATE TABLE recetas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER REFERENCES productos(id),
    tamano_id INTEGER REFERENCES tamanos(id),
    insumo_id INTEGER NOT NULL REFERENCES insumos(id),
    cantidad_necesaria FLOAT NOT NULL
);
```

#### Tabla: `logs` (opcional, para auditoría)
```sql
CREATE TABLE logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER REFERENCES usuarios(id),
    accion VARCHAR(100),
    tabla_afectada VARCHAR(50),
    registro_id INTEGER,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    detalles TEXT
);
```

### 3.3 Índices Recomendados
```sql
CREATE INDEX idx_pedidos_mesa ON pedidos(mesa_id);
CREATE INDEX idx_pedidos_estado ON pedidos(estado);
CREATE INDEX idx_pedidos_fecha ON pedidos(fecha_creacion);
CREATE INDEX idx_detalles_pedido ON pedido_detalles(pedido_id);
CREATE INDEX idx_detalles_estado ON pedido_detalles(estado);
CREATE INDEX idx_producto_precios_producto ON producto_precios(producto_id);
CREATE INDEX idx_producto_precios_tamano ON producto_precios(tamano_id);
```

---

## 4. REQUISITOS NO FUNCIONALES

### 4.1 Rendimiento
- **Tiempo de respuesta**: Las páginas deben cargar en menos de 2 segundos
- **Actualizaciones en tiempo real**: Latencia máxima de 1 segundo
- **Base de datos**: Optimizada con índices apropiados

### 4.2 Seguridad
- **Autenticación**: Contraseñas hasheadas con bcrypt
- **Sesiones**: Manejo seguro de sesiones con Flask-Login
- **Control de acceso**: Middleware para verificar permisos por rol
- **Validación**: Validación de datos en servidor y cliente

### 4.3 Usabilidad
- **Interfaz intuitiva**: Diseño claro y fácil de usar
- **Responsive**: Funcional en tablets y dispositivos móviles
- **Feedback visual**: Indicadores claros de estado y acciones
- **Navegación**: Flujo lógico y predecible

### 4.4 Compatibilidad
- **Navegadores**: Chrome, Firefox, Safari, Edge (versiones recientes)
- **Dispositivos**: Tablets (iPad, Android), smartphones, PCs

### 4.5 Escalabilidad
- **Arquitectura**: Preparada para múltiples usuarios concurrentes
- **Base de datos**: Estructura normalizada y eficiente

---

## 5. TECNOLOGÍAS REQUERIDAS

### 5.1 Backend
- **Framework**: Flask (Python 3.8+)
- **ORM**: SQLAlchemy
- **Migraciones**: Flask-Migrate (Alembic)
- **Autenticación**: Flask-Login, Flask-Bcrypt
- **WebSockets**: Flask-SocketIO
- **Variables de entorno**: python-dotenv

### 5.2 Frontend
- **Templates**: Jinja2 (incluido en Flask)
- **JavaScript**: Vanilla JS para interactividad
- **CSS**: Framework CSS personalizado o Bootstrap
- **WebSockets**: Socket.IO client

### 5.3 Base de Datos
- **SGBD**: SQLite (desarrollo) / PostgreSQL (producción)
- **Herramientas**: Alembic para migraciones

### 5.4 Otras Dependencias
- **QR Codes**: qrcode, Pillow
- **Servidor**: Eventlet (para SocketIO)

### 5.5 Estructura de Dependencias
```
flask
flask-sqlalchemy
flask-migrate
flask-socketio
python-dotenv
qrcode
pillow
eventlet
flask-login
flask-bcrypt
```

---

## 6. ESTRUCTURA DEL PROYECTO

```
pizza_system/
├── app/
│   ├── __init__.py              # Factory de aplicación Flask
│   ├── config.py                # Configuración
│   ├── extensions.py            # Extensiones (db, socketio, etc.)
│   ├── decorators.py            # Decoradores de permisos
│   ├── models/                  # Modelos de base de datos
│   │   ├── __init__.py
│   │   ├── usuario.py
│   │   ├── pedido.py
│   │   ├── pedido_detalle.py
│   │   ├── producto.py
│   │   ├── categoria.py
│   │   ├── tamano.py
│   │   ├── mesa.py
│   │   ├── promocion.py
│   │   ├── inventario.py
│   │   └── log.py
│   ├── routes/                  # Blueprints de rutas
│   │   ├── __init__.py
│   │   ├── cliente.py
│   │   ├── mesero.py
│   │   ├── cocina.py
│   │   ├── admin.py
│   │   ├── auth.py
│   │   └── mesa.py
│   ├── templates/               # Plantillas Jinja2
│   │   ├── base.html
│   │   ├── landing.html
│   │   ├── login.html
│   │   ├── select_size.html
│   │   ├── select_specialty.html
│   │   ├── resumen.html
│   │   ├── wait.html
│   │   ├── mesero_dashboard.html
│   │   ├── cocina_dashboard.html
│   │   ├── admin_dashboard.html
│   │   └── ...
│   ├── static/                  # Archivos estáticos
│   │   ├── css/
│   │   ├── js/
│   │   ├── img/
│   │   └── uploads/
│   ├── seeds.py                 # Datos iniciales
│   └── seed_inventory.py        # Seed de inventario
├── migrations/                  # Migraciones de Alembic
│   ├── versions/
│   └── env.py
├── run.py                       # Punto de entrada
├── requirements.txt             # Dependencias
├── .env                         # Variables de entorno
└── README.md                    # Documentación
```

---

## 7. CASOS DE USO PRINCIPALES

### CU-001: Cliente realiza pedido completo
**Actor**: Cliente  
**Precondiciones**: Cliente accede al sistema  
**Flujo principal**:
1. Cliente selecciona tipo de pedido (MESA/LLEVAR)
2. Ingresa número de mesa o nombre
3. Selecciona tamaño de pizza
4. Selecciona especialidad/pizza
5. Opcionalmente agrega orilla rellena y notas
6. Opcionalmente agrega complementos
7. Opcionalmente agrega bebidas
8. Revisa resumen
9. Confirma pedido
10. Espera en pantalla de espera
11. Cuando está listo, cierra cuenta

**Flujos alternativos**:
- Si hay pedido abierto para la mesa, continúa con ese pedido
- Puede eliminar items del resumen
- Puede agregar más items desde la pantalla de espera

### CU-002: Mesero gestiona mesas
**Actor**: Mesero  
**Precondiciones**: Mesero autenticado  
**Flujo principal**:
1. Mesero accede al dashboard
2. Ve todas las mesas con su estado
3. Selecciona una mesa disponible
4. Se asigna a la mesa
5. Ve detalles del pedido de la mesa
6. Puede modificar o cobrar el pedido

### CU-003: Cocina prepara pedido
**Actor**: Personal de cocina  
**Precondiciones**: Personal autenticado  
**Flujo principal**:
1. Cocina accede al dashboard
2. Ve pedidos nuevos en columna "Nuevos Pedidos"
3. Selecciona un pedido
4. Ve detalles completos con items agrupados
5. Prepara los items
6. Marca el pedido como listo
7. El sistema notifica al cliente y mesero

### CU-004: Admin gestiona productos
**Actor**: Administrador  
**Precondiciones**: Admin autenticado  
**Flujo principal**:
1. Admin accede al módulo de productos
2. Ve lista de productos
3. Crea nuevo producto o edita existente
4. Asigna categoría, precios por tamaño
5. Sube imagen
6. Guarda cambios

### CU-005: Admin aplica descuento
**Actor**: Administrador  
**Precondiciones**: Pedido activo  
**Flujo principal**:
1. Admin selecciona un pedido
2. Opción "Aplicar descuento"
3. Selecciona tipo (porcentaje o monto fijo)
4. Ingresa valor
5. Sistema recalcula total
6. Guarda cambios

---

## 8. ESTADOS Y TRANSICIONES

### 8.1 Estados del Pedido
- **ABIERTA**: Cliente agregando items
- **PENDIENTE**: Cliente confirmó, esperando aceptación (opcional)
- **EN_PROCESO**: En cocina
- **SERVIDA**: Listo para servir
- **PAGADA**: Cuenta cerrada
- **CANCELADA**: Pedido cancelado

### 8.2 Estados de los Detalles
- **PENDIENTE**: Esperando en cocina
- **LISTO**: Item preparado
- **CANCELADO**: Item eliminado

### 8.3 Diagrama de Estados del Pedido
```
[ABIERTA] → [EN_PROCESO] → [SERVIDA] → [PAGADA]
    ↓            ↓
[CANCELADA] [CANCELADA]
```

---

## 9. INTERFAZ DE USUARIO

### 9.1 Principios de Diseño
- **Cliente**: Interfaz grande, clara, fácil de tocar (tablets)
- **Personal**: Interfaz funcional, información densa, rápida navegación
- **Colores**: Usar colores para indicar estados (verde=listo, amarillo=en proceso, rojo=pendiente)

### 9.2 Pantallas Principales

#### Cliente
- Landing page con opciones de tipo de pedido
- Selección de tamaño (grid de botones grandes)
- Selección de especialidad (galería con imágenes)
- Resumen (lista clara con opciones de eliminar)
- Pantalla de espera (estado en tiempo real)

#### Mesero
- Dashboard con grid de mesas
- Vista de mesa con detalles del pedido

#### Cocina
- Dashboard con columnas tipo Kanban
- Vista de pedido con items agrupados

#### Admin
- Dashboard con estadísticas
- Múltiples módulos de gestión
- Formularios CRUD estándar

---

## 10. CRITERIOS DE ACEPTACIÓN

### 10.1 Funcionalidad
- ✅ Todos los requisitos funcionales implementados
- ✅ Flujos completos sin errores
- ✅ Validaciones en cliente y servidor
- ✅ Manejo de errores apropiado

### 10.2 Base de Datos
- ✅ Todas las tablas creadas según especificación
- ✅ Relaciones correctas
- ✅ Índices implementados
- ✅ Migraciones funcionando

### 10.3 Seguridad
- ✅ Autenticación funcionando
- ✅ Control de acceso por roles
- ✅ Contraseñas hasheadas
- ✅ Sesiones seguras

### 10.4 Tiempo Real
- ✅ Notificaciones funcionando
- ✅ Actualización automática de interfaces
- ✅ Sin latencia notable

### 10.5 Usabilidad
- ✅ Interfaz intuitiva
- ✅ Flujos lógicos
- ✅ Feedback visual claro
- ✅ Responsive design

---

## 11. ENTREGABLES

1. **Código fuente completo** del sistema
2. **Base de datos** con estructura y datos iniciales
3. **Documentación técnica** del código
4. **Manual de usuario** para cada módulo
5. **Scripts de instalación** y configuración
6. **Archivo requirements.txt** con todas las dependencias
7. **Archivo .env.example** con variables de entorno necesarias

---

## 12. NOTAS ADICIONALES

### 12.1 Consideraciones Especiales
- El sistema debe funcionar en red local del restaurante
- Los códigos QR de las mesas deben apuntar a la IP local del servidor
- Considerar uso offline para tablets (opcional, futuro)
- Backup automático de base de datos (recomendado)

### 12.2 Mejoras Futuras (No incluidas en alcance inicial)
- App móvil nativa
- Integración con sistemas de pago
- Sistema de reservas
- Programa de lealtad
- Análisis avanzado de ventas

---

## 13. CONTACTO Y APROBACIÓN

**Cliente**: [Nombre del Cliente]  
**Fecha de Solicitud**: [Fecha]  
**Versión del Documento**: 1.0  
**Estado**: Pendiente de Aprobación

---

**Este documento debe ser revisado y aprobado antes de iniciar el desarrollo.**



