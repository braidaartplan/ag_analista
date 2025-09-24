import os
import sqlite3
from typing import Optional, Dict, List, Any
from pathlib import Path

def init_campaign_database():
    """Inicializa o banco de dados SQLite para campanhas"""
    conn = sqlite3.connect('campaigns.db')
    cursor = conn.cursor()
    
    # Criar tabela de métricas se não existir
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Metricas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Cliente TEXT,
            Campanha TEXT,
            Veiculo TEXT,
            Data TEXT,
            Impressoes INTEGER DEFAULT 0,
            Cliques INTEGER DEFAULT 0,
            Investimento REAL DEFAULT 0.0,
            CPC REAL DEFAULT 0.0,
            CPM REAL DEFAULT 0.0,
            CTR REAL DEFAULT 0.0,
            Conversoes INTEGER DEFAULT 0,
            CPA REAL DEFAULT 0.0,
            ROAS REAL DEFAULT 0.0
        )
    ''')
    
    # Inserir dados de exemplo se a tabela estiver vazia
    cursor.execute('SELECT COUNT(*) FROM Metricas')
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ('Cliente A', 'Campanha Verão', 'Google Ads', '2024-01-15', 10000, 250, 500.0, 2.0, 50.0, 2.5, 15, 33.33, 4.0),
            ('Cliente A', 'Campanha Inverno', 'Facebook', '2024-01-16', 8000, 180, 400.0, 2.22, 50.0, 2.25, 12, 33.33, 3.5),
            ('Cliente B', 'Promoção Black Friday', 'Instagram', '2024-01-17', 15000, 450, 750.0, 1.67, 50.0, 3.0, 25, 30.0, 5.0),
            ('Cliente B', 'Lançamento Produto', 'Google Ads', '2024-01-18', 12000, 300, 600.0, 2.0, 50.0, 2.5, 18, 33.33, 4.2),
            ('Cliente C', 'Campanha Awareness', 'YouTube', '2024-01-19', 20000, 400, 800.0, 2.0, 40.0, 2.0, 20, 40.0, 3.8)
        ]
        cursor.executemany('''
            INSERT INTO Metricas (Cliente, Campanha, Veiculo, Data, Impressoes, Cliques, Investimento, CPC, CPM, CTR, Conversoes, CPA, ROAS)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_data)
    
    conn.commit()
    conn.close()

