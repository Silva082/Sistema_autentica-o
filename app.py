from flask import Flask
from config import Config
from controllers.auth_controller import init_auth_routes, criar_usuario_teste

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

# Inicializar rotas de autenticação
init_auth_routes(app)

if __name__ == '__main__':
    # Criar usuário de teste (opcional)
    criar_usuario_teste()
    app.run(debug=True)