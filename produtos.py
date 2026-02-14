from models import Produto, Session
from flask import Blueprint, request, jsonify, redirect, url_for, flash, session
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

        with Session() as sess:
            sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
            sess.add(produto_obj)
            sess.commit()

        flash("Produto criado com sucesso")
        print("Produto criada com sucesso")
        return redirect(url_for('inventory.dashboard'))

    all_produtos = {}
    with Session() as sess:
        produtos = sess.query(Produto).all()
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

    with Session() as sess:
        sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
        produto = sess.get(Produto, id_prod)
        if not produto:
            return jsonify({"error": "Produto não encontrado"}), 404

        produto.nome = nome
        produto.descricao = descricao
        produto.quantidade = quantidade
        produto.id_categoria = id_categoria

        sess.add(produto)

        sess.commit()

    flash("Produto atualizado com sucesso")
    print("Produto atualizado com sucesso")
    return redirect(url_for('inventory.dashboard'))


@bp_produto.route('/delete/<int:id_prod>', methods=['POST'])
def deletar_produto(id_prod: int):
    with Session() as sess:
        sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": session['user_id']})
        produto = sess.get(Produto, id_prod)
        if not produto:
            return jsonify({"error": "Prdoduto não encontrado"}), 404

        sess.delete(produto)
        sess.commit()

    flash("Produto deletado com sucesso")
    print("Produto deletado com sucesso")
    return redirect(url_for('inventory.dashboard'))