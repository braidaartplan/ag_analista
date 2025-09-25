from typing import List, Optional, Dict, Any
from datetime import date
import asyncio

class CampaignService:
    """Service for handling campaign-related operations"""
    
    async def get_campaign_metrics(self, campaign_id: Optional[str] = None, 
                                 start_date: Optional[date] = None, 
                                 end_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Get campaign metrics"""
        # Mock data - replace with actual database queries
        return [
            {
                "metric_name": "Impressões",
                "value": 125000.0,
                "formatted_value": "125,000"
            },
            {
                "metric_name": "Cliques",
                "value": 2500.0,
                "formatted_value": "2,500"
            },
            {
                "metric_name": "CTR",
                "value": 2.0,
                "formatted_value": "2.0%"
            }
        ]
    
    async def get_clients(self) -> List[Dict[str, Any]]:
        """Get list of clients"""
        # Mock data - replace with actual database queries
        return [
            {
                "id": "client_1",
                "name": "Cliente A",
                "active_campaigns": 5
            },
            {
                "id": "client_2", 
                "name": "Cliente B",
                "active_campaigns": 3
            }
        ]
    
    async def get_campaigns(self, client_id: Optional[str] = None, 
                          status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get list of campaigns"""
        # Mock data - replace with actual database queries
        return [
            {
                "id": "campaign_1",
                "name": "Campanha Verão 2024",
                "client_name": "Cliente A",
                "status": "active",
                "start_date": "2024-01-01",
                "end_date": "2024-03-31",
                "budget": 50000.0
            }
        ]
    
    async def get_vehicles(self) -> List[Dict[str, Any]]:
        """Get list of vehicles"""
        # Mock data - replace with actual database queries
        return [
            {
                "id": "vehicle_1",
                "name": "Google Ads",
                "type": "search"
            },
            {
                "id": "vehicle_2",
                "name": "Facebook Ads", 
                "type": "social"
            }
        ]
    
    async def get_campaign_summary(self, campaign_id: str, 
                                 start_date: Optional[date] = None,
                                 end_date: Optional[date] = None) -> Dict[str, Any]:
        """Get campaign summary"""
        # Mock data - replace with actual database queries
        return {
            "campaign_id": campaign_id,
            "campaign_name": "Campanha Verão 2024",
            "client_name": "Cliente A",
            "total_impressions": 125000,
            "total_clicks": 2500,
            "total_cost": 15000.0,
            "ctr": 2.0,
            "cpm": 120.0,
            "cpc": 6.0
        }
    
    async def get_vehicle_performance(self, campaign_id: str,
                                    start_date: Optional[date] = None,
                                    end_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Get vehicle performance for a campaign"""
        # Mock data - replace with actual database queries
        return [
            {
                "vehicle_name": "Google Ads",
                "impressions": 75000,
                "clicks": 1500,
                "cost": 9000.0,
                "ctr": 2.0,
                "cpm": 120.0,
                "cpc": 6.0
            },
            {
                "vehicle_name": "Facebook Ads",
                "impressions": 50000,
                "clicks": 1000,
                "cost": 6000.0,
                "ctr": 2.0,
                "cpm": 120.0,
                "cpc": 6.0
            }
        ]
    
    async def get_agent_instructions(self) -> Dict[str, Any]:
        """Get agent instructions"""
        return {
            "instructions": "Você é um analista especializado em campanhas publicitárias. Analise os dados fornecidos e forneça insights acionáveis.",
            "context": "Foque em métricas de performance, otimizações possíveis e recomendações estratégicas."
        }

# Create singleton instance
campaign_service = CampaignService()