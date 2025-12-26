"""
Script para crear las tablas de promociones
Ejecutar: python create_promociones_tables.py
"""
from app import create_app
from app.extensions import db
from sqlalchemy import text, inspect

app = create_app()

with app.app_context():
    print("Creando tablas de promociones...")
    
    # Detect database type
    db_url = app.config['SQLALCHEMY_DATABASE_URI']
    is_postgres = 'postgresql' in db_url.lower() or 'postgres' in db_url.lower()
    
    with db.engine.connect() as conn:
        inspector = inspect(conn)
        existing_tables = inspector.get_table_names()
        
        # Create promociones_2x1 table
        if 'promociones_2x1' not in existing_tables:
            print("Creando tabla promociones_2x1...")
            
            if is_postgres:
                # PostgreSQL syntax
                conn.execute(text("""
                    CREATE TABLE promociones_2x1 (
                        id SERIAL PRIMARY KEY,
                        tamano_id INTEGER NOT NULL,
                        precio REAL NOT NULL,
                        activa BOOLEAN DEFAULT TRUE,
                        FOREIGN KEY(tamano_id) REFERENCES tamanos(id)
                    )
                """))
            else:
                # SQLite syntax
                conn.execute(text("""
                    CREATE TABLE promociones_2x1 (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tamano_id INTEGER NOT NULL,
                        precio REAL NOT NULL,
                        activa BOOLEAN DEFAULT 1,
                        FOREIGN KEY(tamano_id) REFERENCES tamanos(id)
                    )
                """))
            conn.commit()
            print("✓ Tabla promociones_2x1 creada")
        else:
            print("✓ Tabla promociones_2x1 ya existe")
        
        # Create promociones_combinadas table
        if 'promociones_combinadas' not in existing_tables:
            print("Creando tabla promociones_combinadas...")
            
            if is_postgres:
                # PostgreSQL syntax
                conn.execute(text("""
                    CREATE TABLE promociones_combinadas (
                        id SERIAL PRIMARY KEY,
                        nombre VARCHAR(100) NOT NULL,
                        descripcion VARCHAR(200),
                        tamano_id INTEGER NOT NULL,
                        permite_mitad_mitad BOOLEAN DEFAULT FALSE,
                        producto_adicional_id INTEGER,
                        precio REAL NOT NULL,
                        activa BOOLEAN DEFAULT TRUE,
                        FOREIGN KEY(tamano_id) REFERENCES tamanos(id),
                        FOREIGN KEY(producto_adicional_id) REFERENCES productos(id)
                    )
                """))
            else:
                # SQLite syntax
                conn.execute(text("""
                    CREATE TABLE promociones_combinadas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre VARCHAR(100) NOT NULL,
                        descripcion VARCHAR(200),
                        tamano_id INTEGER NOT NULL,
                        permite_mitad_mitad BOOLEAN DEFAULT 0,
                        producto_adicional_id INTEGER,
                        precio REAL NOT NULL,
                        activa BOOLEAN DEFAULT 1,
                        FOREIGN KEY(tamano_id) REFERENCES tamanos(id),
                        FOREIGN KEY(producto_adicional_id) REFERENCES productos(id)
                    )
                """))
            conn.commit()
            print("✓ Tabla promociones_combinadas creada")
        else:
            print("✓ Tabla promociones_combinadas ya existe")
    
    print("\n✅ Migración completada!")
