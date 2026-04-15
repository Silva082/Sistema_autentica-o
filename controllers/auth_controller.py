from flask import render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import datetime
from models.usuario_model import UsuarioModel
from werkzeug.security import check_password_hash

usuario_model = UsuarioModel()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            flash('Por favor, faça login para acessar esta página.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def verificar_horario_acesso():
    hora_atual = datetime.now().hour
    return 8 <= hora_atual <= 18

def init_auth_routes(app):
    
    @app.route('/')
    def index():
        return redirect(url_for('login'))
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            senha = request.form.get('senha')
            
            usuario = usuario_model.get_usuario_by_email(email)
            
            # Verificar se usuário existe
            if not usuario:
                flash('Usuário ou senha inválidos', 'danger')
                return redirect(url_for('login'))
            
            # Verificar se usuário está ativo
            if not usuario['ativo']:
                flash('Usuário bloqueado. Contate o administrador.', 'danger')
                return redirect(url_for('login'))
            
            # REGRA DE NEGÓCIO: Horário de acesso
            if not verificar_horario_acesso():
                flash('Acesso permitido apenas entre 08h e 18h.', 'danger')
                return redirect(url_for('login'))
            
            # Verificar senha
            if check_password_hash(usuario['senha'], senha):
                # Login bem sucedido
                session['user_email'] = email
                session['user_id'] = usuario['id']
                
                # Reset tentativas de login
                usuario_model.reset_tentativas_login(email)
                
                # Atualizar último login
                usuario_model.update_ultimo_login(email)
                
                # REGRA DE NEGÓCIO: Primeiro acesso
                if not usuario['ultimo_login']:
                    flash('Primeiro acesso! Por favor, troque sua senha.', 'info')
                    return redirect(url_for('primeiro_acesso'))
                
                flash('Login realizado com sucesso!', 'success')
                return redirect(url_for('dashboard'))
            else:
                # REGRA DE NEGÓCIO: Bloqueio por tentativas
                novas_tentativas = usuario['tentativas_login'] + 1
                usuario_model.update_tentativas_login(email, novas_tentativas)
                
                if novas_tentativas >= 3:
                    usuario_model.desativar_usuario(email)
                    flash('Usuário bloqueado por excesso de tentativas.', 'danger')
                else:
                    flash(f'Usuário ou senha inválidos. Tentativa {novas_tentativas} de 3.', 'danger')
                
                return redirect(url_for('login'))
        
        return render_template('login.html')
    
    @app.route('/primeiro-acesso', methods=['GET', 'POST'])
    @login_required
    def primeiro_acesso():
        email = session['user_email']
        usuario = usuario_model.get_usuario_by_email(email)
        
        # Verificar se realmente é primeiro acesso
        if usuario['ultimo_login']:
            flash('Esta não é sua primeira acesso.', 'warning')
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            nova_senha = request.form.get('nova_senha')
            confirmar_senha = request.form.get('confirmar_senha')
            
            if not nova_senha or len(nova_senha) < 6:
                flash('A senha deve ter no mínimo 6 caracteres.', 'danger')
                return redirect(url_for('primeiro_acesso'))
            
            if nova_senha != confirmar_senha:
                flash('As senhas não conferem.', 'danger')
                return redirect(url_for('primeiro_acesso'))
            
            # Atualizar senha
            usuario_model.update_senha(email, nova_senha)
            usuario_model.update_ultimo_login(email)
            
            flash('Senha alterada com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        
        return render_template('primeiro_acesso.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        email = session['user_email']
        usuario = usuario_model.get_usuario_by_email(email)
        return render_template('dashboard.html', usuario=usuario)
    
    @app.route('/logout')
    def logout():
        session.clear()
        flash('Logout realizado com sucesso!', 'success')
        return redirect(url_for('login'))

def criar_usuario_teste():
    """Função auxiliar para criar um usuário de teste"""
    usuario = usuario_model.get_usuario_by_email('teste@exemplo.com')
    if not usuario:
        usuario_model.create_usuario('teste@exemplo.com', 'senha123')
        print("Usuário de teste criado: teste@exemplo.com / senha123")