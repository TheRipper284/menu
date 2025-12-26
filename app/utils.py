"""
Utilidades comunes para el sistema de pedidos
"""

def group_order_items(detalles):
    """
    Agrupa items similares del pedido para mejor visualización
    
    Args:
        detalles: Lista de PedidoDetalle
        
    Returns:
        dict: Diccionario con items agrupados por clave única
              {key: {'detalle': PedidoDetalle, 'cantidad': int, 'subtotal_total': float}}
    """
    grouped = {}
    for det in detalles:
        # Clave única basada en producto, tamaño y personalizaciones
        key = (
            det.producto_precio.producto.id,
            det.producto_precio.tamano.id if det.producto_precio.tamano else None,
            det.orilla_rellena,
            det.opcion_sabor or '',
            det.ingredientes_extra or '',
            det.notas or ''
        )
        
        if key not in grouped:
            grouped[key] = {
                'detalle': det,
                'cantidad': 0,
                'subtotal_total': 0.0
            }
        
        grouped[key]['cantidad'] += det.cantidad
        grouped[key]['subtotal_total'] += det.subtotal * det.cantidad
        
    return grouped
