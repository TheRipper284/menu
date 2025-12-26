from app.extensions import db

class Tamano(db.Model):
    __tablename__ = 'tamanos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)  # Ind, Ch, Md, Gd, Fm, H4
    descripcion = db.Column(db.String(100))
    centimetros = db.Column(db.Integer)
    rebanadas = db.Column(db.Integer)
    precio_orilla = db.Column(db.Float, default=0.0)

    def __repr__(self):
        return f'<Tamano {self.nombre}>'
