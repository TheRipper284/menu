from app import create_app, db
from app.models.inventario import Insumo

app = create_app()

def align_inventory():
    with app.app_context():
        # True = Contable (Stock)
        # False = No Contable (Palomita/Toggle)
        
        inventory_map = {
            'Carnes': {
                'Queso': True, 'Jamón': True, 'Tocino': True, 'Pierna': True, 'Salami': True, 
                'Chorizo': True, 'Peperoni': True, 'C.Pastor': True, 'Lomo': True, 
                'Salchicha': True, 'S.Italiana': True, 'Pollo': True, 'Queso Crema': True, 'Crema': True
            },
            'Abarrotes': {
                'Harina': True, 'A. Masa': True, 'Levadura': True, 'Aceite': True, 'Frijoles': True,
                'Atún': True, 'Elote': True, 'Chipotle': True, 
                'PYC': False, 'Aceitunas': True, 'Pol. Chico': False, 'Pol. Grande': False,
                'Rajas': True, 'Sal': True, 'Mantequilla': True, 'Azucar': True, 'Ajonjoli': False
            },
            'Complementos': {
                'Gajos': True, 'Alitas': True, 'P. Francesas': True, 'Spaguetti': True,
                'Ader. Blanc': False, 'Ader. Rojo': False, 
                'C. Alitas': True, 'C. Papas': True, 'C. Spaguetti': True, 'Nachos': False,
                'REF. LTS.': None, # DELETE
                '2 Lts. Sab.': True, '2 Lts. Coc.': True, 'Lata': True, 'Vidrio': True, 'Agua': True
            },
            'Cajas': {
                # Image shows ALL have palomita
                'CJ. Individual': False, 'CJ. Chica': False, 'CJ. Mediana': False, 
                'CJ. Grande': False, 'CJ. Familiar': False, 'CJ. H4': False, 
                'Desechable': False, 'Vaso/tapa #0': False, 'Popotes': False, 
                'Vaso': False, 'Servilletas': False, 'Tenedor': False, 
                'Papel Cebolla': False, 'Papel Cuadrado': False, 'Bolsa Kg': False, 'Bolsa de. Asa': False
            },
            'Salsa': {
                # Sobres are palomita
                'SOB. Valent.': False, 'SOB. Catsup': False, 'SOB. Mayon': False, 'SOB. Tones': False,
                'GAL. Catsup': True, 'GAL. Inglesa': True, 'LTS. Habane': True, 'BOT. Tones': True,
                'GAL. Mayon': True, 'ADER. Nachos': True, 'Inglesa P Mesa': True, 
                'Tabasco': True, 'Valentina p Mesa': True
            },
            'Verdes': {
                # Piña is explicitly "no contable". Others have palomita. So ALL False.
                'Piña': False, 'Champiñon': False, 'P.V': False, 'Aguacate': False, 
                'Jitomate': False, 'Cebolla': False, 'Cuares': False
            },
            'Higiene': {
                'Bobinas': True, 'Sanitas': True, 'Cloro': False, 'Fabuloso': False, 
                'Detergent': True, 'B. Negra Ch': False, 'B. Negra Gde': False, 'Shampoo': True
            }
        }
        
        print("Aligning Inventory...")
        
        # 1. Remove "REF. LTS." if exists (it was a header)
        Insumo.query.filter_by(nombre='REF. LTS.').delete()
        
        # 2. Update logic
        for cat, items in inventory_map.items():
            for name, is_contable in items.items():
                if is_contable is None: continue # Skip ignored items
                
                # Check fuzzy match or exact match
                # Use .like or ilike? Just simple checks first to match the names I seeded earlier.
                # Assuming names were seeded correctly from previous script. 
                # Note: 'Jamón' has accent in my map, check DB.
                
                db_item = Insumo.query.filter(Insumo.nombre.ilike(name)).first()
                if db_item:
                    db_item.categoria = cat
                    db_item.es_contable = is_contable
                    # If turning to contable, ensure it has default measure? No, just keep as is.
                else:
                    # Create if missing? (Should be there from seed)
                    print(f"Adding missing item: {name}")
                    new_item = Insumo(
                        nombre=name,
                        categoria=cat,
                        medida='Unidad' if not is_contable else 'Kg/Lts',
                        es_contable=is_contable,
                        disponible=True
                    )
                    db.session.add(new_item)
        
        db.session.commit()
        print("Inventory Alignment Complete!")

if __name__ == '__main__':
    align_inventory()
