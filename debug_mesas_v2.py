
from flask import Flask, render_template
import os
from jinja2 import Environment, FileSystemLoader

# Mock Mesa class
class MockMesa:
    def __init__(self, id, numero):
        self.id = id
        self.numero = numero
        # No is_occupied defined here!

try:
    print("Initializing Jinja2 environment...")
    base_dir = os.path.abspath('app/templates')
    env = Environment(loader=FileSystemLoader(base_dir))
    tmpl = env.get_template('admin_mesas.html')
    
    print("Attempting to render with mock DICT data...")
    # Mock URL
    def url_for(endpoint, **values):
        return f"/mock/{endpoint}"
    
    # Passing LIST OF DICTS as implemented in admin.py now
    mock_data = [
        {'mesa': MockMesa(1, "1"), 'is_occupied': True},
        {'mesa': MockMesa(2, "2"), 'is_occupied': False}
    ]
    
    output = tmpl.render(
        mesas=mock_data, 
        url_for=url_for,
        get_flashed_messages=lambda **args: []
    )
    print("Render successful!")
    
except Exception as e:
    print("\nXXX JINJA2 ERROR XXX")
    print(e)
    import traceback
    traceback.print_exc()
