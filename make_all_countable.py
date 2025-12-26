from app import create_app, db
from app.models.inventario import Insumo

app = create_app()

def make_all_countable():
    with app.app_context():
        print("Updating all Insumos to be COUNTABLE...")
        
        # 1. Update all to es_contable = True
        # 2. Set default alert limit to 4.0 (User asked for 3-4)
        
        # Using bulk update for efficiency
        Insumo.query.update({
            Insumo.es_contable: True,
            Insumo.limite_alerta: 4.0
        })
        
        db.session.commit()
        print("All items are now countable. Alert limit set to 4.")

if __name__ == '__main__':
    make_all_countable()
