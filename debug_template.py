
import os
import sys
from jinja2 import Environment, FileSystemLoader

try:
    print("Initializing Jinja2 environment...")
    base_dir = os.path.abspath('app/templates')
    print(f"Template folder: {base_dir}")
    
    env = Environment(loader=FileSystemLoader(base_dir))
    
    print("Attempting to load admin_dashboard.html...")
    # This triggers parsing of the template and its parent
    tmpl = env.get_template('admin_dashboard.html')
    print("Template loaded successfully!")
    
except Exception as e:
    print("\nXXX JINJA2 ERROR XXX")
    print(e)
    # print traceback
    import traceback
    traceback.print_exc()
