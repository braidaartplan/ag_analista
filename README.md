# Analista de Campanhas

Sistema de análise de campanhas de marketing digital com IA, disponível em duas versões:

- **Streamlit** (versão atual em produção)
- **FastAPI** (nova versão em desenvolvimento)

## 🏗️ Estrutura do Projeto

```
ag_analista/
├── streamlit_app/          # Aplicação Streamlit (versão atual)
│   ├── app.py             # Interface principal
│   ├── auth_service.py    # Autenticação
│   ├── chat_manager.py    # Gerenciamento de chat
│   ├── monitor_campanhas.py # Agente de análise
│   └── ...
├── fastapi_app/           # Aplicação FastAPI (nova versão)
│   ├── main.py           # Aplicação principal
│   ├── api/              # Endpoints da API
│   ├── models/           # Modelos Pydantic
│   ├── services/         # Lógica de negócio
│   └── templates/        # Templates HTML
├── shared/               # Código compartilhado
│   ├── config.py        # Configurações
│   ├── database.py      # Conexão com banco
│   └── ...
├── docker/              # Configurações Docker
├── tests/               # Testes automatizados
└── docker-compose.yml   # Orquestração de containers
```

## 🚀 Como Executar

### Desenvolvimento Local

#### Streamlit (Versão Atual)
```bash
cd streamlit_app
uv run streamlit run app.py
```

#### FastAPI (Nova Versão)
```bash
cd fastapi_app
uv run uvicorn main:app --reload
```

### Docker (Recomendado)

```bash
# Executar ambas as versões
docker-compose up -d

# Apenas Streamlit
docker-compose up streamlit

# Apenas FastAPI
docker-compose up fastapi
```

### Acessos

- **Streamlit**: http://localhost:8501
- **FastAPI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Nginx (Proxy)**: http://localhost

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` baseado no `.env.example`:

```bash
# Banco de dados
DB_HOST=localhost
DB_NOME=campanhas
DB_USUARIO=root
DB_SENHA=sua_senha

# OpenAI
OPENAI_API_KEY=sua_chave_openai

# JWT (apenas FastAPI)
JWT_SECRET_KEY=sua_chave_secreta
```

### Banco de Dados

O sistema usa MySQL. As tabelas são criadas automaticamente na primeira execução.

## 📊 Funcionalidades

### Streamlit (Atual)
- ✅ Interface de chat interativa
- ✅ Upload de arquivos (PDF, CSV)
- ✅ Autenticação por email
- ✅ Filtros por cliente e data
- ✅ Histórico de conversas
- ✅ Análise de campanhas com IA

### FastAPI (Em Desenvolvimento)
- ✅ API REST completa
- ✅ Autenticação JWT
- ✅ Documentação automática
- ✅ Upload de arquivos
- 🔄 Interface web (em desenvolvimento)
- 🔄 Migração de dados

## 🧪 Testes

```bash
# Testes Streamlit
pytest tests/streamlit_tests/

# Testes FastAPI
pytest tests/fastapi_tests/

# Todos os testes
pytest
```

## 🚢 Deploy

### Produção Streamlit (Atual)
A versão Streamlit está em produção e funcionando normalmente.

### Produção FastAPI (Planejado)
A migração para FastAPI será feita gradualmente:

1. **Fase 1**: Deploy paralelo em staging
2. **Fase 2**: Testes de carga e performance
3. **Fase 3**: Migração gradual de usuários
4. **Fase 4**: Descontinuação do Streamlit

## 🔄 Migração Streamlit → FastAPI

### Vantagens da Migração

- **Performance**: Melhor handling de múltiplos usuários
- **Escalabilidade**: Suporte nativo a async/await
- **Flexibilidade**: API pode ser consumida por qualquer frontend
- **Manutenibilidade**: Separação clara entre backend e frontend
- **Integrações**: Webhooks, mobile apps, etc.

### Mapeamento de Funcionalidades

| Streamlit | FastAPI | Status |
|-----------|---------|--------|
| `st.chat_input()` | `POST /api/chat/chat` | ✅ |
| `st.file_uploader()` | `POST /api/upload/files` | ✅ |
| `st.session_state` | JWT + Database | ✅ |
| `st.sidebar` | API endpoints | ✅ |
| `authenticate_user()` | `POST /api/auth/login` | ✅ |

## 📚 Documentação

- **API FastAPI**: http://localhost:8000/docs
- **Modelos de Dados**: Ver `fastapi_app/models/`
- **Configurações**: Ver `shared/config.py`

## 🤝 Contribuição

1. Crie uma branch para sua feature
2. Implemente as mudanças
3. Adicione testes
4. Faça commit e push
5. Abra um Pull Request

## 📝 Licença

Este projeto é propriedade da Artplan.