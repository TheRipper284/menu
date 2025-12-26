from app import create_app
from app.extensions import db
from app.models.promocion import Promocion2x1
from app.models.tamano import Tamano

app = create_app()

with app.app_context():
    # Update Ch (Chica) to 161
    ch = Tamano.query.filter_by(nombre='Ch').first()
    if ch:
        promo_ch = Promocion2x1.query.filter_by(tamano_id=ch.id).first()
        if promo_ch:
            promo_ch.precio = 161.0
            print("Updated Ch 2x1 to 161.0")
        else:
            # Create if not exists
            promo_ch = Promocion2x1(tamano_id=ch.id, precio=161.0, activa=True)
            db.session.add(promo_ch)
            print("Created Ch 2x1 at 161.0")
            
    # Update Md (Mediana) to 269
    md = Tamano.query.filter_by(nombre='Md').first()
    if md:
        promo_md = Promocion2x1.query.filter_by(tamano_id=md.id).first()
        if promo_md:
            promo_md.precio = 269.0
            print("Updated Md 2x1 to 269.0")
        else:
            # Create if not exists
            promo_md = Promocion2x1(tamano_id=md.id, precio=269.0, activa=True)
            db.session.add(promo_md)
            print("Created Md 2x1 at 269.0")
            
    db.session.commit()
    print("Promotions updated.")
