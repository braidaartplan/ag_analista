from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
from pydantic import BaseModel
import shutil
from pathlib import Path
import os

from api.auth import get_current_user

router = APIRouter()

# Configuração de diretórios
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Tipos de arquivo permitidos
ALLOWED_EXTENSIONS = {".pdf", ".csv"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

class UploadResponse(BaseModel):
    message: str
    files_processed: int
    processed_text: str
    file_names: List[str]

@router.post("/files", response_model=UploadResponse)
async def upload_files(
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload e processamento de arquivos
    Substitui o file_uploader do Streamlit
    """
    
    if not files:
        raise HTTPException(status_code=400, detail="Nenhum arquivo enviado")
    
    processed_texts = []
    file_names = []
    user_dir = UPLOAD_DIR / current_user["user_id"]
    user_dir.mkdir(exist_ok=True)
    
    # Limpar arquivos anteriores do usuário
    for existing_file in user_dir.glob("*"):
        existing_file.unlink()
    
    for file in files:
        # Validar extensão
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"Tipo de arquivo não suportado: {file.filename}. Tipos permitidos: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Validar tamanho
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"Arquivo muito grande: {file.filename}. Tamanho máximo: 10MB"
            )
        
        # Salvar arquivo
        file_path = user_dir / file.filename
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        # Processar baseado no tipo
        try:
            if file_extension == '.pdf':
                text = await process_pdf(file_path)
            elif file_extension == '.csv':
                text = await process_csv(file_path)
            else:
                raise HTTPException(400, f"Processamento não implementado para: {file_extension}")
            
            processed_texts.append(text)
            file_names.append(file.filename)
            
        except Exception as e:
            # Remover arquivo com erro
            if file_path.exists():
                file_path.unlink()
            raise HTTPException(500, f"Erro ao processar {file.filename}: {str(e)}")
    
    return UploadResponse(
        message=f"{len(files)} arquivo(s) processado(s) com sucesso",
        files_processed=len(files),
        processed_text="\n\n".join(processed_texts),
        file_names=file_names
    )

async def process_pdf(file_path: Path) -> str:
    """Processar arquivo PDF"""
    # TODO: Implementar após mover lógica de processamento para shared
    # from agno.document.reader.pdf_reader import PDFReader
    # reader = PDFReader()
    # documents = list(reader.read(file_path))
    # return "\n\n".join(doc_text(doc) for doc in documents)
    
    return f"Conteúdo processado do PDF: {file_path.name}"

async def process_csv(file_path: Path) -> str:
    """Processar arquivo CSV"""
    # TODO: Implementar após mover lógica de processamento para shared
    # from agno.document.reader.csv_reader import CSVReader
    # reader = CSVReader()
    # documents = list(reader.read(file_path))
    # return "\n\n".join(doc_text(doc) for doc in documents)
    
    return f"Conteúdo processado do CSV: {file_path.name}"

@router.get("/files")
async def list_user_files(current_user: dict = Depends(get_current_user)):
    """Listar arquivos do usuário"""
    user_dir = UPLOAD_DIR / current_user["user_id"]
    if not user_dir.exists():
        return {"files": []}
    
    files = []
    for file_path in user_dir.iterdir():
        if file_path.is_file():
            files.append({
                "name": file_path.name,
                "size": file_path.stat().st_size,
                "modified": file_path.stat().st_mtime
            })
    
    return {"files": files}

@router.delete("/files/{filename}")
async def delete_file(
    filename: str,
    current_user: dict = Depends(get_current_user)
):
    """Deletar arquivo específico do usuário"""
    user_dir = UPLOAD_DIR / current_user["user_id"]
    file_path = user_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")
    
    file_path.unlink()
    return {"message": f"Arquivo {filename} deletado com sucesso"}

@router.delete("/files")
async def delete_all_files(current_user: dict = Depends(get_current_user)):
    """Deletar todos os arquivos do usuário"""
    user_dir = UPLOAD_DIR / current_user["user_id"]
    if user_dir.exists():
        for file_path in user_dir.glob("*"):
            file_path.unlink()
    
    return {"message": "Todos os arquivos foram deletados"}