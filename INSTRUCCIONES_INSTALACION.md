# INSTRUCCIONES DE INSTALACIÓN Y CONFIGURACIÓN
## Sistema de Gestión de Pedidos para Restaurante de Pizza

---

## 1. REQUISITOS PREVIOS

### 1.1 Software Necesario
- **Python 3.8 o superior**
- **pip** (gestor de paquetes de Python)
- **Git** (opcional, para control de versiones)
- **Editor de código** (VS Code, PyCharm, etc.)

### 1.2 Verificar Instalación
```bash
python --version  # Debe mostrar 3.8 o superior
pip --version     # Debe mostrar versión de pip
```

---

## 2. INSTALACIÓN PASO A PASO

### 2.1 Clonar o Crear el Proyecto
```bash
# Si tienes el código en un repositorio
git clone <url-del-repositorio>
cd pizza_system

# O crear el directorio manualmente
mkdir pizza_system
cd pizza_system
```

### 2.2 Crear Entorno Virtual
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2.3 Instalar Dependencias
```bash
# Crear archivo requirements.txt si no existe
# Contenido:
# flask
# flask-sqlalchemy
# flask-migrate
# flask-socketio
# python-dotenv
# qrcode
# pillow
# eventlet
# flask-login
# flask-bcrypt

# Instalar dependencias
pip install -r requirements.txt
```

### 2.4 Configurar Variables de Entorno
Crear archivo `.env` en la raíz del proyecto:
```env
# Clave secreta para sesiones (generar una aleatoria)
SECRET_KEY=tu_clave_secreta_muy_larga_y_aleatoria_aqui

# URL de base de datos
# Para SQLite (desarrollo):
DATABASE_URL=sqlite:///pizza_system.db

# Para PostgreSQL (producción):
# DATABASE_URL=postgresql://usuario:password@localhost/pizza_system

# Configuración de SocketIO (opcional)
SOCKETIO_CORS_ALLOWED_ORIGINS=*
```

**Generar SECRET_KEY:**
```python
# En Python
import secrets
print(secrets.token_hex(32))
```

### 2.5 Crear Estructura de Directorios
```
pizza_system/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── decorators.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── usuario.py
│   │   ├── pedido.py
│   │   ├── pedido_detalle.py
│   │   ├── producto.py
│   │   ├── categoria.py
│   │   ├── tamano.py
│   │   ├── mesa.py
│   │   ├── promocion.py
│   │   ├── inventario.py
│   │   └── log.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── cliente.py
│   │   ├── mesero.py
│   │   ├── cocina.py
│   │   ├── admin.py
│   │   ├── auth.py
│   │   └── mesa.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── landing.html
│   │   ├── login.html
│   │   └── ...
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   ├── img/
│   │   └── uploads/
│   ├── seeds.py
│   └── seed_inventory.py
├── migrations/
│   ├── versions/
│   └── env.py
├── run.py
├── requirements.txt
├── .env
└── README.md
```

### 2.6 Inicializar Base de Datos

#### Opción A: Usando Migraciones (Recomendado)
```bash
# Inicializar migraciones
flask db init

# Crear migración inicial
flask db migrate -m "Migración inicial"

# Aplicar migraciones
flask db upgrade

# Cargar datos iniciales
python app/seeds.py
python app/seed_inventory.py
```

#### Opción B: Usando Script SQL
```bash
# Si prefieres usar el script SQL directamente
sqlite3 pizza_system.db < SCHEMA_DATABASE.sql

# O para PostgreSQL
psql -U usuario -d pizza_system -f SCHEMA_DATABASE.sql
```

### 2.7 Crear Usuario Administrador
```bash
# Crear script create_admin.py
python create_admin.py

# O manualmente desde Python:
python
>>> from app import create_app
>>> from app.extensions import db
>>> from app.models.usuario import Usuario
>>> app = create_app()
>>> with app.app_context():
...     admin = Usuario(
...         nombre='Administrador',
...         usuario='admin',
...         rol='admin'
...     )
...     admin.set_password('admin123')
...     db.session.add(admin)
...     db.session.commit()
```

