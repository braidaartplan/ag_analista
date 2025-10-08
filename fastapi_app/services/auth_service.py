import os
import re
import hashlib
import uuid
import sqlite3
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple, Any
from jose import JWTError, jwt
from passlib.context import CryptContext

# Database setup
DATABASE_PATH = "users.db"

def init_database():
    """Initialize the users database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password_hash TEXT,
            active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

class AuthService:
    """Serviço de autenticação para FastAPI com JWT e validação de email."""
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key-here")
        self.algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
        init_database()
    
    def validate_email(self, email: str) -> bool:
        """Valida o formato do email usando regex"""
        if not email or not isinstance(email, str):
            return False
        
        # Regex para validação de email
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(email_pattern, email.strip()) is not None
    
    def hash_password(self, password: str) -> str:
        """Gera hash da senha usando bcrypt"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifica se a senha corresponde ao hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Cria token JWT de acesso"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """Verifica e decodifica token JWT"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            return payload
        except JWTError:
            return None
    
    def email_exists(self, email: str) -> bool:
        """Verifica se o email já existe no banco de dados"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE email = ? AND active = TRUE", (email.strip().lower(),))
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except Exception as e:
            print(f"Erro ao verificar email: {e}")
            return False
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Busca usuário por email"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, email, name, password_hash, active, created_at, updated_at 
                FROM users 
                WHERE email = ? AND active = TRUE
            """, (email.strip().lower(),))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    "id": result["id"],
                    "email": result["email"],
                    "name": result["name"],
                    "password_hash": result["password_hash"],
                    "active": result["active"],
                    "created_at": result["created_at"],
                    "updated_at": result["updated_at"]
                }
            return None
        except Exception as e:
            print(f"Erro ao buscar usuário: {e}")
            return None
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Busca usuário por ID"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, email, name, password_hash, active, created_at, updated_at 
                FROM users 
                WHERE id = ? AND active = TRUE
            """, (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    "id": result["id"],
                    "email": result["email"],
                    "name": result["name"],
                    "password_hash": result["password_hash"],
                    "active": result["active"],
                    "created_at": result["created_at"],
                    "updated_at": result["updated_at"]
                }
            return None
        except Exception as e:
            print(f"Erro ao buscar usuário por ID: {e}")
            return None
    
    def create_user(self, email: str, name: str, password: str = None) -> Tuple[bool, str, Optional[str]]:
        """Cria um novo usuário com email validado
        
        Returns:
            Tuple[bool, str, Optional[str]]: (sucesso, mensagem, user_id)
        """
        # Validações
        if not self.validate_email(email):
            return False, "Email inválido. Por favor, digite um email válido.", None
        
        if not name or not name.strip():
            return False, "Nome é obrigatório.", None
        
        email = email.strip().lower()
        name = name.strip()
        
        # Verifica se email já existe
        if self.email_exists(email):
            return False, "Este email já está cadastrado no sistema.", None
        
        try:
            user_id = str(uuid.uuid4())
            password_hash = None
            
            if password:
                password_hash = self.hash_password(password)
            
            # Insere novo usuário
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            now = datetime.utcnow().isoformat()
            cursor.execute("""
                INSERT INTO users (id, email, name, password_hash, active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, email, name, password_hash, True, now, now))
            
            conn.commit()
            conn.close()
            
            return True, "Usuário criado com sucesso!", user_id
            
        except Exception as e:
            print(f"Erro ao criar usuário: {e}")
            return False, f"Erro interno do servidor: {str(e)}", None
    
    def authenticate_user(self, email: str, password: str = None) -> Tuple[bool, str, Optional[Dict]]:
        """Autentica usuário por email e senha
        
        Returns:
            Tuple[bool, str, Optional[Dict]]: (sucesso, mensagem, dados_usuario)
        """
        if not self.validate_email(email):
            return False, "Email inválido.", None
        
        try:
            user = self.get_user_by_email(email)
            
            if not user:
                return False, "Usuário não encontrado.", None
            
            # Se não há senha cadastrada, permite login apenas com email
            if not user["password_hash"]:
                if password:
                    return False, "Este usuário não possui senha cadastrada. Faça login apenas com email.", None
                
                # Login sem senha - retorna dados do usuário
                return True, "Login realizado com sucesso!", {
                    "id": user["id"],
                    "email": user["email"],
                    "name": user["name"]
                }
            
            # Se há senha cadastrada, exige senha para login
            if not password:
                return False, "Senha é obrigatória para este usuário.", None
            
            if not self.verify_password(password, user["password_hash"]):
                return False, "Senha incorreta.", None
            
            # Login com senha - retorna dados do usuário
            return True, "Login realizado com sucesso!", {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"]
            }
            
        except Exception as e:
            print(f"Erro ao autenticar usuário: {e}")
            return False, f"Erro interno do servidor: {str(e)}", None
    
    def update_user_password(self, user_id: str, new_password: str) -> Tuple[bool, str]:
        """Atualiza a senha do usuário"""
        try:
            password_hash = self.hash_password(new_password)
            
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users 
                SET password_hash = ?, updated_at = ? 
                WHERE id = ? AND active = TRUE
            """, (password_hash, datetime.utcnow().isoformat(), user_id))
            
            conn.commit()
            conn.close()
            
            return True, "Senha atualizada com sucesso!"
            
        except Exception as e:
            print(f"Erro ao atualizar senha: {e}")
            return False, f"Erro interno do servidor: {str(e)}"

# Instância global do serviço de autenticação
auth_service = AuthService()