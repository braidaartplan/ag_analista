from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List
from fastapi_app.api.auth import get_current_user

router = APIRouter()

class ModelResponse(BaseModel):
    id: str
    name: str
    description: str
    provider: str

@router.get("/", response_model=List[ModelResponse])
async def get_available_models(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter lista de modelos disponíveis"""
    models = [
        {
            "id": "gpt-4o",
            "name": "GPT-4o",
            "description": "Modelo mais avançado da OpenAI com capacidades multimodais",
            "provider": "OpenAI"
        },
        {
            "id": "gpt-4o-mini",
            "name": "GPT-4o Mini",
            "description": "Versão otimizada do GPT-4o para tarefas mais simples",
            "provider": "OpenAI"
        },
        {
            "id": "gpt-4-turbo",
            "name": "GPT-4 Turbo",
            "description": "Versão turbo do GPT-4 com melhor performance",
            "provider": "OpenAI"
        },
        {
            "id": "gpt-3.5-turbo",
            "name": "GPT-3.5 Turbo",
            "description": "Modelo rápido e eficiente para conversas",
            "provider": "OpenAI"
        },
        {
            "id": "gpt-4",
            "name": "GPT-4",
            "description": "Modelo GPT-4 padrão com alta qualidade de resposta",
            "provider": "OpenAI"
        }
    ]
    
    return models