from app import create_app
from app.models.usuario import Usuario

app = create_app()

with app.app_context():
    user = Usuario.query.filter_by(usuario='admin').first()
    if user:
        print(f"User ID: {user.id}")
        print(f"Username: {user.usuario}")
        print(f"Role: {user.rol}")
        print(f"Active: {user.activo}")
        print(f"Password Hash: {user.password_hash}")
        
        test_pass = 'admin123'
        from app.extensions import bcrypt
        is_ok = bcrypt.check_password_hash(user.password_hash, test_pass)
        print(f"Test login with '{test_pass}': {'SUCCESS' if is_ok else 'FAILED'}")
    else:
        print("User 'admin' not found.")
