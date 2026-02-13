from flask import Blueprint, render_template, redirect, url_for, session
from models import Categoria, Produto, Session, Usuario

inventory_bp = Blueprint("inventory", __name__)

def login_required():
    return "user_id" in session


@inventory_bp.route("/")
def dashboard():
    if not login_required():
       return redirect(url_for("auth.login"))
    with Session() as sess:
        categories = sess.query(Categoria).all()
        products = sess.query(Produto).all()
        user = sess.query(Usuario).filter(Usuario.id_user == session["user_id"]).first()

    return render_template(
        "dashboard.html",
        categories=categories,
        products=products,
        current_user=user
    )