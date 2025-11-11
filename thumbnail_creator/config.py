import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'uma-chave-secreta-dificil-de-adivinhar'
    DATABASE_FILE = 'database/history.db'
    CONFIG_FILE = 'config.json'
