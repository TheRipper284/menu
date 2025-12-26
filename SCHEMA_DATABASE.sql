-- ============================================
-- ESQUEMA COMPLETO DE BASE DE DATOS
-- Sistema de Gestión de Pedidos para Restaurante de Pizza
-- ============================================

-- Eliminar tablas si existen (para desarrollo)
-- PRAGMA foreign_keys = OFF;  -- SQLite
-- DROP TABLE IF EXISTS logs;
-- DROP TABLE IF EXISTS recetas;
-- DROP TABLE IF EXISTS insumos;
-- DROP TABLE IF EXISTS promociones_combinadas;
-- DROP TABLE IF EXISTS promociones_2x1;
-- DROP TABLE IF EXISTS pedido_detalles;
-- DROP TABLE IF EXISTS pedidos;
-- DROP TABLE IF EXISTS producto_precios;
-- DROP TABLE IF EXISTS productos;
-- DROP TABLE IF EXISTS tamanos;
-- DROP TABLE IF EXISTS categorias;
-- DROP TABLE IF EXISTS mesas;
-- DROP TABLE IF EXISTS usuarios;
-- PRAGMA foreign_keys = ON;

-- ============================================
-- TABLA: usuarios
-- ============================================
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    usuario VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) NOT NULL CHECK(rol IN ('admin', 'mesero', 'cocina', 'cajero')),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: categorias
-- ============================================
CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) UNIQUE NOT NULL,
    descripcion VARCHAR(200),
    activa BOOLEAN DEFAULT TRUE
);

-- ============================================
-- TABLA: tamanos
-- ============================================
CREATE TABLE IF NOT EXISTS tamanos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(50) UNIQUE NOT NULL,
    descripcion VARCHAR(100),
    centimetros INTEGER,
    rebanadas INTEGER,
    activo BOOLEAN DEFAULT TRUE
);

-- ============================================
-- TABLA: productos
-- ============================================
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    categoria_id INTEGER NOT NULL,
    descripcion VARCHAR(200),
    imagen_url VARCHAR(255),
    ingredientes TEXT,
    ml INTEGER,  -- Para bebidas
    grams INTEGER,  -- Para productos
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

-- ============================================
-- TABLA: producto_precios
-- ============================================
CREATE TABLE IF NOT EXISTS producto_precios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL,
    tamano_id INTEGER,  -- NULL para productos sin tamaño
    precio FLOAT NOT NULL CHECK(precio >= 0),
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE,
    FOREIGN KEY (tamano_id) REFERENCES tamanos(id) ON DELETE SET NULL
);

-- ============================================
-- TABLA: mesas
-- ============================================
CREATE TABLE IF NOT EXISTS mesas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero VARCHAR(10) UNIQUE NOT NULL,
    disponible BOOLEAN DEFAULT TRUE,
    capacidad INTEGER,  -- Número de personas
    ubicacion VARCHAR(50)  -- Interior, Terraza, etc.
);

