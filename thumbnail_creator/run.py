print("Iniciando a aplicação...")
from thumbnail_creator.app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
