from app.extensions import db

class Promocion2x1(db.Model):
    """Promoción 2x1 para pizzas Ch, Md, Gd"""
    __tablename__ = 'promociones_2x1'
    
    id = db.Column(db.Integer, primary_key=True)
    tamano_id = db.Column(db.Integer, db.ForeignKey('tamanos.id'), nullable=False)
    precio = db.Column(db.Float, nullable=False)  # Precio de la promoción 2x1
    activa = db.Column(db.Boolean, default=True)
    
    tamano = db.relationship('Tamano')
    
    def __repr__(self):
        return f'<Promocion2x1 {self.tamano.nombre if self.tamano else "N/A"}: ${self.precio}>'


class PromocionCombinada(db.Model):
    """Promociones combinadas como pizza + refresco"""
    __tablename__ = 'promociones_combinadas'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)  # Ej: "Pizza Grande + Refresco"
    descripcion = db.Column(db.String(200))
    
    # Pizza principal
    tamano_id = db.Column(db.Integer, db.ForeignKey('tamanos.id'), nullable=False)
    permite_mitad_mitad = db.Column(db.Boolean, default=False)  # Si permite mitad y mitad
    
    # Producto adicional (bebida o complemento)
    producto_adicional_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=True)
    
    precio = db.Column(db.Float, nullable=False)  # Precio total de la promoción
    activa = db.Column(db.Boolean, default=True)
    
    tamano = db.relationship('Tamano')
    producto_adicional = db.relationship('Producto', foreign_keys=[producto_adicional_id])
    
    def __repr__(self):
        return f'<PromocionCombinada {self.nombre}: ${self.precio}>'

