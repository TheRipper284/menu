"""
Módulo de Rutas para Meseros (Comandero)
========================================
Maneja el comandero para meseros:
- Mapa visual de mesas
- Asignación de mesas
- Vista de pedidos por mesa
- Estado en tiempo real
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from app.models.pedido import Pedido
from app.models.mesa import Mesa
from app.models.producto import Producto, ProductoPrecio
from app.models.categoria import Categoria
from app.extensions import db, socketio
from app.decorators import rol_requerido
from datetime import datetime

mesero_bp = Blueprint('mesero', __name__)

# ============================================
# RUTAS PRINCIPALES DEL COMANDERO
# ============================================

@mesero_bp.route('/')
@login_required
@rol_requerido('mesero', 'admin', 'cajero')
def dashboard():
    """
    Dashboard del mesero - Mapa visual de mesas
    
    Muestra todas las mesas con su estado:
    - Disponible: Sin pedido activo
    - Ocupada: Con pedido en estado ABIERTA/EN_PROCESO/SERVIDA
    
    Incluye información del pedido si está ocupada.
    """
    mesas = Mesa.query.order_by(Mesa.numero).all()
    
    # Obtener estado de cada mesa
    mesas_data = []
    for mesa in mesas:
        pedido_activo = Pedido.query.filter(
            Pedido.mesa_id == mesa.id,
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).first()
        
        mesas_data.append({
            'mesa': mesa,
            'ocupada': pedido_activo is not None,
            'pedido': pedido_activo,
            'mesero_asignado': pedido_activo.mesero_id == current_user.id if pedido_activo else False
        })
    
    return render_template('mesero_dashboard.html', mesas_data=mesas_data)

@mesero_bp.route('/mesa/<int:mesa_id>')
@login_required
@rol_requerido('mesero', 'admin', 'cajero')
def ver_mesa(mesa_id):
    """
    Vista detallada de una mesa específica
    Muestra el pedido activo si existe, o permite asignar la mesa
    """
    mesa = Mesa.query.get_or_404(mesa_id)
    
    # Buscar pedido activo
    pedido = Pedido.query.filter(
        Pedido.mesa_id == mesa_id,
        Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
    ).first()
    
    return render_template('mesero_mesa.html', mesa=mesa, pedido=pedido)

@mesero_bp.route('/mesa/<int:mesa_id>/asignar', methods=['POST'])
@login_required
@rol_requerido('mesero', 'admin')
def asignar_mesa(mesa_id):
    """
    Asigna una mesa al mesero actual
    - Si hay pedido activo, asigna mesero_id
    - Si no hay pedido, crea uno nuevo y lo asigna
    """
    mesa = Mesa.query.get_or_404(mesa_id)
    
    # Buscar o crear pedido activo
    pedido = Pedido.query.filter(
        Pedido.mesa_id == mesa_id,
        Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
    ).first()
    
    if not pedido:
        # Crear nuevo pedido
        pedido = Pedido(
            mesa_id=mesa_id,
            tipo_pedido='MESA',
            cliente_nombre=f'Mesa {mesa.numero}',
            estado='ABIERTA',
            mesero_id=current_user.id
        )
        db.session.add(pedido)
    else:
        # Asignar mesero al pedido existente
        pedido.mesero_id = current_user.id
    
    db.session.commit()
    socketio.emit('data_update')
    flash(f'Mesa {mesa.numero} asignada correctamente.', 'success')
    
    return redirect(url_for('mesero.ver_mesa', mesa_id=mesa_id))

@mesero_bp.route('/pedidos')
@login_required
@rol_requerido('mesero', 'admin', 'cajero')
def mis_pedidos():
    """Ver pedidos asignados al mesero"""
    if current_user.es_admin() or current_user.es_cajero():
        pedidos = Pedido.query.filter(
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).order_by(Pedido.fecha_creacion.desc()).all()
    else:
        pedidos = Pedido.query.filter_by(mesero_id=current_user.id).filter(
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).order_by(Pedido.fecha_creacion.desc()).all()
    
    return render_template('mesero_pedidos.html', pedidos=pedidos)

@mesero_bp.route('/api/mesas/estado')
@login_required
@rol_requerido('mesero', 'admin', 'cajero')
def api_mesas_estado():
    """API para obtener estado de mesas en tiempo real"""
    mesas = Mesa.query.order_by(Mesa.numero).all()
    
    resultado = []
    for mesa in mesas:
        pedido_activo = Pedido.query.filter(
            Pedido.mesa_id == mesa.id,
            Pedido.estado.in_(['ABIERTA', 'PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
        ).first()
        
        resultado.append({
            'id': mesa.id,
            'numero': mesa.numero,
            'ocupada': pedido_activo is not None,
            'estado': pedido_activo.estado if pedido_activo else 'DISPONIBLE',
            'pedido_id': pedido_activo.id if pedido_activo else None,
            'total': pedido_activo.total_calculado if pedido_activo else 0
        })
    
    return jsonify(resultado)
