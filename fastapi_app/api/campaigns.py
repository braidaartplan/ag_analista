from fastapi import APIRouter, HTTPException, Depends, status, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from fastapi_app.api.auth import get_current_user
from fastapi_app.services.campaign_service import campaign_service

router = APIRouter()

class MetricResponse(BaseModel):
    metric_name: str
    value: float
    formatted_value: str

class ClientResponse(BaseModel):
    id: str
    name: str
    active_campaigns: int

class CampaignResponse(BaseModel):
    id: str
    name: str
    client_name: str
    status: str
    start_date: Optional[date]
    end_date: Optional[date]
    budget: Optional[float]

class VehicleResponse(BaseModel):
    id: str
    name: str
    type: str

class CampaignSummaryResponse(BaseModel):
    campaign_id: str
    campaign_name: str
    client_name: str
    total_impressions: int
    total_clicks: int
    total_cost: float
    ctr: float
    cpm: float
    cpc: float

class VehiclePerformanceResponse(BaseModel):
    vehicle_name: str
    impressions: int
    clicks: int
    cost: float
    ctr: float
    cpm: float
    cpc: float

@router.get("/metrics", response_model=List[MetricResponse])
async def get_campaign_metrics(
    campaign_id: Optional[str] = Query(None, description="ID da campanha específica"),
    start_date: Optional[date] = Query(None, description="Data de início do período"),
    end_date: Optional[date] = Query(None, description="Data de fim do período"),
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter métricas de campanhas"""
    try:
        metrics = await campaign_service.get_campaign_metrics(
            campaign_id=campaign_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return [
            {
                "metric_name": metric["name"],
                "value": metric["value"],
                "formatted_value": metric["formatted_value"]
            }
            for metric in metrics
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar métricas: {str(e)}"
        )

@router.get("/clients", response_model=List[ClientResponse])
async def get_clients(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter lista de clientes"""
    try:
        clients = await campaign_service.get_clients()
        return [
            {
                "id": client["id"],
                "name": client["name"],
                "active_campaigns": client.get("active_campaigns", 0)
            }
            for client in clients
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar clientes: {str(e)}"
        )

@router.get("/campaigns", response_model=List[CampaignResponse])
async def get_campaigns(
    client_id: Optional[str] = Query(None, description="ID do cliente"),
    status_filter: Optional[str] = Query(None, description="Filtro por status"),
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter lista de campanhas"""
    try:
        campaigns = await campaign_service.get_campaigns(
            client_id=client_id,
            status_filter=status_filter
        )
        
        return [
            {
                "id": campaign["id"],
                "name": campaign["name"],
                "client_name": campaign["client_name"],
                "status": campaign["status"],
                "start_date": campaign.get("start_date"),
                "end_date": campaign.get("end_date"),
                "budget": campaign.get("budget")
            }
            for campaign in campaigns
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar campanhas: {str(e)}"
        )

@router.get("/vehicles", response_model=List[VehicleResponse])
async def get_vehicles(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter lista de veículos"""
    try:
        vehicles = await campaign_service.get_vehicles()
        return [
            {
                "id": vehicle["id"],
                "name": vehicle["name"],
                "type": vehicle.get("type", "")
            }
            for vehicle in vehicles
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar veículos: {str(e)}"
        )

@router.get("/campaigns/{campaign_id}/summary", response_model=CampaignSummaryResponse)
async def get_campaign_summary(
    campaign_id: str,
    start_date: Optional[date] = Query(None, description="Data de início do período"),
    end_date: Optional[date] = Query(None, description="Data de fim do período"),
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter resumo detalhado de uma campanha"""
    try:
        summary = await campaign_service.get_campaign_summary(
            campaign_id=campaign_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return {
            "campaign_id": summary["campaign_id"],
            "campaign_name": summary["campaign_name"],
            "client_name": summary["client_name"],
            "total_impressions": summary["total_impressions"],
            "total_clicks": summary["total_clicks"],
            "total_cost": summary["total_cost"],
            "ctr": summary["ctr"],
            "cpm": summary["cpm"],
            "cpc": summary["cpc"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar resumo da campanha: {str(e)}"
        )

@router.get("/campaigns/{campaign_id}/vehicles", response_model=List[VehiclePerformanceResponse])
async def get_campaign_vehicle_performance(
    campaign_id: str,
    start_date: Optional[date] = Query(None, description="Data de início do período"),
    end_date: Optional[date] = Query(None, description="Data de fim do período"),
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter performance por veículo de uma campanha"""
    try:
        performance = await campaign_service.get_vehicle_performance(
            campaign_id=campaign_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return [
            {
                "vehicle_name": perf["vehicle_name"],
                "impressions": perf["impressions"],
                "clicks": perf["clicks"],
                "cost": perf["cost"],
                "ctr": perf["ctr"],
                "cpm": perf["cpm"],
                "cpc": perf["cpc"]
            }
            for perf in performance
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar performance por veículo: {str(e)}"
        )

@router.get("/agent-instructions")
async def get_agent_instructions(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter instruções do agente de análise"""
    try:
        instructions = await campaign_service.get_agent_instructions()
        return {"instructions": instructions}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar instruções do agente: {str(e)}"
        )

@router.post("/analyze")
async def analyze_campaign_data(
    query: str,
    campaign_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para análise de dados de campanha usando IA"""
    try:
        # TODO: Integrar com o sistema de IA para análise
        # Por enquanto, retorna resposta simulada
        analysis_result = {
            "query": query,
            "campaign_id": campaign_id,
            "analysis": f"Análise simulada para: {query}",
            "recommendations": [
                "Recomendação 1 baseada nos dados",
                "Recomendação 2 para otimização",
                "Recomendação 3 para performance"
            ],
            "timestamp": datetime.now()
        }
        
        return analysis_result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao analisar dados: {str(e)}"
        )