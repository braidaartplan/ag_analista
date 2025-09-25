"""
Serviço de Agente de IA para análise de campanhas de marketing.
Migrado do Streamlit para FastAPI mantendo toda a funcionalidade original.
"""

import os
from typing import Optional, Dict, Any
from pathlib import Path
from agno.agent import Agent
from agno.tools.sql import SQLTools
from agno.models.openai import OpenAIChat
from agno.storage.agent.sqlite import SqliteAgentStorage as SqliteStorage
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.memory.v2.memory import Memory
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

# Carrega variáveis de ambiente
load_dotenv()


class AgentService:
    """Serviço para gerenciar o agente de IA de análise de campanhas."""
    
    def __init__(self):
        self._agent_cache: Dict[str, Agent] = {}
        self._db_url = None
        self._memory = None
        self._storage = None
        self._initialize_components()
    
    def _get_db_config(self) -> Dict[str, str]:
        """Carrega configuração do banco de dados das variáveis de ambiente."""
        config = {
            'usuario': os.getenv('DB_USUARIO'),
            'senha': os.getenv('DB_SENHA'),
            'host': os.getenv('DB_HOST'),
            'nome': os.getenv('DB_NOME')
        }
        
        # Validação
        missing = [k for k, v in config.items() if not v]
        if missing:
            raise ValueError(f"Variáveis de ambiente faltando: {missing}")
        
        return config
    
    def _initialize_components(self):
        """Inicializa componentes do agente (banco, memória, storage)."""
        try:
            # Configuração do banco de dados
            db_config = self._get_db_config()
            self._db_url = f"mysql+pymysql://{db_config['usuario']}:{db_config['senha']}@{db_config['host']}/{db_config['nome']}"
            
            # Configuração do storage para conversas
            os.makedirs("tmp", exist_ok=True)
            db_file = "tmp/agent.db"
            self._storage = SqliteStorage(table_name="Sessoes_Agentes", db_file=db_file)
            
            # Configuração da memória v2
            memory_db = SqliteMemoryDb(table_name="agent_memories", db_file="tmp/memory.db")
            self._memory = Memory(db=memory_db)
            
            logger.info("Componentes do agente inicializados com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao inicializar componentes do agente: {e}")
            raise
    
    def _get_agent_instructions(self) -> str:
        """Retorna as instruções específicas para o agente."""
        return (
            "Sempre que precisar consultar dados, utilize a tabela: *Metricas*!\n"
            "Esta tabela contém as seguintes colunas (NÃO use acentos ou \"~\" no nome das colunas):\n"
            "- Cliente: Nome do cliente responsável pela campanha. Exemplos incluem: Eletrobras, BNDES, CNI, SEBRAE e SEBRAE RJ.\n"
            "- Campanha: Nome da campanha. Nem todas as campanhas estão ativas atualmente.\n"
            "- Veiculo: Plataforma em que os anúncios foram veiculados, como: Instagram, Facebook, TikTok, Pinterest, LinkedIn, Google Discovery, YouTube, entre outras.\n"
            "- Data: Data de ocorrência do registro.\n"
            "- Impressoes: Quantidade de vezes que o anúncio foi exibido (impressões).\n"
            "- Investimento: Valor investido no anúncio nesse dia específico.\n"
            "- Visualizacoes_ate_100: Número de visualizações que chegaram até o fim do vídeo (100%).\n"
            "- Video_Play: Quantidade de vezes que o vídeo foi iniciado.\n"
            "- Formato: Tipo de formato do criativo, como: Card, Carrossel, Coleção, Discovery, Estático, Reels, Stories, Vídeo.\n"
            "- Criativo: Nome ou identificador do criativo utilizado no anúncio.\n"
            "- Objetivo: Objetivo da campanha, como: Alcance, Visualização, Tráfego, Engajamento, Consideração ou Conversão.\n"
            "- Editoria: Subdivisão editorial dentro da campanha.\n"
            "- Link_do_Anuncio: URL do anúncio correspondente."
        )
    
    def _load_agent_description(self) -> str:
        """Carrega a descrição do agente do arquivo de prompt."""
        try:
            prompt_path = Path(__file__).parent.parent.parent / "streamlit_app" / "prompts" / "monitor.md"
            if prompt_path.exists():
                return prompt_path.read_text(encoding='utf-8')
            else:
                logger.warning(f"Arquivo de prompt não encontrado: {prompt_path}")
                return "Você é um analista de dados especializado em monitorar o desempenho de campanhas de marketing digital."
        except Exception as e:
            logger.error(f"Erro ao carregar descrição do agente: {e}")
            return "Você é um analista de dados especializado em monitorar o desempenho de campanhas de marketing digital."
    
    def get_agent(
        self,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        model_name: str = "gpt-5-nano-2025-08-07",
        debug_mode: bool = False,
    ) -> Agent:
        """
        Retorna o agente configurado para análise de campanhas.
        
        Args:
            user_id: ID do usuário (opcional)
            session_id: ID da sessão (opcional)
            model_name: Nome do modelo OpenAI a usar
            debug_mode: Se deve ativar modo debug
            
        Returns:
            Agent: Instância configurada do agente
        """
        # Cria chave única para cache
        cache_key = f"{user_id}_{session_id}_{model_name}"
        
        # Verifica se já existe no cache
        if cache_key in self._agent_cache:
            return self._agent_cache[cache_key]
        
        try:
            # Configura o modelo
            model = OpenAIChat(id=model_name)
            
            # Carrega descrição e instruções
            description = self._load_agent_description()
            instructions = self._get_agent_instructions()
            
            # Cria o agente
            agent = Agent(
                name="sql_agent",
                read_chat_history=True,
                session_id=session_id,
                tools=[SQLTools(db_url=self._db_url)],
                model=model,
                num_history_runs=10,
                memory=self._memory,
                enable_user_memories=True,
                add_history_to_messages=True,
                show_tool_calls=True,
                add_datetime_to_instructions=True,
                debug_mode=debug_mode,
                read_tool_call_history=True,
                storage=self._storage,
                description=description,
                instructions=instructions,
                cache_session=True
            )
            
            # Adiciona ao cache
            self._agent_cache[cache_key] = agent
            
            logger.info(f"Agente criado com sucesso para sessão {session_id}")
            return agent
            
        except Exception as e:
            logger.error(f"Erro ao criar agente: {e}")
            raise
    
    async def run_agent(
        self,
        message: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        model_name: str = "gpt-4o",
    ) -> str:
        """
        Executa o agente com uma mensagem e retorna a resposta.
        
        Args:
            message: Mensagem do usuário
            user_id: ID do usuário
            session_id: ID da sessão
            model_name: Nome do modelo OpenAI
            
        Returns:
            str: Resposta do agente
        """
        try:
            agent = self.get_agent(
                user_id=user_id,
                session_id=session_id,
                model_name=model_name
            )
            
            # Executa o agente
            response = agent.run(message)
            
            # Extrai o conteúdo da resposta
            if hasattr(response, 'content'):
                return response.content
            elif isinstance(response, str):
                return response
            else:
                return str(response)
                
        except Exception as e:
            logger.error(f"Erro ao executar agente: {e}")
            raise
    
    def clear_cache(self, user_id: Optional[str] = None, session_id: Optional[str] = None):
        """
        Limpa o cache de agentes.
        
        Args:
            user_id: Se fornecido, limpa apenas agentes deste usuário
            session_id: Se fornecido, limpa apenas agentes desta sessão
        """
        if user_id or session_id:
            # Limpa cache específico
            keys_to_remove = []
            for key in self._agent_cache.keys():
                key_parts = key.split('_')
                if (user_id and key_parts[0] == user_id) or (session_id and key_parts[1] == session_id):
                    keys_to_remove.append(key)
            
            for key in keys_to_remove:
                del self._agent_cache[key]
        else:
            # Limpa todo o cache
            self._agent_cache.clear()
        
        logger.info("Cache de agentes limpo")


# Instância global do serviço
agent_service = AgentService()