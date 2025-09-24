from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from datetime import timedelta
from fastapi_app.services.auth_service import auth_service

router = APIRouter()
security = HTTPBearer()

def validate_artplan_email(email: str) -> bool:
    """Valida se o email pertence ao domínio @artplan.com.br"""
    return email.lower().endswith("@artplan.com.br")

class LoginRequest(BaseModel):
    email: str
    password: Optional[str] = None

class RegisterRequest(BaseModel):
    email: str
    name: str
    password: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

class UserResponse(BaseModel):
    id: str
    email: str
    name: str

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Dependency para obter usuário atual do token JWT"""
    token = credentials.credentials
    payload = auth_service.verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = auth_service.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Endpoint de login com email e senha opcional"""
    # Validar domínio do email
    if not validate_artplan_email(request.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas emails do domínio @artplan.com.br são permitidos"
        )
    
    success, message, user_data = auth_service.authenticate_user(
        request.email, 
        request.password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=message
        )
    
    # Cria token JWT
    access_token = auth_service.create_access_token(
        data={"sub": user_data["id"], "email": user_data["email"]}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_data
    }

@router.post("/register", response_model=TokenResponse)
async def register(request: RegisterRequest):
    """Endpoint de registro de usuário"""
    # Validar domínio do email
    if not validate_artplan_email(request.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas emails do domínio @artplan.com.br são permitidos"
        )
    
    success, message, user_id = auth_service.create_user(
        request.email,
        request.name,
        request.password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    # Busca dados do usuário criado
    user_data = auth_service.get_user_by_id(user_id)
    
    # Cria token JWT
    access_token = auth_service.create_access_token(
        data={"sub": user_data["id"], "email": user_data["email"]}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_data["id"],
            "email": user_data["email"],
            "name": user_data["name"]
        }
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Endpoint para obter dados do usuário atual"""
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "name": current_user["name"]
    }

@router.put("/password")
async def update_password(
    new_password: str,
    current_user: dict = Depends(get_current_user)
):
    """Endpoint para atualizar senha do usuário"""
    success, message = auth_service.update_user_password(
        current_user["id"],
        new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"message": message}