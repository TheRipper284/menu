"""
Modelo de Pedido
================
Representa un pedido completo del sistema.

Estados posibles:
- ABIERTA: Cliente está agregando items
- PENDIENTE: Cliente confirmó, esperando aceptación admin
- EN_PROCESO: Admin aceptó, en cocina
- SERVIDA: Cocina marcó como listo
- PAGADA: Admin/Cajero cobró

Relaciones:
- mesa: Mesa asociada (opcional)
- mesero: Usuario mesero asignado (opcional)
- detalles: Lista de PedidoDetalle (items del pedido)
- pedidos_divididos: Pedidos hijos si se dividió la cuenta
"""
from app.extensions import db
from datetime import datetime

class Pedido(db.Model):
    __tablename__ = 'pedidos'

    id = db.Column(db.Integer, primary_key=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Tipo: MESA, LLEVAR, MIXTO
    tipo_pedido = db.Column(db.String(20), nullable=False)
    
    # Datos Cliente
    cliente_nombre = db.Column(db.String(100), nullable=True)
    
    # Mesa (opcional si es para llevar)
    mesa_id = db.Column(db.Integer, db.ForeignKey('mesas.id'), nullable=True)
    mesa = db.relationship('Mesa')

    # Estado: ABIERTA, ACEPTADA, PAGADA, CANCELADA
    estado = db.Column(db.String(20), default='ABIERTA')
    
    # Total could be calculated, but storing it is often useful
    total = db.Column(db.Float, default=0.0)
    
    # New Payment Fields
    metodo_pago = db.Column(db.String(20), nullable=True) # EFECTIVO, TARJETA, TRANSFERENCIA
    fecha_pago = db.Column(db.DateTime, nullable=True)
    
    # Kitchen Timing
    fecha_listo = db.Column(db.DateTime, nullable=True) # When marked as Ready in Kitchen
    
    # Descuentos y división de cuentas
    descuento_porcentaje = db.Column(db.Float, default=0.0) # Descuento en porcentaje (0-100)
    descuento_monto = db.Column(db.Float, default=0.0) # Descuento en monto fijo
    es_cuenta_dividida = db.Column(db.Boolean, default=False) # Si la cuenta está dividida
    pedido_padre_id = db.Column(db.Integer, db.ForeignKey('pedidos.id'), nullable=True) # Para cuentas divididas
    pedidos_divididos = db.relationship('Pedido', backref=db.backref('pedido_padre', remote_side=[id]), lazy=True)
    
    # Mesero asignado
    mesero_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    mesero = db.relationship('Usuario', foreign_keys=[mesero_id])

    detalles = db.relationship('PedidoDetalle', backref='pedido', lazy=True)

    @property
    def subtotal_antes_descuento(self):
        """Calcula el subtotal total antes de aplicar ningún descuento"""
        return sum(d.subtotal * d.cantidad for d in self.detalles)

    @property
    def total_calculado(self):
        """
        Calcula el total del pedido aplicando descuentos
        
        Orden de aplicación:
        1. Suma de todos los items (subtotal * cantidad)
        2. Aplica descuento porcentual (si existe)
        3. Aplica descuento de monto fijo (si existe)
        
        Returns:
            float: Total final después de descuentos
        """
        subtotal = sum(d.subtotal * d.cantidad for d in self.detalles)
        
        # Aplicar descuento porcentual primero
        if self.descuento_porcentaje > 0:
            subtotal = subtotal * (1 - self.descuento_porcentaje / 100)
        
        # Luego aplicar descuento de monto fijo
        if self.descuento_monto > 0:
            subtotal = max(0, subtotal - self.descuento_monto)
        
        return subtotal

    def __repr__(self):
        return f'<Pedido {self.id} - {self.cliente_nombre}>'
