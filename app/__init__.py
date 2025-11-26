from flask import Flask
from flask_migrate import Migrate

from .models import db

from .main import main_bp
from .users import users_bp
from .products import products_bp
from .posts import posts_bp

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile("../config.py")

    db.init_app(app)

    migrate = Migrate(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(posts_bp)

    return app