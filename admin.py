from flask  import Blueprint, render_template, request, flash, redirect, url_for, session, abort
from models import Usuario, Session

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def current_user():
    uid = session.get("user_id")
    if not uid:
        return None

    with Session() as sess:
        return sess.get(Usuario, uid)

def admin_required():
    u = current_user()
    if not u:
        return redirect(url_for('auth.login'))
    if not u.is_admin:
        abort(403)
    return None

@admin_bp.get('/users')
def users_page():
    guard = admin_required()
    if guard:
        return guard
    with Session() as sess:
        users = sess.query(Usuario).all()

    return render_template("admin_users.html", users=users, current_user=current_user())

@admin_bp.post('users/create')
def create_user():
    guard = admin_required()
    if guard:
        return guard

    nome = request.form["nome"]
    email = request.form["email"]
    senha = request.form["senha"]
    is_admin = request.form.get("is_admin") == "on"

    with Session() as sess:
        if sess.query(Usuario).filter((Usuario.nome == nome) | (Usuario.email == email)).first():
            flash("Nome ou email já existem!")
            return redirect(url_for('admin.users_page'))

        u = Usuario(nome=nome, email=email, is_admin=is_admin)
        u.set_password(senha)
        sess.add(u)

        sess.commit()
        flash("Usuário Criado!")
        return redirect(url_for('admin.users_page'))

@admin_bp.get('/users/<int:user_id>/delete')
def delete_users(user_id:int):
    guard = admin_required()
    if guard:
        return guard

    with Session() as sess:
        u = sess.get(Usuario, user_id)
        if not u:
            flash("Usuario não encontrado!")
            return redirect(url_for('admin.users_page'))

        if u.id_user == session.get("user_id"):
            flash("Você não pode apagar seu próprio usuário")
            return redirect(url_for('admin.users_page'))

        sess.delete(u)
        sess.commit()
        flash("Usuário apagado com sucesso!")
        return redirect(url_for('admin.users_page'))