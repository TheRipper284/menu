"""
Script para agregar las columnas faltantes de descuentos a la base de datos
Ejecutar: python fix_database_columns.py
"""
import os
import sys
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Importar después de cargar .env
from app import create_app
from app.extensions import db
from sqlalchemy import text

def fix_columns():
    """Agrega las columnas faltantes de descuentos"""
    app = create_app()
    
    with app.app_context():
        try:
            print("🔧 Agregando columnas de descuentos...")
            
            # Verificar y agregar columnas una por una
            with db.engine.connect() as conn:
                # Descuento porcentaje
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD COLUMN descuento_porcentaje FLOAT DEFAULT 0.0;
                    """))
                    print("✅ Columna 'descuento_porcentaje' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Columna 'descuento_porcentaje' ya existe")
                    else:
                        print(f"⚠️  Error con descuento_porcentaje: {e}")
                
                # Descuento monto
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD COLUMN descuento_monto FLOAT DEFAULT 0.0;
                    """))
                    print("✅ Columna 'descuento_monto' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Columna 'descuento_monto' ya existe")
                    else:
                        print(f"⚠️  Error con descuento_monto: {e}")
                
                # Es cuenta dividida
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD COLUMN es_cuenta_dividida BOOLEAN DEFAULT FALSE;
                    """))
                    print("✅ Columna 'es_cuenta_dividida' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Columna 'es_cuenta_dividida' ya existe")
                    else:
                        print(f"⚠️  Error con es_cuenta_dividida: {e}")
                
                # Pedido padre ID
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD COLUMN pedido_padre_id INTEGER;
                    """))
                    print("✅ Columna 'pedido_padre_id' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Columna 'pedido_padre_id' ya existe")
                    else:
                        print(f"⚠️  Error con pedido_padre_id: {e}")
                
                # Mesero ID
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD COLUMN mesero_id INTEGER;
                    """))
                    print("✅ Columna 'mesero_id' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Columna 'mesero_id' ya existe")
                    else:
                        print(f"⚠️  Error con mesero_id: {e}")
                
                # Agregar foreign keys
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD CONSTRAINT fk_pedido_padre 
                        FOREIGN KEY (pedido_padre_id) REFERENCES pedidos(id);
                    """))
                    print("✅ Foreign key 'fk_pedido_padre' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Foreign key 'fk_pedido_padre' ya existe")
                    else:
                        print(f"⚠️  Error con fk_pedido_padre: {e}")
                
                try:
                    conn.execute(text("""
                        ALTER TABLE pedidos 
                        ADD CONSTRAINT fk_pedido_mesero 
                        FOREIGN KEY (mesero_id) REFERENCES usuarios(id);
                    """))
                    print("✅ Foreign key 'fk_pedido_mesero' agregada")
                except Exception as e:
                    if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                        print("ℹ️  Foreign key 'fk_pedido_mesero' ya existe")
                    else:
                        print(f"⚠️  Error con fk_pedido_mesero: {e}")
                
                conn.commit()
                print("\n✅ ¡Migración completada exitosamente!")
                print("Las columnas de descuentos han sido agregadas a la tabla 'pedidos'")
                
        except Exception as e:
            print(f"\n❌ Error al aplicar migración: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

if __name__ == '__main__':
    fix_columns()
