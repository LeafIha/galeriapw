# Importando o Flask
from flask import Flask, render_template
import os
# Importando o PyMySQL
import pymysql
# Importando as rotas que estão nos controllers
from Controllers import routes
# Importando os models
from Models.database import db

# Carregando o Flask na variável app
app = Flask(__name__, template_folder='views')

# Chamando as rotas
routes.init_app(app)

# Define o nome do banco de dados
DB_NAME = 'GALERIA'
# Configura o Flask com o banco definido
app.config['DATABASE_NAME'] = DB_NAME

# Definindo o tempo limite de para a sessão
app.config['PERMANENT_SESSION_LIFETIME'] = 1800  # 30 minutos

# Passando o endereço do banco ao Flask
app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://root@localhost/{DB_NAME}'

# Chave secreta para sessões e flash messages
app.config['SECRET_KEY'] = 'thegamessecret'
# Iniciando o servidor no localhost, porta 5000, modo de depuração ativado
# Define pasta que receberá arquivos de upload
app.config['UPLOAD_FOLDER'] = 'static/uploads'
# Garante que a pasta de uploads exista
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
# Define o tamanho máximo de um arquivo de upload
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
if __name__ == '__main__':
    # Tenta preparar MySQL; se falhar, cai para SQLite local
    use_sqlite = False
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=3,
            read_timeout=3,
            write_timeout=3,
        )
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
                print(f"Banco MySQL '{DB_NAME}' verificado/criado.")
        finally:
            connection.close()
    except Exception as e:
        print(f"MySQL indisponível. Usando SQLite. Motivo: {e}")
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///galeria.db'
        use_sqlite = True

    # Passando o flask para SQLAlchemy
    db.init_app(app=app)

    # Criando as tabelas a partir do model
    with app.test_request_context():
        db.create_all()
        print("Tabelas verificadas/criadas em",
              ("SQLite (galeria.db)" if use_sqlite else f"MySQL ({DB_NAME})"))

    # Inicializando a aplicação Flask
    app.run(host='localhost', port=4000, debug=True)