class CampaignService:
    """Serviço para análise e monitoramento de campanhas usando agentes de IA."""
    
    def __init__(self):
        init_campaign_database()
    
    def get_campaign_metrics(self, 
                                 client: Optional[str] = None,
                                 campaign: Optional[str] = None,
                                 vehicle: Optional[str] = None,
                                 start_date: Optional[str] = None,
                                 end_date: Optional[str] = None,
                                 limit: int = 100) -> List[Dict[str, Any]]:
        """Busca métricas de campanhas com filtros opcionais
        
        Args:
            client: Nome do cliente para filtrar
            campaign: Nome da campanha para filtrar
            vehicle: Veículo/plataforma para filtrar
            start_date: Data inicial (formato: YYYY-MM-DD)
            end_date: Data final (formato: YYYY-MM-DD)
            limit: Limite de registros retornados
            
        Returns:
            List[Dict]: Lista de métricas das campanhas
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            # Constrói a query base
            query = """
                SELECT Cliente, Campanha, Veiculo, Data, Impressoes, Cliques, 
                       Investimento, CPC, CPM, CTR, Conversoes, CPA, ROAS
                FROM Metricas 
                WHERE 1=1
            """
            params = []
            
            # Adiciona filtros condicionalmente
            if client:
                query += " AND Cliente LIKE ?"
                params.append(f"%{client}%")
            
            if campaign:
                query += " AND Campanha LIKE ?"
                params.append(f"%{campaign}%")
            
            if vehicle:
                query += " AND Veiculo LIKE ?"
                params.append(f"%{vehicle}%")
            
            if start_date:
                query += " AND Data >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND Data <= ?"
                params.append(end_date)
            
            query += " ORDER BY Data DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            result = cursor.fetchall()
            
            # Converte resultado para lista de dicionários
            metrics = []
            for row in result:
                metrics.append({
                    "cliente": row[0],
                    "campanha": row[1],
                    "veiculo": row[2],
                    "data": row[3],
                    "impressoes": row[4],
                    "cliques": row[5],
                    "investimento": float(row[6]) if row[6] else 0.0,
                    "cpc": float(row[7]) if row[7] else 0.0,
                    "cpm": float(row[8]) if row[8] else 0.0,
                    "ctr": float(row[9]) if row[9] else 0.0,
                    "conversoes": row[10],
                    "cpa": float(row[11]) if row[11] else 0.0,
                    "roas": float(row[12]) if row[12] else 0.0
                })
            
            conn.close()
            return metrics
            
        except Exception as e:
            print(f"Erro ao buscar métricas de campanhas: {e}")
            return []
    
    def get_clients(self) -> List[str]:
        """Busca lista de clientes únicos
        
        Returns:
            List[str]: Lista de nomes de clientes
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            query = "SELECT DISTINCT Cliente FROM Metricas ORDER BY Cliente"
            cursor.execute(query)
            result = cursor.fetchall()
            
            conn.close()
            return [row[0] for row in result if row[0]]
            
        except Exception as e:
            print(f"Erro ao buscar clientes: {e}")
            return []
    
    def get_campaigns(self, client: Optional[str] = None) -> List[str]:
        """Busca lista de campanhas, opcionalmente filtradas por cliente
        
        Args:
            client: Nome do cliente para filtrar
            
        Returns:
            List[str]: Lista de nomes de campanhas
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            if client:
                query = "SELECT DISTINCT Campanha FROM Metricas WHERE Cliente = ? ORDER BY Campanha"
                cursor.execute(query, (client,))
            else:
                query = "SELECT DISTINCT Campanha FROM Metricas ORDER BY Campanha"
                cursor.execute(query)
            
            result = cursor.fetchall()
            conn.close()
            return [row[0] for row in result if row[0]]
            
        except Exception as e:
            print(f"Erro ao buscar campanhas: {e}")
            return []
    
    def get_vehicles(self) -> List[str]:
        """Busca lista de veículos/plataformas únicos
        
        Returns:
            List[str]: Lista de veículos
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            query = "SELECT DISTINCT Veiculo FROM Metricas ORDER BY Veiculo"
            cursor.execute(query)
            result = cursor.fetchall()
            
            conn.close()
            return [row[0] for row in result if row[0]]
            
        except Exception as e:
            print(f"Erro ao buscar veículos: {e}")
            return []
    
    def get_campaign_summary(self, 
                                 client: Optional[str] = None,
                                 campaign: Optional[str] = None,
                                 start_date: Optional[str] = None,
                                 end_date: Optional[str] = None) -> Dict[str, Any]:
        """Gera resumo consolidado de campanhas
        
        Args:
            client: Nome do cliente para filtrar
            campaign: Nome da campanha para filtrar
            start_date: Data inicial (formato: YYYY-MM-DD)
            end_date: Data final (formato: YYYY-MM-DD)
            
        Returns:
            Dict: Resumo consolidado das métricas
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            # Constrói a query de agregação
            query = """
                SELECT 
                    COUNT(*) as total_registros,
                    SUM(Impressoes) as total_impressoes,
                    SUM(Cliques) as total_cliques,
                    SUM(Investimento) as total_investimento,
                    AVG(CPC) as cpc_medio,
                    AVG(CPM) as cpm_medio,
                    AVG(CTR) as ctr_medio,
                    SUM(Conversoes) as total_conversoes,
                    AVG(CPA) as cpa_medio,
                    AVG(ROAS) as roas_medio
                FROM Metricas 
                WHERE 1=1
            """
            params = []
            
            # Adiciona filtros condicionalmente
            if client:
                query += " AND Cliente LIKE ?"
                params.append(f"%{client}%")
            
            if campaign:
                query += " AND Campanha LIKE ?"
                params.append(f"%{campaign}%")
            
            if start_date:
                query += " AND Data >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND Data <= ?"
                params.append(end_date)
            
            cursor.execute(query, params)
            result = cursor.fetchall()
            
            if result and result[0]:
                row = result[0]
                conn.close()
                return {
                    "total_registros": row[0] or 0,
                    "total_impressoes": row[1] or 0,
                    "total_cliques": row[2] or 0,
                    "total_investimento": float(row[3]) if row[3] else 0.0,
                    "cpc_medio": float(row[4]) if row[4] else 0.0,
                    "cpm_medio": float(row[5]) if row[5] else 0.0,
                    "ctr_medio": float(row[6]) if row[6] else 0.0,
                    "total_conversoes": row[7] or 0,
                    "cpa_medio": float(row[8]) if row[8] else 0.0,
                    "roas_medio": float(row[9]) if row[9] else 0.0
                }
            
            conn.close()
            return {}
            
        except Exception as e:
            print(f"Erro ao gerar resumo de campanhas: {e}")
            return {}
    
    def get_performance_by_vehicle(self, 
                                       client: Optional[str] = None,
                                       start_date: Optional[str] = None,
                                       end_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """Analisa performance por veículo/plataforma
        
        Args:
            client: Nome do cliente para filtrar
            start_date: Data inicial (formato: YYYY-MM-DD)
            end_date: Data final (formato: YYYY-MM-DD)
            
        Returns:
            List[Dict]: Performance por veículo
        """
        try:
            conn = sqlite3.connect('campaigns.db')
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    Veiculo,
                    SUM(Impressoes) as total_impressoes,
                    SUM(Cliques) as total_cliques,
                    SUM(Investimento) as total_investimento,
                    AVG(CPC) as cpc_medio,
                    AVG(CPM) as cpm_medio,
                    AVG(CTR) as ctr_medio,
                    SUM(Conversoes) as total_conversoes,
                    AVG(CPA) as cpa_medio,
                    AVG(ROAS) as roas_medio
                FROM Metricas 
                WHERE 1=1
            """
            params = []
            
            if client:
                query += " AND Cliente LIKE ?"
                params.append(f"%{client}%")
            
            if start_date:
                query += " AND Data >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND Data <= ?"
                params.append(end_date)
            
            query += " GROUP BY Veiculo ORDER BY total_investimento DESC"
            
            cursor.execute(query, params)
            result = cursor.fetchall()
            
            performance = []
            for row in result:
                performance.append({
                    "veiculo": row[0],
                    "total_impressoes": row[1] or 0,
                    "total_cliques": row[2] or 0,
                    "total_investimento": float(row[3]) if row[3] else 0.0,
                    "cpc_medio": float(row[4]) if row[4] else 0.0,
                    "cpm_medio": float(row[5]) if row[5] else 0.0,
                    "ctr_medio": float(row[6]) if row[6] else 0.0,
                    "total_conversoes": row[7] or 0,
                    "cpa_medio": float(row[8]) if row[8] else 0.0,
                    "roas_medio": float(row[9]) if row[9] else 0.0
                })
            
            conn.close()
            return performance
            
        except Exception as e:
            print(f"Erro ao analisar performance por veículo: {e}")
            return []
    
    def get_agent_instructions(self) -> str:
        """Retorna as instruções para o agente de análise de campanhas
        
        Returns:
            str: Instruções formatadas para o agente
        """
        instructions = """
        Sempre que precisar consultar dados, utilize a VIEW Metricas, que contém as seguintes colunas:
        - Cliente: Nome do cliente responsável pela campanha. Exemplos incluem: Eletrobras, BNDES, CNI, SEBRAE e SEBRAE RJ.
        - Campanha: Nome da campanha. Nem todas as campanhas estão ativas atualmente.
        - Veiculo: Plataforma em que os anúncios foram veiculados, como: Instagram, Facebook, TikTok, Pinterest, LinkedIn, Google Discovery, YouTube, entre outras.
        - Data: Data de ocorrência do registro.
        - Impressoes: Número de vezes que o anúncio foi exibido.
        - Cliques: Número de cliques recebidos pelo anúncio.
        - Investimento: Valor investido na campanha (em reais).
        - CPC: Custo por clique.
        - CPM: Custo por mil impressões.
        - CTR: Taxa de cliques (Click Through Rate).
        - Conversoes: Número de conversões obtidas.
        - CPA: Custo por aquisição.
        - ROAS: Retorno sobre o investimento em anúncios.
        
        Você deve sempre fornecer análises detalhadas e insights acionáveis baseados nos dados disponíveis.
        """
        
        return instructions.strip()

# Instância global do serviço de campanhas
campaign_service = CampaignService()