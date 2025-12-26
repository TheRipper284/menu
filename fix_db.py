from app import create_app
from app.extensions import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    try:
        print("Attempting to add imagen_url column...")
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE productos ADD COLUMN imagen_url VARCHAR(255)"))
            conn.commit()
        print("Column added successfully!")
    except Exception as e:
        print(f"Error: {e}")
        # If error says "already exists", code is fine.
