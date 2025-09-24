import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Carregar variáveis de ambiente
def load_environment():
    """Carrega variáveis de ambiente do .env"""
    env_path = Path('/Users/braida/Dev/Python/Trabalho/Artplan/github/ag_analista/.env')
    if not env_path.exists():
        env_path = Path('../.env')
    
    if env_path.exists():
        load_dotenv(env_path)

# Carregar configurações na importação
load_environment()

class DatabaseConfig:
    """Configurações do banco de dados"""
    
    @staticmethod
    def get_config() -> Dict[str, str]:
        """Retorna configuração do banco de dados"""
        try:
            # Tentar Streamlit secrets primeiro (produção)
            import streamlit as st
            return {
                'usuario': st.secrets["DB_USUARIO"],
                'senha': st.secrets["DB_SENHA"], 
                'host': st.secrets["DB_HOST"],
                'nome': st.secrets["DB_NOME"]
            }
        except (ImportError, KeyError, AttributeError, Exception):
            # Fallback para variáveis de ambiente (desenvolvimento)
            config = {
                'usuario': os.getenv('DB_USUARIO'),
                'senha': os.getenv('DB_SENHA'),
                'host': os.getenv('DB_HOST'), 
                'nome': os.getenv('DB_NOME')
            }
            
            # Validação
            missing = [k for k, v in config.items() if not v]
            if missing:
                raise ValueError(f"Variáveis de ambiente faltando: {missing}. Crie um arquivo .env baseado no .env.example")
            
            return config
    
    @staticmethod
    def get_url() -> str:
        """Retorna URL de conexão do banco"""
        config = DatabaseConfig.get_config()
        return f"mysql+pymysql://{config['usuario']}:{config['senha']}@{config['host']}/{config['nome']}"

class AppConfig:
    """Configurações gerais da aplicação"""
    
    # Clientes disponíveis
    CLIENTES = [
        "ELETROBRÁS",
        "BNDES",
        "CNI",
        "SEBRAE",
        "SEBRAE RJ"
    ]
    
    # Modelos OpenAI disponíveis
    MODELOS_OPENAI = [
        "gpt-5-nano",
        "gpt-5-mini",
        "gpt-5",
        "gpt-4o",
        "gpt-4.1",    
    ]
    
    # Configurações de arquivo
    UPLOAD_DIR = Path("uploads")
    ALLOWED_EXTENSIONS = {".pdf", ".csv"}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Configurações JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRE_HOURS = 24
    
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    @classmethod
    def validate_config(cls):
        """Valida configurações essenciais"""
        errors = []
        
        if not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY não configurada")
        
        try:
            DatabaseConfig.get_config()
        except ValueError as e:
            errors.append(f"Configuração de banco: {e}")
        
        if errors:
            raise ValueError(f"Erros de configuração: {'; '.join(errors)}")
        
        return True

# Validar configurações na importação (opcional)
# AppConfig.validate_config()