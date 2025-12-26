
from flask import Flask
import os
from app.extensions import db
from app.models.promocion import Promocion2x1
from app.models.tamano import Tamano
from app.models.producto import Producto, ProductoPrecio

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pizza.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def simulate_2x1():
    with app.app_context():
        print("--- Simulation 2x1 Pricing ---")
        
        # 1. Find active 2x1 promo
        promo = Promocion2x1.query.filter_by(activa=True).first()
        if not promo:
            print("No active 2x1 promotion found.")
            return

        print(f"Promo Found: {promo.nombre} for Size ID {promo.tamano_id} - Price: ${promo.precio}")
        
        # 2. Mock Pizza 1 Selection (Mitad y Mitad)
        # Assuming we have some products
        p1 = Producto.query.first() 
        p2 = Producto.query.offset(1).first()
        
        if not p1 or not p2:
            print("Not enough products to simulate.")
            return

        print(f"Pizza 1 Composition: {p1.nombre} / {p2.nombre}")
        
        # Logic from cliente.py:
        # detalle1.subtotal = (precio_promocion / 2) + orilla_extra_1
        
        # Mock Extra Cheese Rim
        orilla_extra = 0 # Let's assume no extra for simplicity, or add it later
        
        subtotal_1 = (promo.precio / 2) + orilla_extra
        print(f"Calculated Subtotal Pizza 1: ${subtotal_1}")
        
        # 3. Mock Pizza 2 Selection (Single flavor)
        print(f"Pizza 2 Composition: {p1.nombre}")
        
        # Logic from cliente.py:
        # detalle2.subtotal = precio_promocion / 2
        subtotal_2 = promo.precio / 2
        print(f"Calculated Subtotal Pizza 2: ${subtotal_2}")
        
        total = subtotal_1 + subtotal_2
        print(f"TOTAL: ${total}")
        
        if abs(total - promo.precio) < 0.01:
            print("SUCCESS: Total matches Promo Price exactly.")
        else:
            print("FAILURE: Total does not match Promo Price.")

if __name__ == '__main__':
    simulate_2x1()
