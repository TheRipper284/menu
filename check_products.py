from app import create_app
from app.models.producto import Producto
from app.models.categoria import Categoria

app = create_app()

with app.app_context():
    cat = Categoria.query.filter_by(nombre='Pizza').first()
    if not cat:
        print("ERROR: Category 'Pizza' not found!")
    else:
        print(f"Category 'Pizza' found with ID: {cat.id}")
        prods = Producto.query.filter_by(categoria_id=cat.id).all()
        print(f"Found {len(prods)} products in Pizza category:")
        for p in prods:
            print(f" - {p.nombre} (ID: {p.id})")
