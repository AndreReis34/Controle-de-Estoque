import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy import DDL, event
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.sql import func
from sqlalchemy import text

load_dotenv()

host=os.getenv("DB_HOST")
user=os.getenv("DB_USER")
password=os.getenv("DB_PASSWORD")
database=os.getenv("DB_NAME")
port= os.getenv("DB_PORT")

engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{database}')

Base = declarative_base()

class Usuario(Base):
    __tablename__ = 'usuario'

    id_user = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False)
    senha = Column(String, nullable=False)

    def set_password(self, password: str):
        self.senha = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.senha, password)

class Categoria(Base):
    __tablename__ = 'categoria'

    id_categoria = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False, unique=True)

    produtos = relationship("Produto",backref="categorias", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": str(self.id_categoria),
            "nome": str(self.nome),
        }

class Produto(Base):
    __tablename__ = 'produto'

    id_produto = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False, unique=True)
    descricao = Column(String, nullable=False)
    quantidade = Column(Integer, nullable=False)

    id_categoria = Column(Integer, ForeignKey('categoria.id_categoria'), nullable=False)

    def to_dict(self):
        return {
            "id_produto": str(self.id_produto),
            "nome": str(self.nome),
            "descricao": str(self.descricao),
            "quantidade": str(self.quantidade),
            "id_categoria": str(self.id_categoria),
        }

class Auditoria(Base):
    __tablename__ = 'auditoria'

    id_auditoria = Column(Integer, primary_key=True, autoincrement=True)
    operacao = Column(String(10), nullable=False)
    nome_tabela = Column(String, nullable=False)
    id_user = Column(Integer, nullable=False)
    dados = Column(Text, nullable=False)
    timestamp = Column(DateTime, server_default=func.now(), nullable=False)



func_inserir_auditoria = DDL('''
CREATE OR REPLACE FUNCTION func_inserir_auditoria()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' or TG_OP = 'UPDATE' THEN
        INSERT INTO auditoria(operacao, nome_tabela, id_user, dados)
        VALUES (TG_OP, TG_TABLE_NAME, current_setting('app.current_user_id')::INT, row_to_json(NEW)::text);
    ELSE
        INSERT INTO auditoria(operacao, nome_tabela, id_user, dados)
        VALUES (TG_OP, TG_TABLE_NAME, current_setting('app.current_user_id')::INT, row_to_json(OLD)::text);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
''')

trigger_produto = DDL('''
CREATE TRIGGER trg_audit_produto
AFTER INSERT OR UPDATE OR DELETE ON produto
FOR EACH ROW
EXECUTE FUNCTION func_inserir_auditoria();
''')

trigger_categoria = DDL('''
CREATE TRIGGER trg_audit_categoria
AFTER INSERT OR UPDATE OR DELETE ON categoria
FOR EACH ROW
EXECUTE FUNCTION func_inserir_auditoria();
''')

event.listen(Produto.__table__, "after_create", func_inserir_auditoria)
event.listen(Categoria.__table__, "after_create", func_inserir_auditoria)

event.listen(Produto.__table__, "after_create", trigger_produto)
event.listen(Categoria.__table__, "after_create", trigger_categoria)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)

with Session() as sess:
    sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
    categorias01 = Categoria(nome="tecnologia")
    categorias02 = Categoria(nome="cozinha")
    categorias03 = Categoria(nome="cama e banho")
    sess.add_all([categorias01, categorias02, categorias03])
    sess.commit()

with Session() as sess:
    sess.execute(text("SET LOCAL app.current_user_id = :user_id"), {"user_id": 1})
    produtos01 = Produto(nome="PC", descricao="PC Gamer", quantidade=2, id_categoria=1)
    produtos02 = Produto(nome="Faca", descricao="Faca Afiada", quantidade=3, id_categoria=2)
    produtos03 = Produto(nome="Copo", descricao="Copo de vidro", quantidade=5, id_categoria=2)
    produtos04 = Produto(nome="Toalha", descricao="Toalha de algodão", quantidade=10, id_categoria=3)
    sess.add_all([produtos01, produtos02, produtos03, produtos04])
    sess.commit()

with Session() as sess:
    usuario = Usuario(nome="andre", email="andre@gmail.com")
    usuario.set_password("123")
    sess.add(usuario)
    sess.commit()


