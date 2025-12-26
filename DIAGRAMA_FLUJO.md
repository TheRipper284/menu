# Diagrama de Flujo del Sistema de Pedidos de Pizza

## Flujo General del Sistema

```mermaid
flowchart TD
    Start([Inicio del Sistema]) --> Auth{Usuario Autenticado?}
    
    Auth -->|No| Login[Página de Login]
    Auth -->|Sí| RoleCheck{Tipo de Usuario}
    
    Login --> Validate{Credenciales Válidas?}
    Validate -->|No| Login
    Validate -->|Sí| RoleCheck
    
    RoleCheck -->|Cliente| ClienteFlow[Flujo Cliente]
    RoleCheck -->|Mesero| MeseroFlow[Flujo Mesero]
    RoleCheck -->|Cocina| CocinaFlow[Flujo Cocina]
    RoleCheck -->|Admin| AdminFlow[Flujo Admin]
    
    ClienteFlow --> ClienteDetails
    MeseroFlow --> MeseroDetails
    CocinaFlow --> CocinaDetails
    AdminFlow --> AdminDetails
```

## Flujo del Cliente

```mermaid
flowchart TD
    Start([Cliente Accede]) --> Landing[Página de Bienvenida<br/>landing.html]
    
    Landing --> SelectType{Seleccionar Tipo de Pedido}
    SelectType -->|MESA| InputMesa[Ingresar Número de Mesa]
    SelectType -->|LLEVAR| InputNombre[Ingresar Nombre Cliente]
    SelectType -->|MIXTO| InputMesa
    
    InputMesa --> CheckPedido{¿Pedido Existente?}
    InputNombre --> CreatePedido[Crear Nuevo Pedido<br/>Estado: ABIERTA]
    
    CheckPedido -->|Sí| ReusePedido[Reutilizar Pedido Existente]
    CheckPedido -->|No| CreatePedido
    
    ReusePedido --> SelectSize
    CreatePedido --> SelectSize[Seleccionar Tamaño]
    
    SelectSize --> SelectSpecialty[Seleccionar Especialidad/Pizza]
    SelectSpecialty --> Orilla{¿Orilla Rellena?}
    
    Orilla -->|Sí| AddOrilla[Agregar Orilla + Precio Extra]
    Orilla -->|No| AskComplemento
    
    AddOrilla --> AskComplemento{¿Agregar Complemento?}
    AskComplemento -->|Sí| SelectComplemento[Seleccionar Complemento]
    AskComplemento -->|No| AskBebida
    
    SelectComplemento --> AddToCart[Agregar al Carrito]
    AddToCart --> AskBebida{¿Agregar Bebida?}
    
    AskBebida -->|Sí| SelectBebida[Seleccionar Bebida]
    AskBebida -->|No| Resumen
    
    SelectBebida --> AddToCart
    
    Resumen[Ver Resumen del Pedido] --> Modify{¿Modificar Pedido?}
    Modify -->|Eliminar Item| DeleteItem[Eliminar Item]
    Modify -->|Agregar Más| SelectSize
    Modify -->|Confirmar| ConfirmBatch
    
    DeleteItem --> Resumen
    
    ConfirmBatch[Confirmar Pedido] --> UpdateEstado[Estado: EN_PROCESO<br/>Detalles: PENDIENTE]
    UpdateEstado --> WaitScreen[Pantalla de Espera<br/>wait.html]
    
    WaitScreen --> CheckStatus{Estado del Pedido}
    CheckStatus -->|EN_PROCESO| WaitScreen
    CheckStatus -->|SERVIDA| ShowReady[Pedido Listo]
    CheckStatus -->|PAGADA| EndCliente
    
    ShowReady --> CerrarCuenta{¿Cerrar Cuenta?}
    CerrarCuenta -->|Sí| UpdatePago[Estado: PAGADA<br/>Fecha Pago: Ahora]
    CerrarCuenta -->|No| WaitScreen
    
    UpdatePago --> EndCliente([Fin - Volver a Landing])
```

## Flujo del Mesero

```mermaid
flowchart TD
    Start([Mesero Accede]) --> Dashboard[Dashboard de Mesas<br/>Vista de Todas las Mesas]
    
    Dashboard --> CheckMesa{Estado de Mesa}
    CheckMesa -->|Disponible| AsignarMesa[Asignar Mesa al Mesero]
    CheckMesa -->|Ocupada| VerMesa[Ver Detalles de Mesa]
    
    AsignarMesa --> CheckPedidoMesa{¿Pedido Activo?}
    CheckPedidoMesa -->|Sí| AsignarPedido[Asignar Mesero al Pedido]
    CheckPedidoMesa -->|No| CrearPedido[Crear Nuevo Pedido<br/>Estado: ABIERTA]
    
    AsignarPedido --> VerMesa
    CrearPedido --> VerMesa
    
    VerMesa --> VerPedido[Ver Pedido de la Mesa]
    VerPedido --> Actions{Acciones Disponibles}
    
    Actions -->|Ver Detalles| DetallesPedido[Detalles Completos]
    Actions -->|Modificar| ModificarPedido[Modificar Pedido]
    Actions -->|Cobrar| CobrarPedido[Cobrar Pedido]
    Actions -->|Volver| Dashboard
    
    DetallesPedido --> VerMesa
    ModificarPedido --> VerMesa
    CobrarPedido --> UpdatePagoMesero[Estado: PAGADA]
    UpdatePagoMesero --> Dashboard
```

