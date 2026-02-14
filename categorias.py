from models import Categoria, Session
from flask import Blueprint, request, jsonify, flash, url_for, redirect, session
from sqlalchemy import text

bp_categoria = Blueprint('categoria', __name__, url_prefix='/categoria')

@bp_categoria.post('/')
def criar_categoria():
    nome = request.form['nome']
    categoria = Categoria(nome=nome)
    with Session() as sess:
        sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
        sess.add(categoria)
        sess.commit()
    flash("categoria criada com sucesso")
    print("Categoria criada com sucesso")

    return redirect(url_for('inventory.dashboard'))

@bp_categoria.get('/')
def listar_categorias():
    all_categorias = {}
    with Session() as sess:
        categorias = sess.query(Categoria).all()
        for categoria in categorias:
            all_categorias[categoria.id_categoria] = {"nome": categoria.nome}

    return jsonify(all_categorias)


@bp_categoria.post('/update/<int:cat_id>')
def atualizar_categoria(cat_id: int):
    nome = request.form['nome']
    with Session() as sess:
        sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
        categoria = sess.get(Categoria, cat_id)

        if not categoria:
            return jsonify({"error": "categoria não encontrada"}), 400

        categoria.nome = nome
        sess.add(categoria)
        sess.commit()

    flash("categoria atualizada com sucesso")
    print("categoria atualizada com sucesso")

    return redirect(url_for('inventory.dashboard'))

@bp_categoria.post('/delete/<int:cat_id>')
def deletar_categoria(cat_id: int):
    with Session() as sess:
        sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
        categoria = sess.get(Categoria, cat_id)
        if not categoria:
            return jsonify({"error": "categoria não encontrada"}), 400

        sess.delete(categoria)
        sess.commit()

    flash("categoria deletada com sucesso")
    print("categoria deletada com sucesso")
    return redirect(url_for('inventory.dashboard'))

