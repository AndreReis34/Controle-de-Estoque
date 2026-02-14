from flask import Flask, render_template
from produtos import bp_produto
from categorias import bp_categoria
from inventory import inventory_bp
from auth import auth_bp
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")

    app.register_blueprint(bp_produto)
    app.register_blueprint(bp_categoria)
    app.register_blueprint(auth_bp)
    app.register_blueprint(inventory_bp)

    return app

