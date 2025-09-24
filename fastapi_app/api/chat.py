from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from fastapi_app.api.auth import get_current_user
from fastapi_app.services.chat_service import chat_service
from fastapi_app.services.agent_service import agent_service

router = APIRouter()

class MessageRequest(BaseModel):
    content: str
    session_id: Optional[str] = None
    model_name: Optional[str] = "gpt-5-nano"

class MessageResponse(BaseModel):
    id: str
    session_id: str
    content: str
    role: str
    timestamp: datetime

class SessionResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

class ChatResponse(BaseModel):
    message: MessageResponse
    session: SessionResponse

@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: MessageRequest,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para enviar mensagem e obter resposta do chat"""
    try:
        # Se não há session_id, cria uma nova sessão
        if not request.session_id:
            session_id = chat_service.create_session(current_user["id"])
        else:
            session_id = request.session_id
        
        # Salvar mensagem do usuário
        user_message_id = chat_service.add_message(session_id, "user", request.content)
        
        # Gera resposta usando o agente de IA
        try:
            ai_response = await agent_service.run_agent(
                message=request.content,
                user_id=current_user["id"],
                session_id=session_id,
                model_name=request.model_name
            )
        except Exception as e:
            # Em caso de erro no agente, usa resposta de fallback
            ai_response = f"Desculpe, ocorreu um erro ao processar sua solicitação. Erro: {str(e)}"
        
        # Salva resposta da IA
        ai_message_id = chat_service.add_message(session_id, "assistant", ai_response)
        
        # Busca dados da sessão
        session_data = chat_service.get_session(session_id)
        
        # Atualiza título da sessão se necessário
        if not session_data.get("title") or session_data["title"] == "Nova Conversa":
            title = chat_service.generate_session_title(request.content)
            chat_service.update_session_title(session_id, current_user["id"], title)
            session_data["title"] = title
        
        return {
            "message": {
                "id": ai_message_id,
                "session_id": session_id,
                "content": ai_response,
                "role": "assistant",
                "timestamp": datetime.now()
            },
            "session": {
                "id": session_data["id"],
                "title": session_data["title"],
                "created_at": session_data["created_at"],
                "updated_at": session_data["updated_at"]
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar mensagem: {str(e)}"
        )

@router.get("/sessions", response_model=List[SessionResponse])
async def get_user_sessions(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter todas as sessões do usuário"""
    try:
        sessions = chat_service.get_user_sessions(current_user["id"])
        return [
            {
                "id": session["id"],
                "title": session["title"],
                "created_at": session["created_at"],
                "updated_at": session["updated_at"]
            }
            for session in sessions
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar sessões: {str(e)}"
        )

@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para obter mensagens de uma sessão específica"""
    try:
        messages = chat_service.get_session_messages(session_id)
        return [
            {
                "id": msg["id"],
                "session_id": msg["session_id"],
                "content": msg["content"],
                "role": msg["role"],
                "timestamp": msg["timestamp"]
            }
            for msg in messages
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao buscar mensagens: {str(e)}"
        )

@router.post("/sessions", response_model=SessionResponse)
async def create_session(current_user: dict = Depends(get_current_user)):
    """Endpoint para criar nova sessão de chat"""
    try:
        session_id = chat_service.create_session(current_user["id"])
        session_data = chat_service.get_session(session_id)
        
        return {
            "id": session_data["id"],
            "title": session_data["title"],
            "created_at": session_data["created_at"],
            "updated_at": session_data["updated_at"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar sessão: {str(e)}"
        )

@router.put("/sessions/{session_id}/title")
async def update_session_title(
    session_id: str,
    title: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para atualizar título da sessão"""
    try:
        success = chat_service.update_session_title(session_id, current_user["id"], title)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sessão não encontrada"
            )
        return {"message": "Título atualizado com sucesso"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar título: {str(e)}"
        )

@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para deletar sessão"""
    try:
        success = chat_service.delete_session(session_id, current_user["id"])
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sessão não encontrada"
            )
        return {"message": "Sessão deletada com sucesso"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao deletar sessão: {str(e)}"
        )