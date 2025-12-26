"""
Módulo de Rutas para Cocina
============================
Maneja el dashboard de cocina y el procesamiento de pedidos.
Organiza pedidos por estado en columnas visuales.
"""
from flask import Blueprint, render_template, redirect, url_for
from app.models.pedido import Pedido
from app.extensions import db, socketio
from app.utils import group_order_items
from datetime import datetime

cocina_bp = Blueprint('cocina', __name__)

# Logic moved to app.utils.group_order_items

# ============================================
# RUTAS PRINCIPALES DE COCINA
# ============================================

@cocina_bp.route('/')
def dashboard():
    """
    Dashboard de cocina con columnas por estado
    
    Columnas:
    1. Nuevos Pedidos: Pedidos con items PENDIENTES
    2. Listos: Pedidos SERVIDA sin items pendientes
    """
    # Pedidos con items PENDIENTES (nuevos) - sin importar el estado del pedido
    todos_pedidos = db.session.query(Pedido).filter(
        Pedido.estado.in_(['PENDIENTE', 'EN_PROCESO', 'SERVIDA'])
    ).order_by(Pedido.fecha_creacion).all()
    
    # Filtrar solo los que tienen items PENDIENTES
    pedidos_con_pendientes = [p for p in todos_pedidos if any(d.estado == 'PENDIENTE' for d in p.detalles)]
    
    # Pedidos EN_PROCESO que NO tienen items PENDIENTES (ya están en cocina)
    pedidos_en_proceso = [
        p for p in todos_pedidos 
        if p.estado == 'EN_PROCESO' and not any(d.estado == 'PENDIENTE' for d in p.detalles)
    ]
    
    # Pedidos SERVIDOS (listos) - solo los que no tienen items pendientes
    pedidos_servidos = [
        p for p in todos_pedidos 
        if p.estado == 'SERVIDA' and not any(d.estado == 'PENDIENTE' for d in p.detalles)
    ]
    pedidos_servidos.sort(key=lambda x: x.fecha_listo if x.fecha_listo else x.fecha_creacion, reverse=False)
    
    return render_template('cocina_dashboard.html', 
                         pedidos_pendientes=pedidos_con_pendientes,
                         pedidos_en_proceso=pedidos_en_proceso,
                         pedidos_servidos=pedidos_servidos)

@cocina_bp.route('/pedido/<int:pedido_id>')
def ver_pedido(pedido_id):
    """
    Muestra el detalle completo de un pedido
    Incluye todos los items agrupados con sus opciones
    """
    pedido = Pedido.query.get_or_404(pedido_id)
    
    # Agrupar items similares para mejor visualización
    grouped_items = group_order_items(pedido.detalles)
    
    return render_template('cocina_detalle.html', pedido=pedido, grouped_items=grouped_items)

@cocina_bp.route('/servir/<int:pedido_id>')
def servir(pedido_id):
    """
    Marca un pedido como listo
    - Cambia items PENDIENTES a LISTO
    - Cambia estado del pedido a SERVIDA
    - Registra fecha de listo
    - Notifica a todos los clientes (Socket.IO)
    """
    pedido = Pedido.query.get_or_404(pedido_id)
    
    # Marcar todos los items pendientes como listos
    for d in pedido.detalles:
        if d.estado == 'PENDIENTE':
            d.estado = 'LISTO'
    
    # Marcar pedido como servido
    pedido.estado = 'SERVIDA'
    pedido.fecha_listo = datetime.utcnow()
    
    db.session.commit()
    socketio.emit('data_update')  # Notificar a todos los clientes
    return redirect(url_for('cocina.dashboard'))
