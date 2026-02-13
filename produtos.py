from models import Produto, Session
from flask import Blueprint, request, jsonify, redirect, url_for, flash
from sqlalchemy import text

bp_produto = Blueprint('produtos', __name__, url_prefix='/produtos')

@bp_produto.route('/', methods=['GET', 'POST'])
def criar_produtos():
    if request.method == 'POST':
        nome = request.form['nome']
        descricao = request.form['descricao']
        quantidade = request.form['quantidade']
        id_categoria = request.form['id_categoria']
        produto_obj = Produto(nome=nome, descricao=descricao, quantidade=quantidade, id_categoria=id_categoria)

        with Session() as session:
            session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
            session.add(produto_obj)
            session.commit()

        flash("Produto criado com sucesso")
        print("Produto criada com sucesso")
        return redirect(url_for('inventory.dashboard'))

    all_produtos = {}
    with Session() as session:
        produtos = session.query(Produto).all()
        for produto in produtos:
            all_produtos[produto.id_produto] = {
                "nome": produto.nome,
                "descricao": produto.descricao,
                "quantidade": produto.quantidade,
                "id_categoria": produto.id_categoria
            }
    return jsonify(all_produtos)

@bp_produto.route('/update/<int:id_prod>', methods=['POST'])
def atualizar_produto(id_prod: int):
    nome = request.form['nome']
    descricao = request.form['descricao']
    quantidade = request.form['quantidade']
    id_categoria = request.form['id_categoria']

    with Session() as session:
        session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
        produto = session.get(Produto, id_prod)
        if not produto:
            return jsonify({"error": "Produto não encontrado"}), 404

        produto.nome = nome
        produto.descricao = descricao
        produto.quantidade = quantidade
        produto.id_categoria = id_categoria

        session.add(produto)

        session.commit()

    flash("Produto atualizado com sucesso")
    print("Produto atualizado com sucesso")
    return redirect(url_for('inventory.dashboard'))


@bp_produto.route('/delete/<int:id_prod>', methods=['POST'])
def deletar_produto(id_prod: int):
    with Session() as session:
        session.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
        produto = session.get(Produto, id_prod)
        if not produto:
            return jsonify({"error": "Prdoduto não encontrado"}), 404

        session.delete(produto)
        session.commit()

    flash("Produto deletado com sucesso")
    print("Produto deletado com sucesso")
    return redirect(url_for('inventory.dashboard'))