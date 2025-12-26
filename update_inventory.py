from app import create_app, db
from app.models.inventario import Insumo

app = create_app()

def update_config():
    with app.app_context():
        # User request: "nada mas deja gestion de insumos para ref .lts complementos"
        # Interpretation: Only 'Complementos' (which includes Ref Lts in our seed) should be Countable.
        # Everything else (Carnes, Abarrotes, Cajas, Salsa, Verdes, Higiene) -> Not Countable (Toggle only).
        
        # 1. Categories to make NOT CONTABLE
        non_contable_cats = ['Carnes', 'Abarrotes', 'Cajas', 'Salsa', 'Verdes', 'Higiene']
        
        print("Disabling stock tracking for:", non_contable_cats)
        Insumo.query.filter(Insumo.categoria.in_(non_contable_cats)).update({Insumo.es_contable: False}, synchronize_session=False)
        
        # 2. 'Complementos' - Keep Countable (except those with Palomita in image)
        # In our previous seed, we already flagged some as False (Adererezos, Nachos). 
        # We just need to ensure the rest ARE True.
        # List of items in Complementos that SHOULD be countable (based on having NO palomita):
        # Gajos, Alitas, P. Francesas, Spaguetti, C. Alitas, C. Papas, C. Spaguetti, 2 Lts..., Lata, Vidrio, Agua
        
        # Actually, since we only updated the other cats to False, Complementos remains as seeded.
        # But we should double check "REF. LTS." header. It shouldn't be an item.
        
        header = Insumo.query.filter_by(nombre='REF. LTS.').first()
        if header:
            print("Removing header item 'REF. LTS.'")
            db.session.delete(header)
            
        db.session.commit()
        print("Configuration updated. Only Complements/Drinks are tracked by quantity now.")

if __name__ == '__main__':
    update_config()
