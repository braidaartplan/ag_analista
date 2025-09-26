from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserPromptCreate(BaseModel):
    title: str
    content: str
    description: Optional[str] = None

class UserPromptUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    description: Optional[str] = None

class UserPromptResponse(BaseModel):
    id: str
    user_id: str
    title: str
    content: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool = True

class SystemPromptResponse(BaseModel):
    id: str
    name: str
    title: str
    content: str
    description: Optional[str] = None
    file_path: str