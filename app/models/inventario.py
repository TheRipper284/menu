from app.extensions import db

class Insumo(db.Model):
    __tablename__ = 'insumos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False) # e.g. Carnes, Abarrotes
    medida = db.Column(db.String(20), nullable=False) # kg, lt, pza
    cantidad_actual = db.Column(db.Float, default=0.0)
    cantidad_ultima_entrada = db.Column(db.Float, default=0.0)
    limite_alerta = db.Column(db.Float, default=5.0)
    
    # New fields for Advanced Logic
    es_contable = db.Column(db.Boolean, default=True) # True = Stock tracking, False = Palomita
    disponible = db.Column(db.Boolean, default=True) # For non-countable items (or manual override)

    def __repr__(self):
        return f'<Insumo {self.nombre}>'

class Receta(db.Model):
    __tablename__ = 'recetas'

    id = db.Column(db.Integer, primary_key=True)
    
    # Linked to a Product + Size (specific recipe)
    # OR just Product (if size doesn't matter, rare for pizza)
    
    # We will use ProductoPrecio to link to specific Product+Size combo?
    # Or link to Product and Size separately.
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=True)
    tamano_id = db.Column(db.Integer, db.ForeignKey('tamanos.id'), nullable=True)
    
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumos.id'), nullable=False)
    cantidad_necesaria = db.Column(db.Float, nullable=False)

    insumo = db.relationship('Insumo')
    producto = db.relationship('Producto')
    tamano = db.relationship('Tamano')

    def __repr__(self):
        return f'<Receta P:{self.producto_id} T:{self.tamano_id} I:{self.insumo_id}>'
