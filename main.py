from flask import Flask, render_template
from sqlalchemy import Engine

from produtos import bp_produto
from categorias import bp_categoria
from inventory import inventory_bp
from admin import admin_bp
from auth import auth_bp
from dotenv import load_dotenv
from models import Usuario, Session

import os

load_dotenv()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")

    app.register_blueprint(bp_produto)
    app.register_blueprint(bp_categoria)
    app.register_blueprint(auth_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        admin_nome = os.getenv("ADMIN_NOME")
        admin_email = os.getenv("ADMIN_EMAIL")
        admin_password = os.getenv("ADMIN_SENHA")

        with Session() as sess:
            admin = sess.query(Usuario).filter(Usuario.nome == admin_nome).first()
            if not admin:
                usuario = Usuario(nome=admin_nome, email=admin_email, is_admin=True)
                usuario.set_password(admin_password)
                sess.add(usuario)
                sess.commit()



    return app

