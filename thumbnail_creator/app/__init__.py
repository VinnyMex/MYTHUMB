from flask import Flask
from thumbnail_creator.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = app.config['SECRET_KEY']

    with app.app_context():
        from . import database
        database.init_app(app)

    from . import routes
    app.register_blueprint(routes.bp)

    return app
