-- ============================================================
-- Script SQL SIMPLE para PostgreSQL - Agregar columnas de descuentos
-- ============================================================
-- INSTRUCCIONES:
-- 1. Conéctate a tu base de datos PostgreSQL
-- 2. Copia y pega este script completo
-- 3. Ejecútalo
-- ============================================================

-- Agregar columnas (PostgreSQL soporta IF NOT EXISTS directamente)
ALTER TABLE pedidos 
ADD COLUMN IF NOT EXISTS descuento_porcentaje FLOAT DEFAULT 0.0;

ALTER TABLE pedidos 
ADD COLUMN IF NOT EXISTS descuento_monto FLOAT DEFAULT 0.0;

ALTER TABLE pedidos 
ADD COLUMN IF NOT EXISTS es_cuenta_dividida BOOLEAN DEFAULT FALSE;

ALTER TABLE pedidos 
ADD COLUMN IF NOT EXISTS pedido_padre_id INTEGER;

ALTER TABLE pedidos 
ADD COLUMN IF NOT EXISTS mesero_id INTEGER;

-- Agregar foreign keys (con verificación)
DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_pedido_padre'
    ) THEN
        ALTER TABLE pedidos 
        ADD CONSTRAINT fk_pedido_padre 
        FOREIGN KEY (pedido_padre_id) REFERENCES pedidos(id);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_pedido_mesero'
    ) THEN
        ALTER TABLE pedidos 
        ADD CONSTRAINT fk_pedido_mesero 
        FOREIGN KEY (mesero_id) REFERENCES usuarios(id);
    END IF;
END $$;

-- Actualizar valores existentes
UPDATE pedidos 
SET descuento_porcentaje = 0.0 
WHERE descuento_porcentaje IS NULL;

UPDATE pedidos 
SET descuento_monto = 0.0 
WHERE descuento_monto IS NULL;

UPDATE pedidos 
SET es_cuenta_dividida = FALSE 
WHERE es_cuenta_dividida IS NULL;

-- Verificar columnas agregadas
SELECT 
    column_name, 
    data_type, 
    column_default,
    is_nullable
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
