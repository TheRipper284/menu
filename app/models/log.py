from app.extensions import db
from datetime import datetime

class InventoryLog(db.Model):
    __tablename__ = 'inventory_logs'

    id = db.Column(db.Integer, primary_key=True)
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True) # Nullable if auto-system update? But usually admin
    cantidad_cambio = db.Column(db.Float, nullable=False)
    tipo_movimiento = db.Column(db.String(20), nullable=False) # 'ENTRADA', 'AJUSTE', 'SALIDA'
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    
    insumo = db.relationship('Insumo')
    usuario = db.relationship('Usuario')

    def __repr__(self):
        return f'<Log {self.tipo_movimiento} {self.insumo.nombre}: {self.cantidad_cambio}>'
