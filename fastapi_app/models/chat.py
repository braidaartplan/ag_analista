from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date

class ChatFilters(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    cliente: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    session_id: str
    model_name: Optional[str] = "gpt-5-nano"
    filters: Optional[ChatFilters] = None
    uploaded_context: Optional[str] = None

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    session_id: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ChatSession(BaseModel):
    id: str
    title: str
    user_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ChatSessionCreate(BaseModel):
    title: Optional[str] = "Nova Conversa"

class ChatSessionUpdate(BaseModel):
    title: Optional[str] = None

class ChatHistory(BaseModel):
    session: ChatSession
    messages: List[ChatMessage]