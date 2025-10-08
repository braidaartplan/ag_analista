import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi_app.models.prompts import UserPromptResponse, SystemPromptResponse

class PromptService:
    def __init__(self):
        self.prompts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "prompts")
        self.user_prompts_file = os.path.join(os.path.dirname(__file__), "..", "data", "user_prompts.json")
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """Garante que o diretório de dados existe"""
        data_dir = os.path.dirname(self.user_prompts_file)
        os.makedirs(data_dir, exist_ok=True)
        
        # Cria arquivo de prompts do usuário se não existir
        if not os.path.exists(self.user_prompts_file):
            with open(self.user_prompts_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)

    def get_system_prompts(self) -> List[SystemPromptResponse]:
        """Retorna lista de prompts de sistema disponíveis"""
        prompts = []
        
        if not os.path.exists(self.prompts_dir):
            return prompts
            
        for filename in os.listdir(self.prompts_dir):
            if filename.endswith('.md') and filename != 'README.md':
                file_path = os.path.join(self.prompts_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Extrai título da primeira linha se for um header
                    lines = content.split('\n')
                    title = filename.replace('.md', '').replace('_', ' ').title()
                    description = None
                    
                    if lines and lines[0].startswith('# '):
                        title = lines[0][2:].strip()
                        # Procura por descrição nas primeiras linhas
                        for line in lines[1:5]:
                            if line.strip() and not line.startswith('#'):
                                description = line.strip()
                                break
                    
                    prompts.append(SystemPromptResponse(
                        id=filename.replace('.md', ''),
                        name=filename.replace('.md', ''),
                        title=title,
                        content=content,
                        description=description,
                        file_path=file_path
                    ))
                except Exception as e:
                    print(f"Erro ao ler prompt {filename}: {e}")
                    continue
        
        return prompts

    def get_system_prompt_content(self, prompt_name: str) -> Optional[str]:
        """Retorna o conteúdo de um prompt de sistema específico"""
        file_path = os.path.join(self.prompts_dir, f"{prompt_name}.md")
        
        if not os.path.exists(file_path):
            return None
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Erro ao ler prompt {prompt_name}: {e}")
            return None

    def _load_user_prompts(self) -> Dict[str, Any]:
        """Carrega prompts do usuário do arquivo JSON"""
        try:
            with open(self.user_prompts_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_user_prompts(self, prompts: Dict[str, Any]):
        """Salva prompts do usuário no arquivo JSON"""
        try:
            with open(self.user_prompts_file, 'w', encoding='utf-8') as f:
                json.dump(prompts, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"Erro ao salvar prompts do usuário: {e}")

    def get_user_prompts(self, user_id: str) -> List[UserPromptResponse]:
        """Retorna prompts do usuário"""
        all_prompts = self._load_user_prompts()
        user_prompts = all_prompts.get(user_id, {})
        
        prompts = []
        for prompt_id, prompt_data in user_prompts.items():
            prompts.append(UserPromptResponse(
                id=prompt_id,
                user_id=user_id,
                title=prompt_data.get('title', ''),
                content=prompt_data.get('content', ''),
                description=prompt_data.get('description'),
                created_at=datetime.fromisoformat(prompt_data.get('created_at', datetime.now().isoformat())),
                updated_at=datetime.fromisoformat(prompt_data['updated_at']) if prompt_data.get('updated_at') else None,
                is_active=prompt_data.get('is_active', True)
            ))
        
        return sorted(prompts, key=lambda x: x.created_at, reverse=True)

    def create_user_prompt(self, user_id: str, title: str, content: str, description: Optional[str] = None) -> UserPromptResponse:
        """Cria um novo prompt do usuário"""
        all_prompts = self._load_user_prompts()
        
        if user_id not in all_prompts:
            all_prompts[user_id] = {}
        
        # Gera ID único
        prompt_id = f"prompt_{len(all_prompts[user_id]) + 1}_{int(datetime.now().timestamp())}"
        
        now = datetime.now()
        prompt_data = {
            'title': title,
            'content': content,
            'description': description,
            'created_at': now.isoformat(),
            'updated_at': None,
            'is_active': True
        }
        
        all_prompts[user_id][prompt_id] = prompt_data
        self._save_user_prompts(all_prompts)
        
        return UserPromptResponse(
            id=prompt_id,
            user_id=user_id,
            title=title,
            content=content,
            description=description,
            created_at=now,
            updated_at=None,
            is_active=True
        )

    def update_user_prompt(self, user_id: str, prompt_id: str, title: Optional[str] = None, 
                          content: Optional[str] = None, description: Optional[str] = None) -> Optional[UserPromptResponse]:
        """Atualiza um prompt do usuário"""
        all_prompts = self._load_user_prompts()
        
        if user_id not in all_prompts or prompt_id not in all_prompts[user_id]:
            return None
        
        prompt_data = all_prompts[user_id][prompt_id]
        now = datetime.now()
        
        if title is not None:
            prompt_data['title'] = title
        if content is not None:
            prompt_data['content'] = content
        if description is not None:
            prompt_data['description'] = description
        
        prompt_data['updated_at'] = now.isoformat()
        
        self._save_user_prompts(all_prompts)
        
        return UserPromptResponse(
            id=prompt_id,
            user_id=user_id,
            title=prompt_data['title'],
            content=prompt_data['content'],
            description=prompt_data.get('description'),
            created_at=datetime.fromisoformat(prompt_data['created_at']),
            updated_at=now,
            is_active=prompt_data.get('is_active', True)
        )

    def delete_user_prompt(self, user_id: str, prompt_id: str) -> bool:
        """Deleta um prompt do usuário"""
        all_prompts = self._load_user_prompts()
        
        if user_id not in all_prompts or prompt_id not in all_prompts[user_id]:
            return False
        
        del all_prompts[user_id][prompt_id]
        self._save_user_prompts(all_prompts)
        return True

# Instância global do serviço
prompt_service = PromptService()