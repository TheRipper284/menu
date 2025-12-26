from app import create_app
from app.extensions import db
from sqlalchemy import text, inspect

app = create_app()

with app.app_context():
    print("Checking 'pedido_detalles' table...")
    with db.engine.connect() as conn:
        inspector = inspect(conn)
        columns = [c['name'] for c in inspector.get_columns('pedido_detalles')]
        
        if 'notas' not in columns:
            print("Column 'notas' MISSING in 'pedido_detalles'. Adding it...")
            try:
                conn.execute(text("ALTER TABLE pedido_detalles ADD COLUMN notas VARCHAR(200)"))
                conn.commit()
                print("Column 'notas' added successfully.")
            except Exception as e:
                print(f"Error adding column: {e}")
                conn.rollback()
        else:
            print("Column 'notas' already exists.")
