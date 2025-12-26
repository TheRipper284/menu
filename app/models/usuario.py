from app.extensions import db, login_manager, bcrypt
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    usuario = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # admin | cocina | mesero | cajero
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    pedidos_asignados = db.relationship('Pedido', foreign_keys='Pedido.mesero_id', backref='mesero_rel', lazy=True)
    
    def tiene_permiso(self, permiso):
        """Verifica si el usuario tiene un permiso específico"""
        permisos = {
            'admin': ['ver_dashboard', 'gestionar_productos', 'gestionar_mesas', 'ver_reportes', 
                     'cobrar_pedidos', 'aceptar_pedidos', 'gestionar_usuarios', 'ver_inventario'],
            'cajero': ['ver_dashboard', 'cobrar_pedidos', 'ver_mesas'],
            'mesero': ['ver_mesas', 'tomar_pedidos', 'ver_pedidos'],
            'cocina': ['ver_cocina', 'marcar_listo']
        }
        return permiso in permisos.get(self.rol, [])
    
    def es_admin(self):
        return self.rol == 'admin'
    
    def es_cajero(self):
        return self.rol == 'cajero'
    
    def es_mesero(self):
        return self.rol == 'mesero'
    
    def es_cocina(self):
        return self.rol == 'cocina'

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
