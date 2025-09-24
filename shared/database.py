import pymysql
from pymysql import Error
from typing import Optional, Dict, Any, List
from contextlib import contextmanager
import logging

from .config import DatabaseConfig

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Gerenciador de conexões com banco de dados MySQL - MODO SOMENTE LEITURA
    
    IMPORTANTE: Esta classe foi configurada para permitir APENAS consultas SELECT.
    Todos os métodos de modificação (INSERT, UPDATE, DELETE, CREATE, etc.) foram removidos
    por questões de segurança. O sistema pode apenas consultar dados existentes.
    
    Tabelas disponíveis para consulta:
    - usuarios: Dados dos usuários (id, email, nome, senha_hash, ativo, created_at, updated_at)
    - IA_Memoria: user_id, session_id, title (nome da conversa), role, content (conversa), created_at, updated_at
    """
    
    def __init__(self):
        self.config = DatabaseConfig.get_config()
    
    @contextmanager
    def get_connection(self):
        """Context manager para conexões com o banco"""
        connection = None
        try:
            connection = pymysql.connect(
                host=self.config['host'],
                database=self.config['nome'],
                user=self.config['usuario'],
                password=self.config['senha'],
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            yield connection
        except Error as e:
            logger.error(f"Erro de conexão com banco: {e}")
            raise
        finally:
            if connection:
                connection.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Executa uma query SELECT e retorna os resultados
        
        ATENÇÃO: Este método permite APENAS consultas SELECT.
        Qualquer tentativa de executar comandos de modificação será rejeitada.
        """
        # Validação de segurança: permitir apenas SELECT
        query_stripped = query.strip().upper()
        if not query_stripped.startswith('SELECT'):
            raise ValueError("ERRO DE SEGURANÇA: Apenas consultas SELECT são permitidas. "
                           "Comandos de modificação (INSERT, UPDATE, DELETE, CREATE, DROP, ALTER) são proibidos.")
        
        # Verificar se não contém comandos perigosos mesmo dentro de SELECT
        dangerous_keywords = ['INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER', 'TRUNCATE']
        for keyword in dangerous_keywords:
            if keyword in query_stripped:
                raise ValueError(f"ERRO DE SEGURANÇA: Comando '{keyword}' não é permitido em consultas.")
        
        with self.get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchall()
    

    
    def table_exists(self, table_name: str) -> bool:
        """Verifica se uma tabela existe"""
        query = """
        SELECT COUNT(*) as count
        FROM information_schema.tables 
        WHERE table_schema = %s AND table_name = %s
        """
        result = self.execute_query(query, (self.config['nome'], table_name))
        return result[0]['count'] > 0
    


# Instância global do gerenciador
db_manager = DatabaseManager()