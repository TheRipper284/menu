from app import create_app
from app.extensions import db
from sqlalchemy import text, inspect

app = create_app()

with app.app_context():
    print("Starting migration for 'tamanos' table...")
    
    with db.engine.connect() as conn:
        inspector = inspect(conn)
        columns = [c['name'] for c in inspector.get_columns('tamanos')]
        
        if 'centimetros' not in columns:
            print("Adding column 'centimetros'...")
            conn.execute(text("ALTER TABLE tamanos ADD COLUMN centimetros INTEGER"))
            conn.commit()
        else:
            print("Column 'centimetros' already exists.")
            
        if 'rebanadas' not in columns:
            print("Adding column 'rebanadas'...")
            conn.execute(text("ALTER TABLE tamanos ADD COLUMN rebanadas INTEGER"))
            conn.commit()
        else:
            print("Column 'rebanadas' already exists.")

        # Update default values
        print("Updating default values...")
        try:
            # Ind: 20cm, 4 slices
            conn.execute(text("UPDATE tamanos SET centimetros = 20, rebanadas = 4 WHERE nombre = 'Ind'"))
            # Ch: 25cm, 6 slices
            conn.execute(text("UPDATE tamanos SET centimetros = 25, rebanadas = 6 WHERE nombre = 'Ch'"))
            # Md: 30cm, 8 slices
            conn.execute(text("UPDATE tamanos SET centimetros = 30, rebanadas = 8 WHERE nombre = 'Md'"))
            # Gd: 40cm, 12 slices
            conn.execute(text("UPDATE tamanos SET centimetros = 40, rebanadas = 12 WHERE nombre = 'Gd'"))
            # Fm: 50cm, 16 slices
            conn.execute(text("UPDATE tamanos SET centimetros = 50, rebanadas = 16 WHERE nombre = 'Fm'"))
            
            conn.commit()
        except Exception as e:
            print(f"Error updating values: {e}")
            conn.rollback()
    
    print("Migration completed successfully.")
