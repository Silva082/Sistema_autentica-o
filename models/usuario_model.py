import mysql.connector
from mysql.connector import Error
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

class UsuarioModel:
    def __init__(self):
        self.conn = None
        self.connect()
    
    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host=Config.MYSQL_HOST,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                port=Config.MYSQL_PORT
            )
        except Error as e:
            print(f"Erro ao conectar ao MySQL: {e}")
    
    def get_usuario_by_email(self, email):
        cursor = self.conn.cursor(dictionary=True)
        query = "SELECT * FROM usuarios WHERE email = %s"
        cursor.execute(query, (email,))
        usuario = cursor.fetchone()
        cursor.close()
        return usuario
    
    def create_usuario(self, email, senha):
        cursor = self.conn.cursor()
        senha_hash = generate_password_hash(senha)
        query = "INSERT INTO usuarios (email, senha) VALUES (%s, %s)"
        cursor.execute(query, (email, senha_hash))
        self.conn.commit()
        cursor.close()
    
    def update_tentativas_login(self, email, tentativas):
        cursor = self.conn.cursor()
        query = "UPDATE usuarios SET tentativas_login = %s WHERE email = %s"
        cursor.execute(query, (tentativas, email))
        self.conn.commit()
        cursor.close()
    
    def update_ultimo_login(self, email):
        cursor = self.conn.cursor()
        query = "UPDATE usuarios SET ultimo_login = NOW() WHERE email = %s"
        cursor.execute(query, (email,))
        self.conn.commit()
        cursor.close()
    
    def desativar_usuario(self, email):
        cursor = self.conn.cursor()
        query = "UPDATE usuarios SET ativo = FALSE WHERE email = %s"
        cursor.execute(query, (email,))
        self.conn.commit()
        cursor.close()
    
    def update_senha(self, email, nova_senha):
        cursor = self.conn.cursor()
        senha_hash = generate_password_hash(nova_senha)
        query = "UPDATE usuarios SET senha = %s, ultimo_login = NULL WHERE email = %s"
        cursor.execute(query, (senha_hash, email))
        self.conn.commit()
        cursor.close()
    
    def reset_tentativas_login(self, email):
        cursor = self.conn.cursor()
        query = "UPDATE usuarios SET tentativas_login = 0 WHERE email = %s"
        cursor.execute(query, (email,))
        self.conn.commit()
        cursor.close()
    
    def __del__(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()