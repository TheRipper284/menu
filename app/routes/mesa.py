from flask import Blueprint, redirect, url_for, session, render_template, abort
from app.models.mesa import Mesa

mesa_bp = Blueprint('mesa', __name__)

@mesa_bp.route('/<int:mesa_id>')
def scan_qr(mesa_id):
    """
    Endpoint accessed via QR Code.
    Sets the session to this table and redirects to ordering start.
    """
    mesa = Mesa.query.get_or_404(mesa_id)
    
    # Set session variables
    session['tipo_pedido'] = 'MESA'
    session['mesa_id'] = mesa.id
    session['nombre_cliente'] = f"Mesa {mesa.numero}" # Default name
    
    # Clear previous cart if any? 
    # Or keep it? Let's clear to avoid confusion from previous users
    session.pop('pedido_id', None)
    session.pop('current_size_id', None)
    
    # Auto-redirect to sizing or landing?
    # User said "muestre solo el apartado de cliente".
    # Typically jumps straight to "What do you want to order?" or Landing with pre-filled info.
    # Let's go to landing but with info pre-filled (or skip landing if possible).
    # Since landing asks for Name, maybe we still go there but pre-fill Table.
    
    # Actually, let's redirect to landing, but since variables are set, 
    # the info will be used if we modify landing logic.
    # Or better, we skip landing and go to 'Select Size' if we assume 'Mesa' type.
    
    return redirect(url_for('cliente.select_size'))
