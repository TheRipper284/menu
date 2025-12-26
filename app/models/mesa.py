from app.extensions import db

class Mesa(db.Model):
    __tablename__ = 'mesas'

    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(10), nullable=False, unique=True)
    disponible = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<Mesa {self.numero}>'
