from app import create_app
from app.extensions import db
from app.models.tamano import Tamano
from app.models.categoria import Categoria
from app.models.producto import Producto, ProductoPrecio
from app.models.mesa import Mesa

app = create_app()

def seed_data():
    with app.app_context():
        # Clean specific tables if needed, or just add if missing
        # For this task, we'll just check if they exist
        
        # 1. Sizes
        sizes_data = [
            ('Ind', 'Individual'),
            ('Ch', 'Chica'),
            ('Md', 'Mediana'),
            ('Gd', 'Grande'),
            ('Fm', 'Familiar'),
            ('H4', 'H4 (Mega)')
        ]
        
        tamanos_map = {}
        for code, name in sizes_data:
            t = Tamano.query.filter_by(nombre=code).first()
            if not t:
                t = Tamano(nombre=code, descripcion=name)
                db.session.add(t)
            tamanos_map[code] = t
        
        # 2. Categories
        categories_data = ['Pizza', 'Bebida', 'Complemento']
        cats_map = {}
        for name in categories_data:
            c = Categoria.query.filter_by(nombre=name).first()
            if not c:
                c = Categoria(nombre=name)
                db.session.add(c)
            cats_map[name] = c
            
        db.session.commit() # Commit to get IDs
        
        # 3. Tables
        for i in range(1, 11):
            num = str(i)
            m = Mesa.query.filter_by(numero=num).first()
            if not m:
                m = Mesa(numero=num, disponible=True)
                db.session.add(m)
        
        # 4. Products & Prices
        # Pizza Hawaiana
        p_haw = Producto.query.filter_by(nombre='Hawaiana').first()
        if not p_haw:
            p_haw = Producto(nombre='Hawaiana', categoria=cats_map['Pizza'], descripcion='Piña y Jamon')
            db.session.add(p_haw)
            db.session.commit()
            
            # Prices for Hawaiana
            prices = [
                ('Ind', 80.0), ('Ch', 100.0), ('Md', 150.0),
                ('Gd', 200.0), ('Fm', 250.0), ('H4', 300.0)
            ]
            for size_code, price in prices:
                if size_code in tamanos_map:
                    pp = ProductoPrecio(producto=p_haw, tamano=tamanos_map[size_code], precio=price)
                    db.session.add(pp)

        # Pepperoni
        p_pep = Producto.query.filter_by(nombre='Pepperoni').first()
        if not p_pep:
            p_pep = Producto(nombre='Pepperoni', categoria=cats_map['Pizza'], descripcion='Clasica de Pepperoni')
            db.session.add(p_pep)
            db.session.commit()
            
            # Prices for Pepperoni
            prices = [
                ('Ind', 80.0), ('Ch', 100.0), ('Md', 150.0),
                ('Gd', 200.0), ('Fm', 250.0), ('H4', 300.0)
            ]
            for size_code, price in prices:
                if size_code in tamanos_map:
                    pp = ProductoPrecio(producto=p_pep, tamano=tamanos_map[size_code], precio=price)
                    db.session.add(pp)
        
        # Drink (Coca Cola)
        p_coca = Producto.query.filter_by(nombre='Coca Cola').first()
        if not p_coca:
            p_coca = Producto(nombre='Coca Cola', categoria=cats_map['Bebida'], descripcion='Refresco de cola')
            db.session.add(p_coca)
            db.session.commit()
            
            # Single price, no size (or use specific size?)
            # Let's say generic, using None as size
            pp = ProductoPrecio(producto_id=p_coca.id, tamano_id=None, precio=30.0)
            db.session.add(pp)
            
        # Complement (Alitas)
        p_wings = Producto.query.filter_by(nombre='Alitas').first()
        if not p_wings:
            p_wings = Producto(nombre='Alitas', categoria=cats_map['Complemento'], descripcion='10 piezas de alitas')
            db.session.add(p_wings)
            db.session.commit()
            
            pp = ProductoPrecio(producto_id=p_wings.id, tamano_id=None, precio=120.0)
            db.session.add(pp)

        # Complement (Spaghetti Horneado)
        p_spag_oven = Producto.query.filter_by(nombre='Spaghetti Horneado').first()
        if not p_spag_oven:
            # Check if old generic "Spaghetti" exists and rename/update it, or just create new
            old_spag = Producto.query.filter_by(nombre='Spaghetti').first()
            if old_spag:
                old_spag.nombre = 'Spaghetti Horneado'
                old_spag.descripcion = 'Spaghetti al horno con queso y 3 ingredientes a elegir'
                db.session.commit()
                p_spag_oven = old_spag
            else:
                p_spag_oven = Producto(nombre='Spaghetti Horneado', categoria=cats_map['Complemento'], descripcion='Spaghetti al horno con queso y 3 ingredientes a elegir')
                db.session.add(p_spag_oven)
                db.session.commit()
                pp = ProductoPrecio(producto_id=p_spag_oven.id, tamano_id=None, precio=80.0)
                db.session.add(pp)
                
        # Complement (Spaghetti Boloñesa)
        p_spag_bol = Producto.query.filter_by(nombre='Spaghetti a la Boloñesa').first()
        if not p_spag_bol:
            p_spag_bol = Producto(nombre='Spaghetti a la Boloñesa', categoria=cats_map['Complemento'], descripcion='Clásica salsa boloñesa con carne')
            db.session.add(p_spag_bol)
            db.session.commit()
            
            pp = ProductoPrecio(producto_id=p_spag_bol.id, tamano_id=None, precio=90.0) # Dummy price
            db.session.add(pp)

        # Complement (Gajos)
        p_wedges = Producto.query.filter_by(nombre='Gajos').first()
        if not p_wedges:
            p_wedges = Producto(nombre='Gajos', categoria=cats_map['Complemento'], descripcion='Papas gajo sazonadas')
            db.session.add(p_wedges)
            db.session.commit()
            
            pp = ProductoPrecio(producto_id=p_wedges.id, tamano_id=None, precio=60.0) # Dummy price
            db.session.add(pp)

        # Complement (Papas a la Francesa)
        p_fries = Producto.query.filter_by(nombre='Papas a la Francesa').first()
        if not p_fries:
            p_fries = Producto(nombre='Papas a la Francesa', categoria=cats_map['Complemento'], descripcion='Papas fritas corte francés')
            db.session.add(p_fries)
            db.session.commit()
            
            pp = ProductoPrecio(producto_id=p_fries.id, tamano_id=None, precio=60.0) # Dummy price
            db.session.add(pp)

        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_data()
