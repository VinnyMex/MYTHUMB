import json
import os
from flask import current_app

def load_config():
    """Carrega as configurações do arquivo config.json."""
    config_path = os.path.join(current_app.root_path, '..', 'config.json')
    with open(config_path, 'r') as f:
        return json.load(f)

def save_config(config_data):
    """Salva as configurações no arquivo config.json."""
    config_path = os.path.join(current_app.root_path, '..', 'config.json')
    with open(config_path, 'w') as f:
        json.dump(config_data, f, indent=4)