-- ============================================
-- TABLA: pedidos
-- ============================================
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    tipo_pedido VARCHAR(20) NOT NULL CHECK(tipo_pedido IN ('MESA', 'LLEVAR', 'MIXTO')),
    cliente_nombre VARCHAR(100),
    mesa_id INTEGER,
    estado VARCHAR(20) DEFAULT 'ABIERTA' CHECK(estado IN ('ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA', 'PAGADA', 'CANCELADA')),
    total FLOAT DEFAULT 0.0 CHECK(total >= 0),
    metodo_pago VARCHAR(20) CHECK(metodo_pago IN ('EFECTIVO', 'TARJETA', 'TRANSFERENCIA', 'OTRO')),
    fecha_pago DATETIME,
    fecha_listo DATETIME,
    descuento_porcentaje FLOAT DEFAULT 0.0 CHECK(descuento_porcentaje >= 0 AND descuento_porcentaje <= 100),
    descuento_monto FLOAT DEFAULT 0.0 CHECK(descuento_monto >= 0),
    es_cuenta_dividida BOOLEAN DEFAULT FALSE,
    pedido_padre_id INTEGER,
    mesero_id INTEGER,
    notas TEXT,  -- Notas generales del pedido
    FOREIGN KEY (mesa_id) REFERENCES mesas(id) ON DELETE SET NULL,
    FOREIGN KEY (pedido_padre_id) REFERENCES pedidos(id) ON DELETE SET NULL,
    FOREIGN KEY (mesero_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

-- ============================================
-- TABLA: pedido_detalles
-- ============================================
CREATE TABLE IF NOT EXISTS pedido_detalles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id INTEGER NOT NULL,
    producto_precio_id INTEGER NOT NULL,
    mitad_2_producto_id INTEGER,  -- Para mitad y mitad
    orilla_rellena BOOLEAN DEFAULT FALSE,
    cantidad INTEGER DEFAULT 1 CHECK(cantidad > 0),
    subtotal FLOAT NOT NULL CHECK(subtotal >= 0),
    notas VARCHAR(200),  -- Notas específicas del item
    opcion_sabor VARCHAR(50),  -- Para alitas/gajos
    ingredientes_extra VARCHAR(200),  -- Para spaghetti (JSON o comma-separated)
    estado VARCHAR(20) DEFAULT 'PENDIENTE' CHECK(estado IN ('PENDIENTE', 'LISTO', 'CANCELADO')),
    fecha_agregado DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_precio_id) REFERENCES producto_precios(id),
    FOREIGN KEY (mitad_2_producto_id) REFERENCES productos(id) ON DELETE SET NULL
);

-- ============================================
-- TABLA: promociones_2x1
-- ============================================
CREATE TABLE IF NOT EXISTS promociones_2x1 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tamano_id INTEGER NOT NULL,
    precio FLOAT NOT NULL CHECK(precio >= 0),
    activa BOOLEAN DEFAULT TRUE,
    fecha_inicio DATE,
    fecha_fin DATE,
    FOREIGN KEY (tamano_id) REFERENCES tamanos(id)
);

-- ============================================
-- TABLA: promociones_combinadas
-- ============================================
CREATE TABLE IF NOT EXISTS promociones_combinadas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(200),
    tamano_id INTEGER NOT NULL,
    permite_mitad_mitad BOOLEAN DEFAULT FALSE,
    producto_adicional_id INTEGER,
    precio FLOAT NOT NULL CHECK(precio >= 0),
    activa BOOLEAN DEFAULT TRUE,
    fecha_inicio DATE,
    fecha_fin DATE,
    FOREIGN KEY (tamano_id) REFERENCES tamanos(id),
    FOREIGN KEY (producto_adicional_id) REFERENCES productos(id) ON DELETE SET NULL
);

-- ============================================
-- TABLA: insumos
-- ============================================
CREATE TABLE IF NOT EXISTS insumos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,  -- Carnes, Abarrotes, Lácteos, etc.
    medida VARCHAR(20) NOT NULL,  -- kg, lt, pza, etc.
    cantidad_actual FLOAT DEFAULT 0.0 CHECK(cantidad_actual >= 0),
    cantidad_ultima_entrada FLOAT DEFAULT 0.0,
    limite_alerta FLOAT DEFAULT 5.0 CHECK(limite_alerta >= 0),
    es_contable BOOLEAN DEFAULT TRUE,  -- True = Stock tracking, False = Disponible/No disponible
    disponible BOOLEAN DEFAULT TRUE,
    proveedor VARCHAR(100),
    costo_unitario FLOAT
);

-- ============================================
-- TABLA: recetas
-- ============================================
CREATE TABLE IF NOT EXISTS recetas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER,
    tamano_id INTEGER,
    insumo_id INTEGER NOT NULL,
    cantidad_necesaria FLOAT NOT NULL CHECK(cantidad_necesaria > 0),
    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE,
    FOREIGN KEY (tamano_id) REFERENCES tamanos(id) ON DELETE CASCADE,
    FOREIGN KEY (insumo_id) REFERENCES insumos(id) ON DELETE CASCADE
);

