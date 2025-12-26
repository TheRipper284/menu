from app.extensions import db

class Sesion(db.Model):
    __tablename__ = 'sesiones'

    id = db.Column(db.Integer, primary_key=True)
    tipo_pedido = db.Column(db.String(10))  # PM | PLL | MIXTO
    estado = db.Column(db.String(20), default='ABIERTA')
    fecha_apertura = db.Column(db.DateTime, server_default=db.func.now())
    fecha_cierre = db.Column(db.DateTime)