---

## 3. CONFIGURACIÓN DEL PROYECTO

### 3.1 Archivo `app/config.py`
```python
import os

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'app/static/uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
```

### 3.2 Archivo `app/extensions.py`
```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins="*")
login_manager = LoginManager()
bcrypt = Bcrypt()
```

### 3.3 Archivo `app/__init__.py`
```python
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from .config import Config
from .extensions import db, migrate, socketio, login_manager, bcrypt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Configurar login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder.'
    login_manager.login_message_category = 'warning'

    # Importar modelos para Alembic
    with app.app_context():
        from .models import (
            categoria, inventario, mesa, pedido, 
            pedido_detalle, producto, promocion, 
            tamano, usuario, log
        )

    # Registrar blueprints
    from .routes.cliente import cliente_bp
    from .routes.admin import admin_bp
    from .routes.cocina import cocina_bp
    from .routes.mesa import mesa_bp
    from .routes.mesero import mesero_bp
    from .routes.auth import auth_bp

    app.register_blueprint(cliente_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(cocina_bp, url_prefix='/cocina')
    app.register_blueprint(mesa_bp, url_prefix='/mesa')
    app.register_blueprint(mesero_bp, url_prefix='/mesero')
    app.register_blueprint(auth_bp, url_prefix='/auth')

    return app
```

### 3.4 Archivo `run.py`
```python
from app import create_app
from app.extensions import socketio

app = create_app()

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
```

---

## 4. EJECUTAR EL PROYECTO

### 4.1 Modo Desarrollo
```bash
# Activar entorno virtual
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Ejecutar aplicación
python run.py

# O con Flask directamente
flask run --host=0.0.0.0 --port=5000
```

### 4.2 Acceder al Sistema
- **Cliente**: http://localhost:5000/
- **Login**: http://localhost:5000/auth/login
- **Admin**: http://localhost:5000/admin (después de login)

### 4.3 Credenciales por Defecto
- **Usuario**: admin
- **Contraseña**: admin123 (cambiar en producción)

---

## 5. CONFIGURACIÓN PARA PRODUCCIÓN

### 5.1 Usar PostgreSQL
```env
DATABASE_URL=postgresql://usuario:password@localhost/pizza_system
```

### 5.2 Configurar Servidor Web
#### Opción A: Gunicorn (Linux/Mac)
```bash
pip install gunicorn
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app
```

#### Opción B: Waitress (Windows)
```bash
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 run:app
```

### 5.3 Variables de Entorno en Producción
```env
SECRET_KEY=<clave_secreta_fuerte>
DATABASE_URL=postgresql://usuario:password@localhost/pizza_system
FLASK_ENV=production
DEBUG=False
```

### 5.4 Configurar IP Local para QR
En `app/routes/admin.py`, ajustar la generación de QR:
```python
# Para producción, usar IP local del servidor
base_url = request.host_url  # O especificar IP manualmente
qr_url = f"http://192.168.1.100:5000/mesa/{mesa_id}"
```

---

## 6. DATOS INICIALES (SEED)

### 6.1 Crear Script de Seed
Archivo `app/seeds.py`:
```python
from app import create_app
from app.extensions import db
from app.models.categoria import Categoria
from app.models.tamano import Tamano
from app.models.producto import Producto, ProductoPrecio
from app.models.mesa import Mesa

def seed_database():
    app = create_app()
    with app.app_context():
        # Categorías
        cat_pizza = Categoria(nombre='Pizza')
        cat_complemento = Categoria(nombre='Complemento')
        cat_bebida = Categoria(nombre='Bebida')
        db.session.add_all([cat_pizza, cat_complemento, cat_bebida])
        
        # Tamaños
        tamanos = [
            Tamano(nombre='Ind', descripcion='Individual', centimetros=20, rebanadas=4),
            Tamano(nombre='Ch', descripcion='Chica', centimetros=25, rebanadas=6),
            Tamano(nombre='Md', descripcion='Mediana', centimetros=30, rebanadas=8),
            Tamano(nombre='Gd', descripcion='Grande', centimetros=35, rebanadas=10),
            Tamano(nombre='Fm', descripcion='Familiar', centimetros=40, rebanadas=12),
            Tamano(nombre='H4', descripcion='Hawaiana 4', centimetros=45, rebanadas=16),
        ]
        db.session.add_all(tamanos)
        
        # Mesas
        for i in range(1, 11):
            mesa = Mesa(numero=str(i), disponible=True, capacidad=4)
            db.session.add(mesa)
        
        db.session.commit()
        print("Datos iniciales creados exitosamente!")

if __name__ == '__main__':
    seed_database()
```

