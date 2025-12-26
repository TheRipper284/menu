from app import create_app, db
from app.models.inventario import Insumo

app = create_app()

def seed_inventory():
    with app.app_context():
        # Structure: Category -> List of (Name, is_contable)
        # based on image:
        # Palomita/Tick = No Contable (False)
        # Empty/Explicit = Contable (True)
        
        data = {
            'Carnes': [
                ('Queso', True), ('Jamon', True), ('Tocino', True), ('Pierna', True), 
                ('Salami', True), ('Chorizo', True), ('Peperoni', True), ('C.Pastor', True), 
                ('Lomo', True), ('Salchicha', True), ('S.Italiana', True), ('Pollo', True),
                ('Queso Crema', True), ('Crema', True)
            ],
            'Abarrotes': [
                ('Harina', True), ('A. Masa', True), ('Levadura', True), ('Aceite', True), 
                ('Frijoles', True), ('Atún', True), ('Elote', True), ('Chipotle', True), 
                ('PYC', False), # Palomita
                ('Aceitunas', True), 
                ('Pol. Chico', False), ('Pol. Grande', False), # Palomita
                ('Rajas', True), ('Sal', True), ('Mantequilla', True), 
                ('Azucar', True), ('Ajonjoli', False) # Palomita
            ],
            'Complementos': [
                ('Gajos', True), ('Alitas', True), ('P. Francesas', True), ('Spaguetti', True),
                ('Ader. Blanc', False), ('Ader. Rojo', False), # Palomita
                ('C. Alitas', True), ('C. Papas', True), ('C. Spaguetti', True), ('Nachos', False), # Palomita
                ('REF. LTS.', True), ('2 Lts. Sab.', True), ('2 Lts. Coc.', True), 
                ('Lata', True), ('Vidrio', True), ('Agua', True)
            ],
            'Cajas': [
                ('Cj. Individual', False), ('Cj. Chica', False), ('Cj. Mediana', False), 
                ('Cj. Grande', False), ('Cj. Familiar', False), ('Cj. H4', False), 
                ('Desechable', False), # Header? or Item? Assuming item or category. 
                ('Vaso/tapa #0', False), ('Popotes', False), ('Vaso', False), 
                ('Servilletas', False), ('Tenedor', False), 
                ('Papel Cebolla', False), ('Papel Cuadrado', False), 
                ('Bolsa Kg', False), ('Bolsa de. Asa', False)
            ],
            'Salsa': [
                ('SOB. Valent.', False), ('SOB. Catsup', False), ('SOB. Mayon', False), ('SOB. Tones', False),
                ('GAL. Catsup', True), ('GAL. Inglesa', True), ('LTS. Habane', True), ('BOT. Tones', True),
                ('GAL. Mayon', True), ('ADER. Nachos', True), ('Inglesa P Mesa', True), 
                ('Tabasco', True), ('Valentina p Mesa', True)
            ],
            'Verdes': [
                ('Piña', False), # Explicit "no contable"
                ('Champiñon', False), ('P.V', False), # Palomita
                ('Aguacate', False), ('Jitomate', False), ('Cebolla', False), ('Cuares', False) # Palomita
            ],
            'Higiene': [
                ('Bobinas', True), ('Sanitas', True), ('Cloro', False), ('Fabuloso', False), 
                ('Detergent', True), ('B. Negra Ch', False), ('B. Negra Gde', False), ('Shampoo', True)
            ]
        }

        print("Seeding Advanced Inventory...")
        for cat, items in data.items():
            for name, is_contable in items:
                existing = Insumo.query.filter_by(nombre=name).first()
                if existing:
                    # Update status if exists
                    existing.es_contable = is_contable
                    existing.categoria = cat 
                    # If not contable, usually infinite stock from logic perspective, but we use 'disponible' flag
                else:
                    insumo = Insumo(
                        nombre=name, 
                        categoria=cat, 
                        medida='Unidad' if not is_contable else 'Kg/Lts', # Guess
                        cantidad_actual=10.0, 
                        limite_alerta=2.0,
                        es_contable=is_contable,
                        disponible=True
                    )
                    db.session.add(insumo)
        
        db.session.commit()
        print("Inventory Updated Successfully!")

if __name__ == '__main__':
    seed_inventory()
