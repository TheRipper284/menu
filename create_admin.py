from app import create_app
from app.extensions import db
from app.models.usuario import Usuario

app = create_app()

with app.app_context():
    # Check if admin exists
    admin = Usuario.query.filter_by(usuario='admin').first()
    if not admin:
        print("Creating admin user...")
        admin = Usuario(nombre='Administrador', usuario='admin', rol='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created (user: admin, pass: admin123)")
    else:
        print("Admin user already exists.")