---

## 7. SOLUCIÓN DE PROBLEMAS

### 7.1 Error: "No module named 'flask'"
```bash
# Asegúrate de tener el entorno virtual activado
# Y reinstalar dependencias
pip install -r requirements.txt
```

### 7.2 Error: "Database is locked"
- Cierra todas las conexiones a la base de datos
- Reinicia el servidor
- Si persiste, elimina el archivo `.db` y recrea la base de datos

### 7.3 Error: "Port 5000 already in use"
```bash
# Cambiar puerto en run.py
socketio.run(app, debug=True, host='0.0.0.0', port=5001)
```

### 7.4 Socket.IO no funciona
- Verificar que `eventlet` esté instalado
- En producción, usar `gunicorn` con worker `eventlet`

### 7.5 Imágenes no se cargan
- Verificar que existe el directorio `app/static/uploads`
- Verificar permisos de escritura
- Verificar configuración de `UPLOAD_FOLDER` en `config.py`

---

## 8. MIGRACIONES DE BASE DE DATOS

### 8.1 Crear Nueva Migración
```bash
flask db migrate -m "Descripción del cambio"
```

### 8.2 Aplicar Migraciones
```bash
flask db upgrade
```

### 8.3 Revertir Migración
```bash
flask db downgrade
```

### 8.4 Ver Historial
```bash
flask db history
```

---

## 9. BACKUP Y RESTAURACIÓN

### 9.1 Backup SQLite
```bash
# Copiar archivo
cp pizza_system.db backup_$(date +%Y%m%d).db

# O exportar a SQL
sqlite3 pizza_system.db .dump > backup.sql
```

### 9.2 Backup PostgreSQL
```bash
pg_dump -U usuario pizza_system > backup_$(date +%Y%m%d).sql
```

### 9.3 Restaurar
```bash
# SQLite
sqlite3 pizza_system.db < backup.sql

# PostgreSQL
psql -U usuario pizza_system < backup.sql
```

---

## 10. CHECKLIST DE INSTALACIÓN

- [ ] Python 3.8+ instalado
- [ ] Entorno virtual creado y activado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Archivo `.env` creado con variables de entorno
- [ ] Base de datos inicializada (migraciones o script SQL)
- [ ] Datos iniciales cargados (seed)
- [ ] Usuario administrador creado
- [ ] Directorio `app/static/uploads` creado
- [ ] Aplicación ejecutándose sin errores
- [ ] Acceso a rutas principales funcionando
- [ ] Socket.IO funcionando (verificar en consola del navegador)

---

## 11. PRÓXIMOS PASOS DESPUÉS DE LA INSTALACIÓN

1. **Cambiar contraseña del administrador**
2. **Crear usuarios** (meseros, cocina, cajeros)
3. **Agregar productos** al menú
4. **Configurar precios** por tamaño
5. **Crear mesas** y generar códigos QR
6. **Configurar promociones** (si aplica)
7. **Configurar inventario** (insumos y recetas)
8. **Probar flujo completo** de pedido
9. **Configurar backup** automático
10. **Documentar IP del servidor** para acceso desde tablets

---

## 12. CONTACTO Y SOPORTE

Para problemas durante la instalación:
1. Revisar logs de la aplicación
2. Verificar que todas las dependencias estén instaladas
3. Verificar configuración de base de datos
4. Consultar documentación de Flask y extensiones

---

**¡Sistema listo para usar!**



