"""
Módulo de Rutas para Administración
===================================
Maneja todas las funciones administrativas:
- Dashboard con pedidos y cuentas
- Gestión de productos, categorías, mesas
- Aplicación de descuentos
- División de cuentas
- Cobro de pedidos
- Reportes de ventas
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash, send_file
from flask_login import login_required, current_user
from app.models.pedido import Pedido
from app.models.pedido_detalle import PedidoDetalle
from app.models.producto import Producto, ProductoPrecio
from app.models.categoria import Categoria
from app.models.tamano import Tamano
from app.models.mesa import Mesa
from app.models.promocion import Promocion2x1, PromocionCombinada
from app.extensions import db, socketio
from app.utils import group_order_items
import qrcode
import io
from datetime import datetime
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

# --- INVENTARIO ---
@admin_bp.route('/mesas')
@login_required
def list_mesas():
    mesas = Mesa.query.order_by(Mesa.numero).all()
    # Check status logic could be here if "disponible" isn't enough, 
    # but we will rely on Pedido status updates to toggle 'disponible' or just check active orders here?
    # User said: "el admin puda ver si esta en uso o disponible"
    # A robust way is: Table is occupied if there is a Pedido with mesa_id=X and status in [ABIERTA, PENDIENTE, EN_PROCESO, SERVIDA].
    # Only status [PAGADA, CANCELADA] frees the table.
    
    # Let's attach this status dynamically for display
    # Let's attach this status dynamically for display
    mesas_data = []
    for m in mesas:
        active_order = Pedido.query.filter(
            Pedido.mesa_id == m.id,
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).first()
        # Create a dict to ensure is_occupied is definitely accessible
        mesas_data.append({
            'mesa': m,
            'is_occupied': active_order is not None
        })
        
    return render_template('admin_mesas.html', mesas=mesas_data)

@admin_bp.route('/mesas/add', methods=['POST'])
@login_required
def add_mesa():
    numero = request.form.get('numero')
    if numero:
        existing = Mesa.query.filter_by(numero=numero).first()
        if existing:
            flash(f'La mesa {numero} ya existe.', 'error')
        else:
            mesa = Mesa(numero=numero)
            db.session.add(mesa)
            db.session.commit()
            flash(f'Mesa {numero} agregada.', 'success')
    return redirect(url_for('admin.list_mesas'))

@admin_bp.route('/mesas/delete/<int:mesa_id>')
@login_required
def delete_mesa(mesa_id):
    mesa = Mesa.query.get_or_404(mesa_id)
    try:
        db.session.delete(mesa)
        db.session.commit()
        flash('Mesa eliminada.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('No se puede eliminar la mesa (probablemente tiene historial de pedidos).', 'error')
    return redirect(url_for('admin.list_mesas'))

@admin_bp.route('/mesas/qr/<int:mesa_id>')
@login_required
def generate_qr(mesa_id):
    mesa = Mesa.query.get_or_404(mesa_id)
    # URL to encode: http://<host>/mesa/<id>
    # Since we are local, we can use request.host_url
    # BUT for real scanning, this needs to be an IP reachable by phone, or localhost if testing on same machine.
    # We will use the relative path or fully qualified if possible.
    # For dev: http://{local_ip}:5000/mesa/{id}
    
    # We'll just encode the URL provided by url_for with _external=True
    qr_url = url_for('mesa.scan_qr', mesa_id=mesa.id, _external=True)
    
    img = qrcode.make(qr_url)
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    
    return send_file(buf, mimetype='image/png', as_attachment=False, download_name=f'qr_mesa_{mesa.numero}.png')

# ============================================
# FUNCIONES AUXILIARES
# ============================================

# Logic moved to app.utils.group_order_items

# ============================================
# RUTAS PRINCIPALES DE ADMINISTRACIÓN
# ============================================

@admin_bp.route('/')
@login_required
def dashboard():
    """
    Dashboard principal del administrador
    
    Muestra:
    - Pedidos pendientes (PENDIENTE): Esperando aceptación
    - Cuentas abiertas (EN_PROCESO/SERVIDA): Listas para cobrar
    
    Los items se agrupan automáticamente para mejor visualización.
    """
    # Pedidos pendientes (esperando aceptación)
    pedidos_pendientes = Pedido.query.filter_by(estado='PENDIENTE').all()
    
    # Cuentas abiertas (en cocina o listas para cobrar)
    pedidos_activos = Pedido.query.filter(Pedido.estado.in_(['EN_PROCESO', 'SERVIDA'])).all()
    
    # Agrupar items similares para cada pedido
    pendientes_grouped = {p.id: group_order_items(p.detalles) for p in pedidos_pendientes}
    activos_grouped = {p.id: group_order_items(p.detalles) for p in pedidos_activos}
    
    return render_template('admin_dashboard.html', 
                         pendientes=pedidos_pendientes, 
                         activos=pedidos_activos,
                         pendientes_grouped=pendientes_grouped,
                         activos_grouped=activos_grouped)

@admin_bp.route('/aceptar/<int:pedido_id>')
@login_required
def aceptar_pedido(pedido_id):
    """
    Acepta un pedido pendiente y lo envía a cocina
    Cambia estado de PENDIENTE a EN_PROCESO
    """
    pedido = Pedido.query.get_or_404(pedido_id)
    # Calculate Total when accepting (locking price)
    pedido.total = pedido.total_calculado
    pedido.estado = 'EN_PROCESO'
    
    # Logic removed per user request (No deduction)
    
    db.session.commit()
    socketio.emit('data_update')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/cobrar/<int:pedido_id>', methods=['POST'])
@login_required
def cobrar_pedido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    metodo = request.form.get('metodo_pago')
    
    # Usar total_calculado que ya aplica descuentos
    pedido.total = pedido.total_calculado
    
    pedido.estado = 'PAGADA'
    pedido.metodo_pago = metodo
    pedido.fecha_pago = datetime.utcnow()
    
    if pedido.mesa:
        pedido.mesa.disponible = True
        
    db.session.commit()
    socketio.emit('data_update')
    flash(f"Pedido {pedido.id} cobrado con {metodo}", "success")
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/pedido/<int:pedido_id>/descuento', methods=['POST'])
@login_required
def aplicar_descuento(pedido_id):
    """Aplicar descuento a un pedido"""
    pedido = Pedido.query.get_or_404(pedido_id)
    
    tipo_descuento = request.form.get('tipo_descuento')  # 'porcentaje' o 'monto'
    valor = request.form.get('valor', type=float)
    
    if tipo_descuento == 'porcentaje':
        if valor < 0 or valor > 100:
            flash('El descuento porcentual debe estar entre 0 y 100.', 'error')
            return redirect(url_for('admin.dashboard'))
        pedido.descuento_porcentaje = valor
        pedido.descuento_monto = 0
    elif tipo_descuento == 'monto':
        if valor < 0:
            flash('El descuento no puede ser negativo.', 'error')
            return redirect(url_for('admin.dashboard'))
        pedido.descuento_monto = valor
        pedido.descuento_porcentaje = 0
    else:
        # Quitar descuento
        pedido.descuento_porcentaje = 0
        pedido.descuento_monto = 0
    
    db.session.commit()
    socketio.emit('data_update')
    flash('Descuento aplicado correctamente.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/pedido/<int:pedido_id>/dividir', methods=['POST'])
@login_required
def dividir_cuenta(pedido_id):
    """Dividir una cuenta en múltiples pedidos"""
    pedido = Pedido.query.get_or_404(pedido_id)
    
    # Obtener IDs de detalles a dividir
    detalles_ids = request.form.getlist('detalles_ids')
    
    if not detalles_ids:
        flash('Debes seleccionar al menos un item para dividir.', 'error')
        return redirect(url_for('admin.dashboard'))
    
    # Crear nuevo pedido dividido
    nuevo_pedido = Pedido(
        mesa_id=pedido.mesa_id,
        tipo_pedido=pedido.tipo_pedido,
        cliente_nombre=f"{pedido.cliente_nombre} - División",
        estado='ABIERTA',
        mesero_id=pedido.mesero_id,
        es_cuenta_dividida=True,
        pedido_padre_id=pedido.id
    )
    db.session.add(nuevo_pedido)
    db.session.flush()  # Para obtener el ID
    
    # Mover detalles seleccionados al nuevo pedido
    for detalle_id in detalles_ids:
        detalle = PedidoDetalle.query.get(detalle_id)
        if detalle and detalle.pedido_id == pedido.id:
            detalle.pedido_id = nuevo_pedido.id
    
    # Marcar pedido original como dividido
    pedido.es_cuenta_dividida = True
    
    db.session.commit()
    socketio.emit('data_update')
    flash(f'Cuenta dividida. Nuevo pedido #{nuevo_pedido.id} creado.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/pedido/delete/<int:pedido_id>')
@login_required
def delete_pedido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    # Delete details first
    PedidoDetalle.query.filter_by(pedido_id=pedido.id).delete()
    
    mesa = pedido.mesa
    db.session.delete(pedido)
    
    if mesa:
        # Verificar si quedan otros pedidos activos para esta mesa
        pedido_activo = Pedido.query.filter(
            Pedido.mesa_id == mesa.id,
            Pedido.id != pedido.id,
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).first()
        if not pedido_activo:
            mesa.disponible = True

    db.session.commit()
    
    flash(f'Pedido #{pedido_id} eliminado y removido del corte.', 'success')
    # Redirect back to referrer to work from Dashboard OR Reportes
    return redirect(request.referrer or url_for('admin.dashboard'))

@admin_bp.route('/ticket/<int:pedido_id>')
@login_required
def print_ticket(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    # Calculate total using the model profit property
    total = pedido.total_calculado
    return render_template('ticket.html', pedido=pedido, total=total)

@admin_bp.route('/reportes')
@login_required
def reportes():
    # Filter by date, default today
    fecha_str = request.args.get('fecha')
    if fecha_str:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
    else:
        fecha = datetime.utcnow().date()
        fecha_str = fecha.strftime('%Y-%m-%d')
        
    # Queries
    # We need to filter by fecha_pago (if paid) or creation date? Reporte de VENTA -> Fecha Pago
    pedidos = Pedido.query.filter(
        func.date(Pedido.fecha_pago) == fecha,
        Pedido.estado == 'PAGADA'
    ).all()
    
    total_venta = sum(p.total for p in pedidos) # Verify we populate .total logic elsewhere or sum manually
    # Wait, did we ensure p.total is populated? 
    # Let's populate it on 'cobrar' just in case it wasn't
    
    total_efectivo = sum(p.total for p in pedidos if p.metodo_pago == 'EFECTIVO')
    total_tarjeta = sum(p.total for p in pedidos if p.metodo_pago == 'TARJETA')
    
    return render_template('admin_reportes.html', 
                           pedidos=pedidos, 
                           total_venta=total_venta,
                           total_efectivo=total_efectivo, 
                           total_tarjeta=total_tarjeta,
                           fecha=fecha_str)

# --- CRUD MENU ---
@admin_bp.route('/productos')
@login_required
def list_productos():
    productos = Producto.query.all()
    categorias = Categoria.query.all()
    tamanos = Tamano.query.all()
    return render_template('admin_productos.html', productos=productos, categorias=categorias, tamanos=tamanos)

@admin_bp.route('/productos/create_dynamic', methods=['GET', 'POST'])
@login_required
def create_producto_dynamic():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        categoria_id = request.form.get('categoria_id')
        
        # Handle Image
        imagen_url = None
        if 'imagen' in request.files:
            file = request.files['imagen']
            if file and file.filename != '':
                import os
                from werkzeug.utils import secure_filename
                from flask import current_app
                
                filename = secure_filename(file.filename)
                # Ensure directory exists
                upload_folder = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                    
                file.save(os.path.join(upload_folder, filename))
                imagen_url = filename
        
        # Create Product
        ml = request.form.get('ml', type=int)
        grams = request.form.get('grams', type=int)
        nuevo_prod = Producto(
            nombre=nombre, 
            descripcion=descripcion, 
            categoria_id=categoria_id, 
            imagen_url=imagen_url,
            ml=ml,
            grams=grams
        )
        db.session.add(nuevo_prod)
        db.session.flush() # Flush to get ID
        
        # Logic based on Category
        categoria = Categoria.query.get(categoria_id)
        
        if categoria and categoria.nombre.lower() == 'pizza':
            # Iterate all sizes
            tamanos = Tamano.query.all()
            for t in tamanos:
                precio_val = request.form.get(f'precio_{t.id}')
                if precio_val and precio_val.strip() != '':
                    pp = ProductoPrecio(
                        producto_id=nuevo_prod.id,
                        tamano_id=t.id,
                        precio=float(precio_val)
                    )
                    db.session.add(pp)
        else:
            # Single Price
            precio_val = request.form.get('precio_standar')
            if precio_val and precio_val.strip() != '':
                pp = ProductoPrecio(
                    producto_id=nuevo_prod.id,
                    tamano_id=None,
                    precio=float(precio_val)
                )
                db.session.add(pp)
        
        db.session.commit()
        flash('Producto creado exitosamente', 'success')
        return redirect(url_for('admin.list_productos'))

    # GET
    categorias = Categoria.query.all()
    tamanos = Tamano.query.all()
    return render_template('admin_product_dynamic.html', categorias=categorias, tamanos=tamanos)

@admin_bp.route('/productos/add', methods=['POST'])
@login_required
def add_producto():
    nombre = request.form.get('nombre')
    descripcion = request.form.get('descripcion')
    categoria_id = request.form.get('categoria_id')
    
    nuevo_prod = Producto(nombre=nombre, descripcion=descripcion, categoria_id=categoria_id)
    db.session.add(nuevo_prod)
    db.session.commit()
    
    # Add pricing? Simplified for now, user can add prices separately or we assume default
    # For MVP, just redirect
    return redirect(url_for('admin.list_productos'))

@admin_bp.route('/productos/precio/add', methods=['POST'])
@login_required
def add_precio():
    producto_id = request.form.get('producto_id')
    tamano_id = request.form.get('tamano_id') 
    if tamano_id == 'None': tamano_id = None
    precio = request.form.get('precio')
    
    pp = ProductoPrecio(producto_id=producto_id, tamano_id=tamano_id, precio=float(precio))
    db.session.add(pp)
    db.session.commit()
    return redirect(url_for('admin.list_productos'))

@admin_bp.route('/productos/delete/<int:producto_id>')
@login_required
def delete_producto(producto_id):
    p = Producto.query.get_or_404(producto_id)
    try:
        # Cascade delete prices? SQLAlchemy should handle if configured, or manual
        ProductoPrecio.query.filter_by(producto_id=p.id).delete()
        db.session.delete(p)
        db.session.commit()
        flash('Producto eliminado correctamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar producto. Puede estar en uso en pedidos existentes.', 'error')
    return redirect(url_for('admin.list_productos'))

@admin_bp.route('/productos/edit/<int:producto_id>')
@login_required
def edit_producto(producto_id):
    p = Producto.query.get_or_404(producto_id)
    categorias = Categoria.query.all()
    tamanos = Tamano.query.all()
    
    # Create a dictionary for easy lookup in template: {tamano_id: price_value}
    # Use 'standard' key for non-sized price (tamano_id is None)
    precios_dict = {}
    for price in p.precios:
        key = price.tamano_id if price.tamano_id is not None else 'standard'
        precios_dict[key] = price.precio
        
    return render_template('admin_producto_edit.html', producto=p, categorias=categorias, tamanos=tamanos, precios=precios_dict)

@admin_bp.route('/productos/update', methods=['POST'])
@login_required
def update_producto():
    producto_id = request.form.get('producto_id')
    p = Producto.query.get_or_404(producto_id)
    p.nombre = request.form.get('nombre')
    p.descripcion = request.form.get('descripcion')
    p.categoria_id = request.form.get('categoria_id')
    p.ml = request.form.get('ml', type=int)
    p.grams = request.form.get('grams', type=int)
    
    if 'imagen' in request.files:
        file = request.files['imagen']
        if file and file.filename != '':
            import os
            from werkzeug.utils import secure_filename
            from flask import current_app
            
            filename = secure_filename(file.filename)
            # Ensure directory exists
            upload_folder = current_app.config['UPLOAD_FOLDER']
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
                
            file.save(os.path.join(upload_folder, filename))
            p.imagen_url = filename
            
    # Update Prices logic
    # We need to commit the basic changes first or just use the object
    # Re-fetch category to be sure (though p.categoria_id is updated)
    categoria = Categoria.query.get(p.categoria_id)
    
    if categoria and categoria.nombre.lower() == 'pizza':
        tamanos = Tamano.query.all()
        for t in tamanos:
            precio_str = request.form.get(f'precio_{t.id}')
            if precio_str and precio_str.strip():
                val = float(precio_str)
                # Check for existing price
                pp = ProductoPrecio.query.filter_by(producto_id=p.id, tamano_id=t.id).first()
                if pp:
                    pp.precio = val
                else:
                    new_pp = ProductoPrecio(producto_id=p.id, tamano_id=t.id, precio=val)
                    db.session.add(new_pp)
    else:
        # Standard price
        precio_str = request.form.get('precio_standar')
        if precio_str and precio_str.strip():
            val = float(precio_str)
            # Check for existing price (tamano_id is None)
            pp = ProductoPrecio.query.filter_by(producto_id=p.id, tamano_id=None).first()
            if pp:
                pp.precio = val
            else:
                new_pp = ProductoPrecio(producto_id=p.id, tamano_id=None, precio=val)
                db.session.add(new_pp)

    db.session.commit()
    return redirect(url_for('admin.list_productos'))

@admin_bp.route('/precios/delete/<int:precio_id>')
@login_required
def delete_precio(precio_id):
    pp = ProductoPrecio.query.get_or_404(precio_id)
    try:
        # Check if used
        usage_count = PedidoDetalle.query.filter_by(producto_precio_id=precio_id).count()
        if usage_count > 0:
            PedidoDetalle.query.filter_by(producto_precio_id=precio_id).delete()
            flash(f'Se eliminaron {usage_count} detalles de pedidos afectados por este precio.', 'warning')
            
        db.session.delete(pp)
        db.session.commit()
        flash('Precio eliminado correctamente (Forzado).', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar precio: {str(e)}', 'error')
    return redirect(url_for('admin.list_productos'))

# --- TAMANOS ---
@admin_bp.route('/tamanos')
@login_required
def list_tamanos():
    tamanos = Tamano.query.order_by(Tamano.id).all()
    return render_template('admin_tamanos.html', tamanos=tamanos)

@admin_bp.route('/tamanos/update', methods=['POST'])
@login_required
def update_tamano():
    tamano_id = request.form.get('tamano_id')
    cm = request.form.get('centimetros')
    rebanadas = request.form.get('rebanadas')
    
    tamano = Tamano.query.get_or_404(tamano_id)
    try:
        tamano.centimetros = int(cm)
        tamano.rebanadas = int(rebanadas)
        precio_orilla = request.form.get('precio_orilla')
        if precio_orilla:
            tamano.precio_orilla = float(precio_orilla)
        db.session.commit()
        flash(f'Tamaño {tamano.nombre} actualizado.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al actualizar: {str(e)}', 'error')
        
    return redirect(url_for('admin.list_tamanos'))

@admin_bp.route('/tamanos/add', methods=['POST'])
@login_required
def add_tamano():
    nombre = request.form.get('nombre')
    descripcion = request.form.get('descripcion')
    cm = request.form.get('centimetros')
    rebanadas = request.form.get('rebanadas')
    precio_orilla = request.form.get('precio_orilla')
    
    if not nombre:
        flash('El nombre es obligatorio', 'error')
        return redirect(url_for('admin.list_tamanos'))
        
    nuevo = Tamano(
        nombre=nombre,
        descripcion=descripcion,
        centimetros=int(cm) if cm else 0,
        rebanadas=int(rebanadas) if rebanadas else 0,
        precio_orilla=float(precio_orilla) if precio_orilla else 0.0
    )
    db.session.add(nuevo)
    db.session.commit()
    flash(f'Tamaño {nombre} agregado.', 'success')
    return redirect(url_for('admin.list_tamanos'))

@admin_bp.route('/tamanos/delete/<int:tamano_id>')
@login_required
def delete_tamano(tamano_id):
    t = Tamano.query.get_or_404(tamano_id)
    try:
        # Check if used in prices
        usage_count = ProductoPrecio.query.filter_by(tamano_id=tamano_id).count()
        if usage_count > 0:
            flash(f'No se puede eliminar: el tamaño está en uso en {usage_count} precios de productos.', 'error')
            return redirect(url_for('admin.list_tamanos'))
            
        db.session.delete(t)
        db.session.commit()
        flash('Tamaño eliminado.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar: {str(e)}', 'error')
    return redirect(url_for('admin.list_tamanos'))

# --- MOSTRADOR ---
@admin_bp.route('/mostrador')
@login_required
def mostrador():
    # Show active orders status
    en_proceso = Pedido.query.filter_by(estado='EN_PROCESO').all()
    servidos = Pedido.query.filter_by(estado='SERVIDA').all()
    return render_template('mostrador.html', en_proceso=en_proceso, servidos=servidos)

# --- PROMOCIONES 2X1 ---
@admin_bp.route('/promociones/2x1')
@login_required
def list_promociones_2x1():
    promociones = Promocion2x1.query.all()
    tamanos = Tamano.query.filter(Tamano.nombre.in_(['Ch', 'Md', 'Gd'])).all()
    
    # Crear map de promociones por tamaño
    promociones_map = {p.tamano_id: p for p in promociones}
    
    return render_template('admin_promociones_2x1.html', 
                         tamanos=tamanos, 
                         promociones_map=promociones_map)

@admin_bp.route('/promociones/2x1/update', methods=['POST'])
@login_required
def update_promocion_2x1():
    tamano_id = request.form.get('tamano_id')
    precio = request.form.get('precio')
    activa = request.form.get('activa') == 'on'
    
    promocion = Promocion2x1.query.filter_by(tamano_id=tamano_id).first()
    
    if precio and float(precio) > 0:
        if not promocion:
            promocion = Promocion2x1(tamano_id=tamano_id, precio=float(precio), activa=activa)
            db.session.add(promocion)
        else:
            promocion.precio = float(precio)
            promocion.activa = activa
    elif promocion:
        # Si no hay precio, eliminar promoción
        db.session.delete(promocion)
    
    db.session.commit()
    flash('Promoción 2x1 actualizada', 'success')
    return redirect(url_for('admin.list_promociones_2x1'))

# --- PROMOCIONES COMBINADAS ---
@admin_bp.route('/promociones/combinadas')
@login_required
def list_promociones_combinadas():
    promociones = PromocionCombinada.query.all()
    tamanos = Tamano.query.filter(Tamano.nombre.in_(['Ch', 'Md', 'Gd', 'Fm', 'H4'])).all()
    productos_adicionales = Producto.query.join(Categoria).filter(
        Categoria.nombre.in_(['Bebida', 'Complemento'])
    ).all()
    
    return render_template('admin_promociones_combinadas.html', 
                         promociones=promociones,
                         tamanos=tamanos,
                         productos_adicionales=productos_adicionales)

@admin_bp.route('/promociones/combinadas/create', methods=['POST'])
@login_required
def create_promocion_combinada():
    nombre = request.form.get('nombre')
    descripcion = request.form.get('descripcion')
    tamano_id = request.form.get('tamano_id')
    producto_adicional_id = request.form.get('producto_adicional_id') or None
    precio = float(request.form.get('precio'))
    permite_mitad_mitad = request.form.get('permite_mitad_mitad') == 'on'
    activa = request.form.get('activa') == 'on'
    
    promocion = PromocionCombinada(
        nombre=nombre,
        descripcion=descripcion,
        tamano_id=tamano_id,
        producto_adicional_id=producto_adicional_id,
        precio=precio,
        permite_mitad_mitad=permite_mitad_mitad,
        activa=activa
    )
    
    db.session.add(promocion)
    db.session.commit()
    flash('Promoción combinada creada', 'success')
    return redirect(url_for('admin.list_promociones_combinadas'))

@admin_bp.route('/promociones/combinadas/update/<int:promo_id>', methods=['POST'])
@login_required
def update_promocion_combinada(promo_id):
    promocion = PromocionCombinada.query.get_or_404(promo_id)
    
    promocion.nombre = request.form.get('nombre')
    promocion.descripcion = request.form.get('descripcion')
    promocion.tamano_id = request.form.get('tamano_id')
    promocion.producto_adicional_id = request.form.get('producto_adicional_id') or None
    promocion.precio = float(request.form.get('precio'))
    promocion.permite_mitad_mitad = request.form.get('permite_mitad_mitad') == 'on'
    promocion.activa = request.form.get('activa') == 'on'
    
    db.session.commit()
    flash('Promoción combinada actualizada', 'success')
    return redirect(url_for('admin.list_promociones_combinadas'))

@admin_bp.route('/promociones/combinadas/delete/<int:promo_id>')
@login_required
def delete_promocion_combinada(promo_id):
    promocion = PromocionCombinada.query.get_or_404(promo_id)
    db.session.delete(promocion)
    db.session.commit()
    flash('Promoción combinada eliminada', 'success')
    return redirect(url_for('admin.list_promociones_combinadas'))

