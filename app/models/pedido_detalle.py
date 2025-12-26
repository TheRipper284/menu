from app.extensions import db

class PedidoDetalle(db.Model):
    __tablename__ = 'pedido_detalles'

    id = db.Column(db.Integer, primary_key=True)
    pedido_id = db.Column(db.Integer, db.ForeignKey('pedidos.id'), nullable=False)
    
    # We link to the specific Price entry because it defines the Product + Size combo
    producto_precio_id = db.Column(db.Integer, db.ForeignKey('producto_precios.id'), nullable=False)
    
    # New fields for Advanced Menu
    mitad_2_producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=True) # For Half & Half
    orilla_rellena = db.Column(db.Boolean, default=False)
    
    cantidad = db.Column(db.Integer, default=1)
    subtotal = db.Column(db.Float, nullable=False) # Precio snapshot
    
    notas = db.Column(db.String(200), nullable=True) # e.g., "Sin cebolla"
    
    # Opciones de sabor/estilo para complementos
    opcion_sabor = db.Column(db.String(50), nullable=True) # Para alitas: "Tradicional", "Mango Habanero", "BBQ"; Para gajos: "Parmesano", "Fuego", "Tradicional"
    
    # Ingredientes extra para spaghetti al horno
    ingredientes_extra = db.Column(db.String(200), nullable=True) # JSON string o comma-separated para 3 ingredientes
    
    # Tracking for Kitchen / Updates
    estado = db.Column(db.String(20), default='PENDIENTE') # PENDIENTE, LISTO
    fecha_agregado = db.Column(db.DateTime, nullable=True) # When this specific item was added

    producto_precio = db.relationship('ProductoPrecio')
    mitad_2 = db.relationship('Producto', foreign_keys=[mitad_2_producto_id])

    def __repr__(self):
        return f'<Detalle {self.id} Pedido:{self.pedido_id}>'
