from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
from fastapi_app.api.auth import get_current_user
from fastapi_app.services.prompt_service import prompt_service
from fastapi_app.models.prompts import (
    UserPromptCreate, 
    UserPromptUpdate, 
    UserPromptResponse, 
    SystemPromptResponse
)

router = APIRouter()

@router.get("/system", response_model=List[SystemPromptResponse])
async def get_system_prompts(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter lista de prompts de sistema"""
    try:
        return prompt_service.get_system_prompts()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar prompts de sistema: {str(e)}"
        )

@router.get("/system/{prompt_name}")
async def get_system_prompt_content(
    prompt_name: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter conteúdo de um prompt de sistema específico"""
    try:
        content = prompt_service.get_system_prompt_content(prompt_name)
        if content is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt de sistema não encontrado"
            )
        return {"content": content}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar prompt de sistema: {str(e)}"
        )

@router.get("/user", response_model=List[UserPromptResponse])
async def get_user_prompts(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter prompts do usuário"""
    try:
        return prompt_service.get_user_prompts(current_user["id"])
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar prompts do usuário: {str(e)}"
        )

@router.post("/user", response_model=UserPromptResponse)
async def create_user_prompt(
    prompt: UserPromptCreate,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para criar um novo prompt do usuário"""
    try:
        return prompt_service.create_user_prompt(
            user_id=current_user["id"],
            title=prompt.title,
            content=prompt.content,
            description=prompt.description
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar prompt: {str(e)}"
        )

@router.put("/user/{prompt_id}", response_model=UserPromptResponse)
async def update_user_prompt(
    prompt_id: str,
    prompt: UserPromptUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para atualizar um prompt do usuário"""
    try:
        updated_prompt = prompt_service.update_user_prompt(
            user_id=current_user["id"],
            prompt_id=prompt_id,
            title=prompt.title,
            content=prompt.content,
            description=prompt.description
        )
        
        if updated_prompt is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt não encontrado"
            )
        
        return updated_prompt
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar prompt: {str(e)}"
        )

@router.delete("/user/{prompt_id}")
async def delete_user_prompt(
    prompt_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para deletar um prompt do usuário"""
    try:
        success = prompt_service.delete_user_prompt(current_user["id"], prompt_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt não encontrado"
            )
        
        return {"message": "Prompt deletado com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao deletar prompt: {str(e)}"
        )