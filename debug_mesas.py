
from flask import Flask, render_template
import os
from jinja2 import Environment, FileSystemLoader

# Mock Mesa class
class MockMesa:
    def __init__(self, id, numero, is_occupied):
        self.id = id
        self.numero = numero
        self.is_occupied = is_occupied

try:
    print("Initializing Jinja2 environment...")
    base_dir = os.path.abspath('app/templates')
    env = Environment(loader=FileSystemLoader(base_dir))
    
    # We need to render it to check runtime errors like attribute access
    # But env.get_template just compiles. 
    # To test execution, we need to render.
    
    tmpl = env.get_template('admin_mesas.html')
    print("Template loaded/compiled successfully.")
    
    print("Attempting to render with mock data...")
    # Mock URL for function to avoid error
    def url_for(endpoint, **values):
        return f"/mock/{endpoint}"
    
    mock_mesas = [
        MockMesa(1, "1", True),
        MockMesa(2, "2", False)
    ]
    
    output = tmpl.render(
        mesas=mock_mesas, 
        url_for=url_for,
        get_flashed_messages=lambda **args: [] # Mock flash messages
    )
    print("Render successful!")
    # print(output[:500]) # Preview
    
except Exception as e:
    print("\nXXX JINJA2 ERROR XXX")
    print(e)
    import traceback
    traceback.print_exc()
