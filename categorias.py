from models import Categoria, Session
from flask import Blueprint, request, jsonify
from sqlalchemy import text

bp_categoria = Blueprint('categoria', __name__, url_prefix='/categoria')

@bp_categoria.post('/')
def criar_categoria():
    nome = request.json['nome']
    categoria = Categoria(nome=nome)
    with Session() as session:
        session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
        session.add(categoria)
        session.commit()
    return "Categoria criada com sucesso"

@bp_categoria.get('/')
def listar_categorias():
    all_categorias = {}
    with Session() as session:
        categorias = session.query(Categoria).all()
        for categoria in categorias:
            all_categorias[categoria.id_categoria] = {"nome": categoria.nome}

    return jsonify(all_categorias)


@bp_categoria.put('/update/<int:cat_id>')
def atualizar_categoria(cat_id: int):
    nome = request.form['nome']
    with Session() as session:
        session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
        categoria = session.get(Categoria, cat_id)

        if not categoria:
            return jsonify({"error": "categoria não encontrada"}), 400

        categoria.nome = nome
        session.add(categoria)
        session.commit()

    return jsonify({"msg": "categoria atualizada com sucesso"})

@bp_categoria.delete('/delete/<int:cat_id>')
def deletar_categoria(cat_id: int):
    with Session() as session:
        session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
        categoria = session.get(Categoria, cat_id)
        if not categoria:
            return jsonify({"error": "categoria não encontrada"}), 400

        session.delete(categoria)
        session.commit()

    return jsonify({"msg": "categoria deletada com sucesso"})

