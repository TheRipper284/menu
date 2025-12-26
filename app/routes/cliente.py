"""
Módulo de Rutas para Cliente
=============================
Maneja todo el flujo del cliente desde la bienvenida hasta el cobro.
Incluye: selección de productos, personalización, resumen y seguimiento.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.extensions import db, socketio
from app.models.pedido import Pedido
from app.models.pedido_detalle import PedidoDetalle
from app.models.producto import Producto, ProductoPrecio
from app.models.tamano import Tamano
from app.models.categoria import Categoria
from app.models.mesa import Mesa
from app.models.promocion import Promocion2x1, PromocionCombinada
from app.utils import group_order_items
from datetime import datetime

cliente_bp = Blueprint('cliente', __name__)

# ============================================
# RUTAS PRINCIPALES DEL CLIENTE
# ============================================

@cliente_bp.route('/')
def index():
    """Redirige a la página de bienvenida"""
    return redirect(url_for('cliente.welcome_form'))

@cliente_bp.route('/welcome')
def welcome_form():
    """Página de bienvenida - Selección de tipo de pedido"""
    return render_template('landing.html')

@cliente_bp.route('/start', methods=['POST'])
def start_order():
    """Inicia un nuevo pedido o continúa con uno existente"""
    tipo = request.form.get('tipo')  # MESA, LLEVAR, MIXTO
    identificador = request.form.get('identificador')  # Numero de mesa o Nombre cliente
    
    # Verificar si ya hay un pedido abierto para esta sesión/mesa
    pedido_existente = None
    if tipo in ['MESA', 'MIXTO']:
        # Buscar pedido abierto para esta mesa
        mesa = Mesa.query.filter_by(numero=identificador).first()
        if mesa:
            pedido_existente = Pedido.query.filter(
                Pedido.mesa_id == mesa.id,
                Pedido.total_calculado > 0, # Solo si tiene consumo (opcional, según negocio)
                Pedido.estado.in_(['ABIERTA', 'EN_PROCESO', 'SERVIDA'])
            ).first()
    
    if pedido_existente:
        # Reutilizar pedido existente (cuenta abierta)
        session['pedido_id'] = pedido_existente.id
        flash("Continuando con tu cuenta abierta", 'success')
    else:
        # Crear nuevo pedido
        nuevo_pedido = Pedido(tipo_pedido=tipo, estado='ABIERTA')
        if tipo in ['MESA', 'MIXTO']:
            nuevo_pedido.cliente_nombre = f"Mesa {identificador}"
            # Intentar vincular con mesa si existe
            mesa = Mesa.query.filter_by(numero=identificador).first()
            if mesa:
                nuevo_pedido.mesa_id = mesa.id
                mesa.disponible = False
        else:
            nuevo_pedido.cliente_nombre = identificador
        
        db.session.add(nuevo_pedido)
        db.session.commit()
        session['pedido_id'] = nuevo_pedido.id
    
    # Force flow: Size -> Specialty -> Extras
    return redirect(url_for('cliente.select_size'))

@cliente_bp.route('/select_size')
def select_size():
    """Muestra opciones de tamaños disponibles"""
    tamanos = Tamano.query.all()
    return render_template('select_size.html', tamanos=tamanos)

@cliente_bp.route('/select_size', methods=['POST'])
def save_size():
    """
    Guarda el tamaño seleccionado en sesión
    Limpia datos de promociones anteriores
    """
    tamano_id = request.form.get('tamano_id')
    
    session['current_size_id'] = tamano_id
    # Limpiar datos de promociones anteriores
    session.pop('usar_promocion_2x1', None)
    session.pop('promocion_combinada_id', None)
    
    return redirect(url_for('cliente.select_specialty'))

@cliente_bp.route('/select_specialty')
def select_specialty():
    # Only Pizzas
    cat_pizza = Categoria.query.filter_by(nombre='Pizza').first()
    if cat_pizza:
        # Single query to get all pizzas, reuse for both especialidades and all_pizzas
        especialidades = Producto.query.filter_by(categoria_id=cat_pizza.id).all()
        all_pizzas = especialidades  # Reuse the same list
    else:
        especialidades = []
        all_pizzas = []

    # Get current size to control Mitad 2 visibility and Crust Price
    size_id = session.get('current_size_id')
    current_tamano = Tamano.query.get(size_id) if size_id else None
    
    orilla_price = current_tamano.precio_orilla if current_tamano else 0

    return render_template('select_specialty.html', 
                         especialidades=especialidades, 
                         current_tamano=current_tamano,
                         orilla_price=orilla_price)


@cliente_bp.route('/select_specialty', methods=['POST'])
def save_specialty():
    producto_id = request.form.get('producto_id')
    wants_orilla = request.form.get('orilla_rellena') == 'on'
    notas = request.form.get('notas')
    
    if notas:
        notas = notas[:200]
    
    size_id = session.get('current_size_id')
    pedido_id = session.get('pedido_id')

    if not pedido_id:
        flash("Su sesión ha expirado o no hay un pedido activo. Por favor inicie de nuevo.", 'error')
        return redirect(url_for('cliente.index'))

    if not size_id:
        flash("No se ha seleccionado un tamaño. Por favor inicie de nuevo.", 'error')
        return redirect(url_for('cliente.select_size'))

    # Validate Pedido exists
    if not Pedido.query.get(pedido_id):
        session.pop('pedido_id', None)
        flash("El pedido ha sido cancelado o eliminado. Inicie uno nuevo.", 'error')
        return redirect(url_for('cliente.index'))
    
    # Get Price
    precio_obj = ProductoPrecio.query.filter_by(producto_id=producto_id, tamano_id=size_id).first()
    
    if not precio_obj:
        flash("Error: Precio no encontrado para la especialidad seleccionada", 'error')
        return redirect(url_for('cliente.select_specialty'))

    final_price = precio_obj.precio

    # Handle Orilla Extra
    extra_orilla = 0
    if wants_orilla:
        tamano = Tamano.query.get(size_id)
        extra_orilla = tamano.precio_orilla if tamano else 0

    # Create Detail (sin mitad 2)
    detalle = PedidoDetalle(
        pedido_id=pedido_id,
        producto_precio_id=precio_obj.id,
        mitad_2_producto_id=None,
        subtotal=final_price + extra_orilla,
        cantidad=1,
        orilla_rellena=wants_orilla,
        notas=notas
    )
    db.session.add(detalle)
    db.session.commit()
    
    # Skip separate extras step, go straight to complements query
    return redirect(url_for('cliente.ask_complemento'))

# Routes select_pizza_extras and save_pizza_extras removed as they are now merged into select_specialty

@cliente_bp.route('/ask_complemento')
def ask_complemento():
    return render_template('ask_complemento.html')

@cliente_bp.route('/ask_bebida')
def ask_bebida():
    return render_template('ask_bebida.html')

@cliente_bp.route('/resumen')
def resumen():
    pedido_id = session.get('pedido_id')
    pedido = Pedido.query.get(pedido_id)
    
    # Agrupar items similares usando utilidad
    grouped_items = group_order_items(pedido.detalles)
    
    return render_template('resumen.html', pedido=pedido, grouped_items=grouped_items)

@cliente_bp.route('/delete_detalle/<int:detalle_id>')
def delete_detalle(detalle_id):
    detalle = PedidoDetalle.query.get_or_404(detalle_id)
    pedido_id = session.get('pedido_id')
    
    # Verify this detail belongs to the current order
    if detalle.pedido_id == pedido_id:
        db.session.delete(detalle)
        db.session.commit()
        flash('Item eliminado del pedido', 'success')
    else:
        flash('No tiene permiso para eliminar este item', 'error')
    
    return redirect(url_for('cliente.resumen'))

@cliente_bp.route('/confirm_batch', methods=['POST'])
def confirm_batch():
    pedido_id = session.get('pedido_id')
    if pedido_id:
        pedido = Pedido.query.get(pedido_id)
        # Marcar pedido como EN_PROCESO (directo a cocina)
        pedido.estado = 'EN_PROCESO'
        # Marcar todos los detalles como PENDIENTE para cocina
        for detalle in pedido.detalles:
            detalle.estado = 'PENDIENTE'
        db.session.commit()
        socketio.emit('data_update')
    return redirect(url_for('cliente.wait_screen'))

@cliente_bp.route('/wait')
def wait_screen():
    pedido_id = session.get('pedido_id')
    if not pedido_id:
        flash("No hay un pedido activo", 'error')
        return redirect(url_for('cliente.welcome_form'))
    
    pedido = Pedido.query.get(pedido_id)
    if not pedido:
        flash("El pedido no existe", 'error')
        return redirect(url_for('cliente.welcome_form'))
    
    # Obtener todas las categorías para el menú
    categorias = Categoria.query.all()
    
    # Agrupar items similares usando utilidad
    grouped_items = group_order_items(pedido.detalles)
    
    return render_template('wait.html', pedido=pedido, categorias=categorias, grouped_items=grouped_items)

@cliente_bp.route('/cerrar_cuenta/<int:pedido_id>')
def cerrar_cuenta(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    pedido_id_session = session.get('pedido_id')
    
    # Verificar que el pedido pertenece a la sesión
    if pedido_id != pedido_id_session:
        flash("No tiene permiso para cerrar esta cuenta", 'error')
        return redirect(url_for('cliente.wait_screen'))
    
    # Calcular total real
    real_total = sum(d.subtotal * d.cantidad for d in pedido.detalles)
    pedido.total = real_total
    pedido.estado = 'PAGADA'
    pedido.metodo_pago = 'EFECTIVO'  # Por defecto, puede cambiarse en admin
    pedido.fecha_pago = datetime.utcnow()
    
    if pedido.mesa:
        pedido.mesa.disponible = True
        
    db.session.commit()
    socketio.emit('data_update')
    
    flash("Cuenta cerrada exitosamente. ¡Gracias por su visita!", 'success')
    session.pop('pedido_id', None)
    return redirect(url_for('cliente.welcome_form'))

@cliente_bp.route('/category/<int:id>')
def show_category(id):
    category = Categoria.query.get_or_404(id)
    products = Producto.query.filter_by(categoria_id=id).all()
    
    # Other categories for nav
    other_categories = Categoria.query.filter(Categoria.id != id).all()
    
    products_by_section = {}
    if category.nombre == "Pizza":
        # Group logic (assuming sections are defined somewhere or custom logic)
        # For now, let's group by "Especialidades Henries", "Clásicos", etc if we had a column.
        # Since we don't have a specific column for section yet, we might use strict naming or just put all in one.
        # User snippet implies sections. I'll mock sections or put all in "Clásicas" if no metadata.
        # Check if products have metadata. Since I just added ingredients/ml/grams, I don't have sections.
        # I'll put all in one section for now to match template structure.
        products_by_section['all'] = {'name': 'Nuestras Pizzas', 'products': []}

    enhanced_products = []
    all_pizzas = []  # Will be populated with enhanced products for Pizza category
    for p in products:
        # Dictionary representation for template logic
        p_dict = {
            'id': p.id,
            'nombre': p.nombre,
            'imagen_url': p.imagen_url,
            'ingredientes': p.ingredientes,
            'ml': p.ml,
            'grams': p.grams,
            'image': url_for('static', filename='uploads/' + p.imagen_url) if p.imagen_url else None,
            'desc': p.descripcion,
            'prices': {}
        }
        
        # Get prices
        precios = ProductoPrecio.query.filter_by(producto_id=p.id).all()
        for pr in precios:
            t_name = pr.tamano.nombre.lower() if pr.tamano else 'std'
            # Map DB size names to template keys
            key_map = {'ind': 'individual', 'ch': 'chica', 'md': 'mediana', 'gd': 'grande', 'fm': 'grande', 'h4': 'h4'}
            # 'std' for drinks/others
            key = key_map.get(t_name, t_name)
            p_dict['prices'][key] = pr.precio
            
        enhanced_products.append(p_dict)
        
        if category.nombre == "Pizza":
            products_by_section['all']['products'].append(p_dict)
            all_pizzas.append(p_dict)  # Add to all_pizzas for second half selector

    if category.nombre == "Pizza":
        return render_template('show_category.html', 
                             category=category, 
                             products_by_section=products_by_section,
                             other_categories=other_categories,
                              all_pizzas=all_pizzas,
                             mesa_num=session.get('mesa_id', 1),
                             next_step_url=url_for('cliente.ask_complemento'))
    elif category.nombre == "Complemento":
        # Para spaghetti necesitamos las pizzas como ingredientes
        cat_pizza = Categoria.query.filter_by(nombre='Pizza').first()
        all_pizzas = []
        if cat_pizza:
            pizzas = Producto.query.filter_by(categoria_id=cat_pizza.id).all()
            all_pizzas = [{'id': p.id, 'nombre': p.nombre} for p in pizzas]
        
        return render_template('show_category.html', 
                             category=category, 
                             products=enhanced_products,
                             other_categories=other_categories,
                             all_pizzas=all_pizzas,
                             mesa_num=session.get('mesa_id', 1),
                             next_step_url=url_for('cliente.ask_bebida'))
    elif category.nombre == "Bebida":
        return render_template('show_category.html', 
                             category=category, 
                             products=enhanced_products,
                             other_categories=other_categories,
                             mesa_num=session.get('mesa_id', 1),
                             next_step_url=url_for('cliente.resumen'),
                             is_last_step=True)
    else:
        return render_template('show_category.html', 
                             category=category, 
                             products=enhanced_products,
                             other_categories=other_categories,
                             mesa_num=session.get('mesa_id', 1))

@cliente_bp.route('/select_complemento')
def select_complemento():
    cat = Categoria.query.filter_by(nombre='Complemento').first()
    if cat:
        return redirect(url_for('cliente.show_category', id=cat.id))
    return redirect(url_for('cliente.ask_bebida'))

@cliente_bp.route('/select_bebida')
def select_bebida():
    cat = Categoria.query.filter_by(nombre='Bebida').first()
    if cat:
        return redirect(url_for('cliente.show_category', id=cat.id))
    return redirect(url_for('cliente.resumen'))

@cliente_bp.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    pid = request.form.get('product_id')
    qty = int(request.form.get('quantity', 1))
    size = request.form.get('size')
    orilla_queso = request.form.get('orilla_queso') == '1'
    opcion_sabor = request.form.get('opcion_sabor')  # Para alitas y gajos
    ingredientes_extra = request.form.get('ingredientes_extra')  # Para spaghetti (comma-separated)
    nota = request.form.get('nota')  # Nota/cambio para complementos

    pedido_id = session.get('pedido_id')
    if not pedido_id:
        return jsonify(success=False, message="Sesión expirada")

    try:
        # Map size string to DB name
        size_map = {'individual': 'Ind', 'chica': 'Ch', 'mediana': 'Md', 'grande': 'Gd', 'h4': 'H4'}
        db_size_name = size_map.get(size)
        
        tamano_obj = None
        if db_size_name:
            tamano_obj = Tamano.query.filter(Tamano.nombre.ilike(db_size_name)).first()
        
        # Get price
        pp = None
        if tamano_obj:
            pp = ProductoPrecio.query.filter_by(producto_id=pid, tamano_id=tamano_obj.id).first()
        else:
            pp = ProductoPrecio.query.filter_by(producto_id=pid).first()

        if not pp:
            return jsonify(success=False, message="Precio no encontrado")

        price = pp.precio
        
        extra_orilla = 0
        if orilla_queso and tamano_obj:
            extra_orilla = tamano_obj.precio_orilla or 0
        
        # Preparar notas combinadas
        notas_final = None
        if nota:
            notas_final = nota[:200]
        
        # Create Detalle
        det = PedidoDetalle(
            pedido_id=pedido_id,
            producto_precio_id=pp.id,
            mitad_2_producto_id=None,
            cantidad=qty,
            subtotal=price + extra_orilla,
            orilla_rellena=orilla_queso,
            notas=notas_final,
            opcion_sabor=opcion_sabor,
            ingredientes_extra=ingredientes_extra
        )
        db.session.add(det)
        db.session.commit()
        
        # Get count
        count = PedidoDetalle.query.filter_by(pedido_id=pedido_id).count()
        return jsonify(success=True, message="Producto agregado", cart_count=count)
    except Exception as e:
        return jsonify(success=False, message=str(e))
