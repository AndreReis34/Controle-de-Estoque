from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Usuario, Session
from werkzeug.security import check_password_hash
from sqlalchemy import select

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nome = request.form["nome"]
        senha = request.form["senha"]

        with Session() as sess:
            usuario = sess.execute(select(Usuario).filter_by(nome=nome)).scalar_one_or_none()

        if usuario and check_password_hash(usuario.senha, senha):
            session["user_id"] = usuario.id_user
            return redirect(url_for("inventory.dashboard"))
        else:
            flash("Login inválido.")

    return render_template("login.html")

#
# @auth_bp.route("/register", methods=["GET", "POST"])
# def register():
#     if request.method == "POST":
#         nome = request.form["nome"]
#         email = request.form["email"]
#         senha = request.form["senha"]
#
#         user = Usuario(nome=nome, email=email)
#         user.set_password(senha)
#         with Session() as sess:
#             sess.add(user)
#             sess.commit()
#
#         flash("Cadastro realizado.")
#         return redirect(url_for("auth.login"))
#
#     return render_template("register.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
