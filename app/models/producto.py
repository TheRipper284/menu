from app.extensions import db

class Producto(db.Model):
    __tablename__ = 'productos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=False)
    descripcion = db.Column(db.String(200))
    imagen_url = db.Column(db.String(255), nullable=True)
    
    # New fields for detailed menu
    ingredientes = db.Column(db.Text, nullable=True)
    ml = db.Column(db.Integer, nullable=True)
    grams = db.Column(db.Integer, nullable=True)
    
    # Relationships
    precios = db.relationship('ProductoPrecio', backref='producto', lazy=True)

    def __repr__(self):
        return f'<Producto {self.nombre}>'

class ProductoPrecio(db.Model):
    __tablename__ = 'producto_precios'

    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    tamano_id = db.Column(db.Integer, db.ForeignKey('tamanos.id'), nullable=True) # Nullable for products without size (e.g., single size drinks)
    precio = db.Column(db.Float, nullable=False)

    tamano = db.relationship('Tamano')

    def __repr__(self):
        return f'<Precio {self.producto.nombre} - {self.tamano.nombre if self.tamano else "Std"}: {self.precio}>'