-- ============================================
-- TABLA: logs (Auditoría)
-- ============================================
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    accion VARCHAR(100) NOT NULL,
    tabla_afectada VARCHAR(50),
    registro_id INTEGER,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    detalles TEXT,
    ip_address VARCHAR(45),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

-- ============================================
-- ÍNDICES PARA OPTIMIZACIÓN
-- ============================================

-- Índices para pedidos
CREATE INDEX IF NOT EXISTS idx_pedidos_mesa ON pedidos(mesa_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_estado ON pedidos(estado);
CREATE INDEX IF NOT EXISTS idx_pedidos_fecha ON pedidos(fecha_creacion);
CREATE INDEX IF NOT EXISTS idx_pedidos_mesero ON pedidos(mesero_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_padre ON pedidos(pedido_padre_id);

-- Índices para pedido_detalles
CREATE INDEX IF NOT EXISTS idx_detalles_pedido ON pedido_detalles(pedido_id);
CREATE INDEX IF NOT EXISTS idx_detalles_estado ON pedido_detalles(estado);
CREATE INDEX IF NOT EXISTS idx_detalles_producto_precio ON pedido_detalles(producto_precio_id);

-- Índices para productos
CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos(categoria_id);
CREATE INDEX IF NOT EXISTS idx_producto_precios_producto ON producto_precios(producto_id);
CREATE INDEX IF NOT EXISTS idx_producto_precios_tamano ON producto_precios(tamano_id);

-- Índices para promociones
CREATE INDEX IF NOT EXISTS idx_promo_2x1_tamano ON promociones_2x1(tamano_id);
CREATE INDEX IF NOT EXISTS idx_promo_2x1_activa ON promociones_2x1(activa);
CREATE INDEX IF NOT EXISTS idx_promo_combinada_tamano ON promociones_combinadas(tamano_id);
CREATE INDEX IF NOT EXISTS idx_promo_combinada_activa ON promociones_combinadas(activa);

-- Índices para inventario
CREATE INDEX IF NOT EXISTS idx_recetas_producto ON recetas(producto_id);
CREATE INDEX IF NOT EXISTS idx_recetas_tamano ON recetas(tamano_id);
CREATE INDEX IF NOT EXISTS idx_recetas_insumo ON recetas(insumo_id);

-- Índices para logs
CREATE INDEX IF NOT EXISTS idx_logs_usuario ON logs(usuario_id);
CREATE INDEX IF NOT EXISTS idx_logs_fecha ON logs(fecha);
CREATE INDEX IF NOT EXISTS idx_logs_tabla ON logs(tabla_afectada);

-- ============================================
-- DATOS INICIALES (SEED DATA)
-- ============================================

-- Usuario administrador por defecto
-- Password: admin123 (debe ser hasheado con bcrypt en la aplicación)
INSERT OR IGNORE INTO usuarios (nombre, usuario, password_hash, rol, activo) 
VALUES ('Administrador', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyY5Y5Y5Y5Y5', 'admin', TRUE);

-- Categorías básicas
INSERT OR IGNORE INTO categorias (nombre, descripcion) VALUES 
('Pizza', 'Pizzas y especialidades'),
('Complemento', 'Complementos y acompañamientos'),
('Bebida', 'Bebidas y refrescos');

-- Tamaños de pizza
INSERT OR IGNORE INTO tamanos (nombre, descripcion, centimetros, rebanadas) VALUES 
('Ind', 'Individual', 20, 4),
('Ch', 'Chica', 25, 6),
('Md', 'Mediana', 30, 8),
('Gd', 'Grande', 35, 10),
('Fm', 'Familiar', 40, 12),
('H4', 'Hawaiana 4', 45, 16);

-- Mesas de ejemplo (ajustar según necesidad)
INSERT OR IGNORE INTO mesas (numero, disponible, capacidad) VALUES 
('1', TRUE, 4),
('2', TRUE, 4),
('3', TRUE, 2),
('4', TRUE, 6),
('5', TRUE, 4);

-- ============================================
-- VISTAS ÚTILES (Opcional)
-- ============================================

-- Vista: Pedidos activos con información completa
CREATE VIEW IF NOT EXISTS vista_pedidos_activos AS
SELECT 
    p.id,
    p.fecha_creacion,
    p.tipo_pedido,
    p.cliente_nombre,
    m.numero AS mesa_numero,
    p.estado,
    p.total,
    u.nombre AS mesero_nombre,
    COUNT(pd.id) AS total_items,
    SUM(pd.cantidad) AS total_cantidad_items
FROM pedidos p
LEFT JOIN mesas m ON p.mesa_id = m.id
LEFT JOIN usuarios u ON p.mesero_id = u.id
LEFT JOIN pedido_detalles pd ON p.id = pd.pedido_id
WHERE p.estado IN ('ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA')
GROUP BY p.id;

-- Vista: Productos con precios
CREATE VIEW IF NOT EXISTS vista_productos_precios AS
SELECT 
    pr.id AS producto_id,
    pr.nombre AS producto_nombre,
    c.nombre AS categoria,
    t.nombre AS tamano,
    pp.precio,
    pr.imagen_url,
    pr.activo AS producto_activo,
    pp.activo AS precio_activo
FROM productos pr
JOIN categorias c ON pr.categoria_id = c.id
JOIN producto_precios pp ON pr.id = pp.producto_id
LEFT JOIN tamanos t ON pp.tamano_id = t.id;

-- ============================================
-- TRIGGERS (Opcional - para PostgreSQL)
-- ============================================

-- Nota: Los triggers aquí son ejemplos para PostgreSQL
-- Para SQLite, los triggers tienen sintaxis diferente

/*
-- Trigger: Actualizar total del pedido cuando se modifica un detalle
CREATE OR REPLACE FUNCTION actualizar_total_pedido()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE pedidos
    SET total = (
        SELECT COALESCE(SUM(subtotal * cantidad), 0)
        FROM pedido_detalles
        WHERE pedido_id = COALESCE(NEW.pedido_id, OLD.pedido_id)
    )
    WHERE id = COALESCE(NEW.pedido_id, OLD.pedido_id);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_actualizar_total_insert
AFTER INSERT ON pedido_detalles
FOR EACH ROW
EXECUTE FUNCTION actualizar_total_pedido();

CREATE TRIGGER trigger_actualizar_total_update
AFTER UPDATE ON pedido_detalles
FOR EACH ROW
EXECUTE FUNCTION actualizar_total_pedido();

CREATE TRIGGER trigger_actualizar_total_delete
AFTER DELETE ON pedido_detalles
FOR EACH ROW
EXECUTE FUNCTION actualizar_total_pedido();
*/

-- ============================================
-- COMENTARIOS FINALES
-- ============================================

-- Este esquema está diseñado para SQLite por defecto
-- Para PostgreSQL, ajustar:
--   - AUTOINCREMENT → SERIAL o BIGSERIAL
--   - BOOLEAN → BOOLEAN (mismo)
--   - VARCHAR → VARCHAR (mismo)
--   - DATETIME → TIMESTAMP
--   - CHECK constraints funcionan igual
--   - FOREIGN KEY constraints funcionan igual

-- Para MySQL, ajustar:
--   - AUTOINCREMENT → AUTO_INCREMENT
--   - BOOLEAN → TINYINT(1)
--   - DATETIME → DATETIME (mismo)

-- Notas importantes:
-- 1. Las contraseñas deben ser hasheadas con bcrypt antes de insertar
-- 2. Los precios de orilla rellena se calculan en la aplicación
-- 3. El total del pedido se calcula en la aplicación considerando descuentos
-- 4. Los estados deben seguir el flujo definido en la especificación
-- 5. Se recomienda hacer backups regulares de la base de datos



