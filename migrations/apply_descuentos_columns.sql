-- ============================================================
-- Script SQL para agregar columnas de descuentos y división de cuentas
-- ============================================================
-- INSTRUCCIONES:
-- 1. Conéctate a tu base de datos PostgreSQL
-- 2. Ejecuta este script completo
-- 3. O ejecuta cada comando individualmente si hay errores
-- ============================================================

-- Agregar columnas de descuento (una por una para mejor manejo de errores)
DO $$ 
BEGIN
    -- Descuento porcentaje
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'pedidos' AND column_name = 'descuento_porcentaje'
    ) THEN
        ALTER TABLE pedidos ADD COLUMN descuento_porcentaje FLOAT DEFAULT 0.0;
        RAISE NOTICE 'Columna descuento_porcentaje agregada';
    ELSE
        RAISE NOTICE 'Columna descuento_porcentaje ya existe';
    END IF;
    
    -- Descuento monto
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'pedidos' AND column_name = 'descuento_monto'
    ) THEN
        ALTER TABLE pedidos ADD COLUMN descuento_monto FLOAT DEFAULT 0.0;
        RAISE NOTICE 'Columna descuento_monto agregada';
    ELSE
        RAISE NOTICE 'Columna descuento_monto ya existe';
    END IF;
    
    -- Es cuenta dividida
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'pedidos' AND column_name = 'es_cuenta_dividida'
    ) THEN
        ALTER TABLE pedidos ADD COLUMN es_cuenta_dividida BOOLEAN DEFAULT FALSE;
        RAISE NOTICE 'Columna es_cuenta_dividida agregada';
    ELSE
        RAISE NOTICE 'Columna es_cuenta_dividida ya existe';
    END IF;
    
    -- Pedido padre ID
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'pedidos' AND column_name = 'pedido_padre_id'
    ) THEN
        ALTER TABLE pedidos ADD COLUMN pedido_padre_id INTEGER;
        RAISE NOTICE 'Columna pedido_padre_id agregada';
    ELSE
        RAISE NOTICE 'Columna pedido_padre_id ya existe';
    END IF;
    
    -- Mesero ID
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'pedidos' AND column_name = 'mesero_id'
    ) THEN
        ALTER TABLE pedidos ADD COLUMN mesero_id INTEGER;
        RAISE NOTICE 'Columna mesero_id agregada';
    ELSE
        RAISE NOTICE 'Columna mesero_id ya existe';
    END IF;
END $$;

-- Agregar foreign keys (si no existen)
DO $$ 
BEGIN
    -- Foreign key para pedido_padre
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_pedido_padre'
    ) THEN
        ALTER TABLE pedidos 
        ADD CONSTRAINT fk_pedido_padre 
        FOREIGN KEY (pedido_padre_id) REFERENCES pedidos(id);
        RAISE NOTICE 'Foreign key fk_pedido_padre agregada';
    ELSE
        RAISE NOTICE 'Foreign key fk_pedido_padre ya existe';
    END IF;
    
    -- Foreign key para mesero
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_pedido_mesero'
    ) THEN
        ALTER TABLE pedidos 
        ADD CONSTRAINT fk_pedido_mesero 
        FOREIGN KEY (mesero_id) REFERENCES usuarios(id);
        RAISE NOTICE 'Foreign key fk_pedido_mesero agregada';
    ELSE
        RAISE NOTICE 'Foreign key fk_pedido_mesero ya existe';
    END IF;
END $$;

-- Actualizar valores existentes a valores por defecto si son NULL
UPDATE pedidos 
SET descuento_porcentaje = 0.0 
WHERE descuento_porcentaje IS NULL;

UPDATE pedidos 
SET descuento_monto = 0.0 
WHERE descuento_monto IS NULL;

UPDATE pedidos 
SET es_cuenta_dividida = FALSE 
WHERE es_cuenta_dividida IS NULL;

-- Verificar que las columnas fueron agregadas
SELECT 
    column_name, 
    data_type, 
    column_default
FROM information_schema.columns
WHERE table_name = 'pedidos' 
AND column_name IN (
    'descuento_porcentaje', 
    'descuento_monto', 
    'es_cuenta_dividida', 
    'pedido_padre_id', 
    'mesero_id'
)
ORDER BY column_name;
