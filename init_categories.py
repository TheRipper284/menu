from app import create_app
from app.extensions import db
from app.models.categoria import Categoria
from app.models.producto import Producto

def init_categories_and_products():
    app = create_app()
    with app.app_context():
        # 1. Initialize Categories
        categories = ["Pizza", "Complemento", "Bebida"]
        cat_objs = {}
        for cat_name in categories:
            existing = Categoria.query.filter(Categoria.nombre.ilike(cat_name)).first()
            if not existing:
                print(f"Creating category: {cat_name}")
                new_cat = Categoria(nombre=cat_name)
                db.session.add(new_cat)
                db.session.flush()
                cat_objs[cat_name.lower()] = new_cat
            else:
                print(f"Category already exists: {existing.nombre}")
                cat_objs[cat_name.lower()] = existing
        
        db.session.commit()

        # 2. Initialize Products (Complements)
        complements = [
            "Papas Francesas", 
            "Gajos", 
            "Alitas", 
            "Spaghuetti horneado", 
            "Spaghuetti a la boloñesa"
        ]
        
        comp_cat = cat_objs['complemento']
        
        for comp_name in complements:
            existing_prod = Producto.query.filter(Producto.nombre.ilike(comp_name)).first()
            if not existing_prod:
                print(f"Creating product: {comp_name}")
                new_prod = Producto(
                    nombre=comp_name,
                    categoria_id=comp_cat.id,
                    descripcion=f"Delicioso {comp_name}"
                )
                db.session.add(new_prod)
            else:
                print(f"Product already exists: {existing_prod.nombre}")
        
        db.session.commit()
        print("Done!")

if __name__ == "__main__":
    init_categories_and_products()