## Flujo de Cocina

```mermaid
flowchart TD
    Start([Cocina Accede]) --> Dashboard[Dashboard de Cocina<br/>Columnas por Estado]
    
    Dashboard --> Column1[Nuevos Pedidos<br/>Items PENDIENTES]
    Dashboard --> Column2[En Proceso<br/>Estado: EN_PROCESO]
    Dashboard --> Column3[Listos<br/>Estado: SERVIDA]
    
    Column1 --> SelectPedido[Seleccionar Pedido]
    SelectPedido --> VerDetalle[Ver Detalle del Pedido<br/>Items Agrupados]
    
    VerDetalle --> Preparar{¿Preparar Pedido?}
    Preparar -->|Sí| MarcarListo[Marcar Items como LISTO<br/>Estado Pedido: SERVIDA<br/>Fecha Listo: Ahora]
    Preparar -->|No| Dashboard
    
    MarcarListo --> NotifyClient[Notificar Cliente vía Socket.IO]
    NotifyClient --> Dashboard
    
    Column2 --> VerEnProceso[Ver Pedidos en Proceso]
    Column3 --> VerListos[Ver Pedidos Listos]
    
    VerEnProceso --> Dashboard
    VerListos --> Dashboard
```

## Flujo de Administración

```mermaid
flowchart TD
    Start([Admin Accede]) --> Dashboard[Dashboard Admin<br/>Vista General]
    
    Dashboard --> Menu{Menú de Opciones}
    
    Menu -->|Pedidos| GestionPedidos[Gestión de Pedidos]
    Menu -->|Productos| GestionProductos[Gestión de Productos]
    Menu -->|Mesas| GestionMesas[Gestión de Mesas]
    Menu -->|Inventario| GestionInventario[Gestión de Inventario]
    Menu -->|Promociones| GestionPromociones[Gestión de Promociones]
    Menu -->|Reportes| Reportes[Reportes de Ventas]
    Menu -->|Usuarios| GestionUsuarios[Gestión de Usuarios]
    
    GestionPedidos --> VerPedidos[Ver Todos los Pedidos]
    VerPedidos --> AccionPedido{Acción sobre Pedido}
    AccionPedido -->|Aplicar Descuento| AplicarDescuento[Aplicar Descuento<br/>% o Monto Fijo]
    AccionPedido -->|Dividir Cuenta| DividirCuenta[Dividir Cuenta<br/>Crear Pedidos Hijos]
    AccionPedido -->|Cobrar| CobrarAdmin[Cobrar Pedido<br/>Estado: PAGADA]
    AccionPedido -->|Cancelar| CancelarPedido[Cancelar Pedido<br/>Estado: CANCELADA]
    
    GestionProductos --> CRUDProductos[CRUD de Productos<br/>Crear/Editar/Eliminar]
    GestionMesas --> CRUDMesas[CRUD de Mesas<br/>Generar QR]
    GestionInventario --> CRUDInventario[CRUD de Inventario<br/>Ajustar Stock]
    GestionPromociones --> CRUDPromociones[CRUD de Promociones<br/>2x1, Combinadas]
    
    AplicarDescuento --> VerPedidos
    DividirCuenta --> VerPedidos
    CobrarAdmin --> VerPedidos
    CancelarPedido --> VerPedidos
    
    CRUDProductos --> Dashboard
    CRUDMesas --> Dashboard
    CRUDInventario --> Dashboard
    CRUDPromociones --> Dashboard
    Reportes --> Dashboard
    GestionUsuarios --> Dashboard
```

## Estados del Pedido

```mermaid
stateDiagram-v2
    [*] --> ABIERTA: Cliente crea pedido
    
    ABIERTA --> EN_PROCESO: Cliente confirma pedido
    ABIERTA --> CANCELADA: Admin cancela
    
    EN_PROCESO --> SERVIDA: Cocina marca como listo
    EN_PROCESO --> CANCELADA: Admin cancela
    
    SERVIDA --> PAGADA: Cliente/Admin cobra
    SERVIDA --> EN_PROCESO: Cliente agrega más items
    
    PAGADA --> [*]
    CANCELADA --> [*]
    
    note right of ABIERTA
        Cliente agregando items
        Detalles: sin estado
    end note
    
    note right of EN_PROCESO
        En cocina
        Detalles: PENDIENTE o LISTO
    end note
    
    note right of SERVIDA
        Listo para servir
        Detalles: LISTO
    end note
    
    note right of PAGADA
        Cuenta cerrada
        Fecha pago registrada
    end note
```

