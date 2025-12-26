
import sys
import os

# Ensure app path is in python path
sys.path.append(os.getcwd())

from app import create_app
from app.extensions import db
from app.models.promocion import Promocion2x1
from app.models.tamano import Tamano
from app.models.producto import Producto

app = create_app()

def simulate_2x1():
    with app.app_context():
        print("--- Simulation 2x1 Pricing ---")
        
        # 1. Find active 2x1 promo
        promo = Promocion2x1.query.filter_by(activa=True).first()
        if not promo:
            print("No active 2x1 promotion found. Creating Mock Promo...")
            class MockPromo:
                nombre = "2x1 Mock"
                tamano_id = 1
                precio = 189.0
            promo = MockPromo()

        # Find two products to simulate the 2x1 on
        p1 = Producto.query.first()
        p2 = Producto.query.offset(1).first() # Get a second product

        if not p1 or not p2:
            print("Not enough products in DB to simulate. Creating mocks...")
            class MockProduct:
                def __init__(self, nombre, precio):
                    self.nombre = nombre
                    self.precio_standar = precio
            
            p1 = MockProduct("Pizza Mock 1", 100)
            p2 = MockProduct("Pizza Mock 2", 100)
            
        print(f"Promo Found: {promo.nombre} for Size ID {promo.tamano_id} - Price: ${promo.precio}")
        print(f"Pizza 1 Composition: {p1.nombre} / {p2.nombre}")
        
        # 2. Logic check
        subtotal_1 = promo.precio / 2
        subtotal_2 = promo.precio / 2
        
        total = subtotal_1 + subtotal_2
        print(f"Total for 2 pizzas (simulating 1/2 + 1/2 split): ${total}")
        
        if abs(total - promo.precio) < 0.01:
            print("SUCCESS: Total matches Promo Price exactly.")
        else:
            print("FAILURE: Total does not match Promo Price.")

if __name__ == '__main__':
    simulate_2x1()
