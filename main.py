from flask import Flask
from produtos import bp_produto
from categorias import bp_categoria



def create_app():
    app = Flask(__name__)

    app.register_blueprint(bp_produto)
    app.register_blueprint(bp_categoria)

    return app

