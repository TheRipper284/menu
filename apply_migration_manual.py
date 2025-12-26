"""
Script manual para aplicar la migración de descuentos
Ejecutar: python apply_migration_manual.py
"""
import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError

# Configuración de la base de datos
# Ajusta estos valores según tu configuración
DATABASE_URL = os.getenv('DATABASE_URL') or 'postgresql://usuario:password@localhost/nombre_db'

def apply_migration():
    """Aplica la migración de descuentos manualmente"""
    try:
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as conn:
            # Leer el script SQL
            with open('migrations/apply_descuentos_columns.sql', 'r', encoding='utf-8') as f:
                sql_script = f.read()
            
            # Ejecutar el script
            print("Aplicando migración de descuentos...")
            conn.execute(text(sql_script))
            conn.commit()
            print("✅ Migración aplicada exitosamente!")
            
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo SQL")
        print("Aplicando cambios directamente...")
        
        with engine.connect() as conn:
            # Agregar columnas
            conn.execute(text("""
                ALTER TABLE pedidos 
                ADD COLUMN IF NOT EXISTS descuento_porcentaje FLOAT DEFAULT 0.0,
                ADD COLUMN IF NOT EXISTS descuento_monto FLOAT DEFAULT 0.0,
                ADD COLUMN IF NOT EXISTS es_cuenta_dividida BOOLEAN DEFAULT FALSE,
                ADD COLUMN IF NOT EXISTS pedido_padre_id INTEGER,
                ADD COLUMN IF NOT EXISTS mesero_id INTEGER;
            """))
            
            # Agregar foreign keys
            try:
                conn.execute(text("""
                    ALTER TABLE pedidos 
                    ADD CONSTRAINT fk_pedido_padre 
                    FOREIGN KEY (pedido_padre_id) REFERENCES pedidos(id);
                """))
            except ProgrammingError as e:
                if 'already exists' not in str(e).lower():
                    print(f"⚠️  Advertencia al crear fk_pedido_padre: {e}")
            
            try:
                conn.execute(text("""
                    ALTER TABLE pedidos 
                    ADD CONSTRAINT fk_pedido_mesero 
                    FOREIGN KEY (mesero_id) REFERENCES usuarios(id);
                """))
            except ProgrammingError as e:
                if 'already exists' not in str(e).lower():
                    print(f"⚠️  Advertencia al crear fk_pedido_mesero: {e}")
            
            conn.commit()
            print("✅ Columnas agregadas exitosamente!")
            
    except Exception as e:
        print(f"❌ Error al aplicar migración: {e}")
        sys.exit(1)

if __name__ == '__main__':
    apply_migration()
