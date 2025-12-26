from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models.usuario import Usuario
from app.extensions import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # Redirigir según rol
        if current_user.es_mesero():
            return redirect(url_for('mesero.dashboard'))
        elif current_user.es_cocina():
            return redirect(url_for('cocina.dashboard'))
        else:
            return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        usuario = request.form.get('usuario')
        password = request.form.get('password')
        
        user = db.session.query(Usuario).filter_by(usuario=usuario).first()
        
        if user and user.check_password(password):
            if not user.activo:
                flash('Tu cuenta está desactivada. Contacta al administrador.', 'error')
                return render_template('login.html')
            
            login_user(user)
            next_page = request.args.get('next')
            
            # Redirigir según rol
            if next_page:
                return redirect(next_page)
            elif user.es_mesero():
                return redirect(url_for('mesero.dashboard'))
            elif user.es_cocina():
                return redirect(url_for('cocina.dashboard'))
            else:
                return redirect(url_for('admin.dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión.', 'info')
    return redirect(url_for('auth.login'))
