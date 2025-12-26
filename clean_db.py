from app import create_app, db
from app.models.pedido import Pedido
from app.models.pedido_detalle import PedidoDetalle
from app.models.log import InventoryLog

app = create_app()

def clean_database():
    with app.app_context():
        print("Cleaning transactional data...")
        
        # Delete in order of dependency
        num_detalles = PedidoDetalle.query.delete()
        num_pedidos = Pedido.query.delete()
        
        # Check if InventoryLog table exists (it might be dropped or empty if we removed logic, but model exists)
        try:
            num_logs = InventoryLog.query.delete()
        except:
            num_logs = 0
            
        db.session.commit()
        
        print(f"Deleted {num_detalles} Order Details.")
        print(f"Deleted {num_pedidos} Orders.")
        print(f"Deleted {num_logs} Logs.")
        print("Database Cleaned! (Products, Users, and Tables preserved)")

if __name__ == '__main__':
    clean_database()