## Estados de los Detalles del Pedido

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE: Item agregado al pedido confirmado
    
    PENDIENTE --> LISTO: Cocina prepara item
    PENDIENTE --> CANCELADO: Item eliminado
    
    LISTO --> [*]: Item servido
    
    note right of PENDIENTE
        Esperando en cocina
        Aparece en columna "Nuevos"
    end note
    
    note right of LISTO
        Item preparado
        Listo para servir
    end note
```

## Flujo de Autenticación

```mermaid
flowchart TD
    Start([Acceso al Sistema]) --> CheckAuth{¿Autenticado?}
    
    CheckAuth -->|No| LoginPage[Página de Login]
    CheckAuth -->|Sí| RedirectRole{Redirigir según Rol}
    
    LoginPage --> InputCred[Ingresar Usuario/Contraseña]
    InputCred --> ValidateCred{¿Credenciales Válidas?}
    
    ValidateCred -->|No| Error[Mostrar Error]
    Error --> LoginPage
    
    ValidateCred -->|Sí| CheckActive{¿Usuario Activo?}
    CheckActive -->|No| ErrorInactive[Cuenta Desactivada]
    CheckActive -->|Sí| LoginSuccess[Login Exitoso]
    
    LoginSuccess --> RedirectRole
    
    RedirectRole -->|Cliente| ClienteLanding[Landing Page]
    RedirectRole -->|Mesero| MeseroDashboard[Dashboard Mesero]
    RedirectRole -->|Cocina| CocinaDashboard[Dashboard Cocina]
    RedirectRole -->|Admin| AdminDashboard[Dashboard Admin]
    
    ClienteLanding --> ClienteFlow
    MeseroDashboard --> MeseroFlow
    CocinaDashboard --> CocinaFlow
    AdminDashboard --> AdminFlow
```

## Integración con Socket.IO (Tiempo Real)

```mermaid
flowchart LR
    Server[Servidor Flask-SocketIO] -->|emit 'data_update'| Client1[Cliente - wait.html]
    Server -->|emit 'data_update'| Client2[Mesero Dashboard]
    Server -->|emit 'data_update'| Client3[Cocina Dashboard]
    Server -->|emit 'data_update'| Client4[Admin Dashboard]
    
    Event1[Pedido Confirmado] --> Server
    Event2[Pedido Servido] --> Server
    Event3[Pedido Pagado] --> Server
    Event4[Estado Cambiado] --> Server
    
    Client1 -->|Actualizar UI| UI1[Mostrar Estado Actualizado]
    Client2 -->|Actualizar UI| UI2[Actualizar Estado Mesas]
    Client3 -->|Actualizar UI| UI3[Actualizar Columnas]
    Client4 -->|Actualizar UI| UI4[Actualizar Lista Pedidos]
```

## Resumen de Módulos

### 1. **Módulo Cliente** (`/`)
- Landing page
- Selección de tipo de pedido
- Flujo de selección: Tamaño → Especialidad → Complementos → Bebidas
- Resumen y confirmación
- Pantalla de espera con actualización en tiempo real
- Cierre de cuenta

### 2. **Módulo Mesero** (`/mesero`)
- Dashboard con mapa de mesas
- Asignación de mesas
- Vista de pedidos por mesa
- Gestión de cuentas

### 3. **Módulo Cocina** (`/cocina`)
- Dashboard con columnas por estado
- Visualización de pedidos pendientes
- Marcar pedidos como listos
- Notificación en tiempo real

### 4. **Módulo Admin** (`/admin`)
- Dashboard general
- Gestión de productos, categorías, tamaños
- Gestión de mesas (con QR)
- Gestión de inventario
- Gestión de promociones
- Aplicación de descuentos
- División de cuentas
- Cobro de pedidos
- Reportes de ventas

### 5. **Módulo Auth** (`/auth`)
- Login/Logout
- Control de acceso por roles
- Redirección según rol

### 6. **Módulo Mesa** (`/mesa`)
- Escaneo de QR
- Acceso directo a pedido de mesa

## Modelos Principales

- **Pedido**: Representa un pedido completo
- **PedidoDetalle**: Items individuales del pedido
- **Producto**: Productos del menú
- **ProductoPrecio**: Precios por tamaño
- **Mesa**: Mesas del restaurante
- **Usuario**: Usuarios del sistema (meseros, cocina, admin)
- **Categoria**: Categorías de productos
- **Tamano**: Tamaños disponibles
- **Inventario**: Control de inventario
- **Promocion**: Promociones (2x1, combinadas)



