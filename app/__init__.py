from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from .config import Config
from .extensions import db, migrate, socketio, login_manager, bcrypt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder.'
    login_manager.login_message_category = 'warning'

    # Import models for Alembic/SQLAlchemy
    with app.app_context():
        from .models import categoria, mesa, pedido, pedido_detalle, producto, tamano, inventario, usuario, log

    from .routes.cliente import cliente_bp
    from .routes.admin import admin_bp
    from .routes.cocina import cocina_bp
    from .routes.mesa import mesa_bp
    from .routes.auth import auth_bp

    app.register_blueprint(cliente_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(cocina_bp, url_prefix='/cocina')
    app.register_blueprint(mesa_bp, url_prefix='/mesa')
    app.register_blueprint(auth_bp, url_prefix='/auth')

    return app
