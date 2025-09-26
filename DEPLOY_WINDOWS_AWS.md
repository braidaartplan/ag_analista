# Guia de Deploy - Windows AWS

Este guia detalha como fazer o deploy da aplicação AG Analista em uma máquina Windows na AWS.

## 📋 Pré-requisitos

### 1. Instância AWS EC2 Windows
- **Tipo recomendado**: t3.medium ou superior (2 vCPUs, 4GB RAM)
- **Sistema**: Windows Server 2019/2022
- **Armazenamento**: Mínimo 30GB SSD
- **Security Groups**: Portas 80, 443, 3389 (RDP) abertas

### 2. Software necessário na instância
- Docker Desktop for Windows
- Git for Windows
- PowerShell 5.1+ ou PowerShell Core

## 🚀 Passo a Passo do Deploy

### Etapa 1: Preparar a Instância AWS

1. **Conectar via RDP** à instância Windows
2. **Instalar Docker Desktop**:
   ```powershell
   # Baixar e instalar Docker Desktop
   Invoke-WebRequest -Uri "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe" -OutFile "DockerInstaller.exe"
   Start-Process -FilePath "DockerInstaller.exe" -Wait
   ```

3. **Instalar Git**:
   ```powershell
   # Baixar e instalar Git
   Invoke-WebRequest -Uri "https://github.com/git-for-windows/git/releases/latest/download/Git-2.42.0.2-64-bit.exe" -OutFile "GitInstaller.exe"
   Start-Process -FilePath "GitInstaller.exe" -Wait
   ```

4. **Reiniciar a máquina** após as instalações

### Etapa 2: Clonar o Repositório

```powershell
# Navegar para o diretório desejado
cd C:\
mkdir apps
cd apps

# Clonar o repositório
git clone https://github.com/seu-usuario/ag_analista.git
cd ag_analista
```

### Etapa 3: Configurar Variáveis de Ambiente

1. **Copiar arquivo de exemplo**:
   ```powershell
   Copy-Item .env.production .env
   ```

2. **Editar o arquivo .env** com suas chaves reais:
   ```powershell
   notepad .env
   ```

   Preencher com:
   ```env
   # Configuração do Banco de Dados
   DB_SENHA=SuaSenhaMySQL123!

   # Chaves de API (obrigatórias)
   OPENAI_API_KEY=sk-...
   TAVILY_API_KEY=tvly-...
   AGNO_API_KEY=agno_...
   OPEN_ROUTER_API_KEY=sk-or-...

   # Configuração JWT
   JWT_SECRET_KEY=uma_chave_muito_segura_e_aleatoria_de_pelo_menos_32_caracteres
   JWT_ALGORITHM=HS256

   # URL da API (ajustar para seu domínio)
   VITE_API_URL=http://seu-dominio.com:8000

   ENV=production
   ```

### Etapa 4: Configurar Firewall do Windows

```powershell
# Abrir portas necessárias no firewall
New-NetFirewallRule -DisplayName "AG Analista Frontend" -Direction Inbound -Protocol TCP -LocalPort 3000 -Action Allow
New-NetFirewallRule -DisplayName "AG Analista Backend" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
New-NetFirewallRule -DisplayName "MySQL" -Direction Inbound -Protocol TCP -LocalPort 3306 -Action Allow
```

### Etapa 5: Build e Deploy com Docker

1. **Iniciar Docker Desktop** (se não estiver rodando)

2. **Build das imagens**:
   ```powershell
   # Build de todas as imagens
   docker-compose build
   ```

3. **Iniciar os serviços**:
   ```powershell
   # Iniciar apenas os serviços principais (sem Streamlit legado)
   docker-compose up -d frontend fastapi mysql

   # OU iniciar todos os serviços incluindo Streamlit
   docker-compose --profile legacy up -d
   ```

4. **Verificar se os serviços estão rodando**:
   ```powershell
   docker-compose ps
   ```

### Etapa 6: Configurar Domínio e SSL (Opcional)

Para produção, recomenda-se:

1. **Configurar um domínio** apontando para o IP público da instância
2. **Usar um proxy reverso** (nginx) com SSL
3. **Configurar certificado SSL** (Let's Encrypt)

## 🔧 Scripts de Gerenciamento

### Script de Inicialização (start.ps1)

```powershell
# Arquivo: start.ps1
Write-Host "Iniciando AG Analista..." -ForegroundColor Green

# Verificar se Docker está rodando
$dockerStatus = Get-Process "Docker Desktop" -ErrorAction SilentlyContinue
if (-not $dockerStatus) {
    Write-Host "Iniciando Docker Desktop..." -ForegroundColor Yellow
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Start-Sleep 30
}

# Navegar para o diretório da aplicação
Set-Location "C:\apps\ag_analista"

# Atualizar código (opcional)
# git pull origin main

# Iniciar serviços
Write-Host "Iniciando serviços..." -ForegroundColor Yellow
docker-compose up -d frontend fastapi mysql

# Verificar status
Write-Host "Status dos serviços:" -ForegroundColor Green
docker-compose ps

Write-Host "AG Analista iniciado com sucesso!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000" -ForegroundColor Cyan
```

### Script de Parada (stop.ps1)

```powershell
# Arquivo: stop.ps1
Write-Host "Parando AG Analista..." -ForegroundColor Yellow

Set-Location "C:\apps\ag_analista"

# Parar serviços
docker-compose down

Write-Host "AG Analista parado com sucesso!" -ForegroundColor Green
```

### Script de Atualização (update.ps1)

```powershell
# Arquivo: update.ps1
Write-Host "Atualizando AG Analista..." -ForegroundColor Green

Set-Location "C:\apps\ag_analista"

# Parar serviços
Write-Host "Parando serviços..." -ForegroundColor Yellow
docker-compose down

# Atualizar código
Write-Host "Atualizando código..." -ForegroundColor Yellow
git pull origin main

# Rebuild imagens
Write-Host "Rebuilding imagens..." -ForegroundColor Yellow
docker-compose build

# Reiniciar serviços
Write-Host "Reiniciando serviços..." -ForegroundColor Yellow
docker-compose up -d frontend fastapi mysql

Write-Host "Atualização concluída!" -ForegroundColor Green
```

## 🔍 Monitoramento e Logs

### Visualizar logs:
```powershell
# Logs de todos os serviços
docker-compose logs -f

# Logs de um serviço específico
docker-compose logs -f frontend
docker-compose logs -f fastapi
docker-compose logs -f mysql
```

### Verificar status dos containers:
```powershell
docker-compose ps
docker stats
```

## 🛠️ Troubleshooting

### Problemas Comuns:

1. **Docker não inicia**:
   - Verificar se a virtualização está habilitada no BIOS
   - Reiniciar o serviço Docker
   - Verificar logs do Docker Desktop

2. **Erro de conexão com banco**:
   - Verificar se o MySQL está rodando: `docker-compose ps mysql`
   - Verificar logs: `docker-compose logs mysql`
   - Verificar variáveis de ambiente

3. **Frontend não carrega**:
   - Verificar se a porta 3000 está aberta no firewall
   - Verificar se o VITE_API_URL está correto no .env
   - Verificar logs: `docker-compose logs frontend`

4. **API não responde**:
   - Verificar se a porta 8000 está aberta
   - Verificar se todas as chaves de API estão configuradas
   - Verificar logs: `docker-compose logs fastapi`

### Comandos úteis:

```powershell
# Reiniciar um serviço específico
docker-compose restart fastapi

# Rebuild e reiniciar
docker-compose up -d --build frontend

# Limpar containers e volumes
docker-compose down -v
docker system prune -a

# Backup do banco de dados
docker-compose exec mysql mysqldump -u root -p campanhas > backup.sql
```

## 🔒 Segurança

### Recomendações importantes:

1. **Alterar senhas padrão** do MySQL
2. **Usar chaves JWT seguras** (mínimo 32 caracteres)
3. **Configurar SSL/HTTPS** para produção
4. **Restringir acesso** via Security Groups da AWS
5. **Manter sistema atualizado**
6. **Fazer backups regulares** do banco de dados

## 📊 Monitoramento de Recursos

### Verificar uso de recursos:
```powershell
# CPU e memória dos containers
docker stats

# Espaço em disco
Get-WmiObject -Class Win32_LogicalDisk | Select-Object DeviceID, @{Name="Size(GB)";Expression={[math]::Round($_.Size/1GB,2)}}, @{Name="FreeSpace(GB)";Expression={[math]::Round($_.FreeSpace/1GB,2)}}

# Processos do sistema
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10
```

## 🎯 URLs de Acesso

Após o deploy bem-sucedido:

- **Frontend (React)**: http://seu-ip-publico:3000
- **Backend API**: http://seu-ip-publico:8000
- **Documentação API**: http://seu-ip-publico:8000/docs
- **Streamlit (se habilitado)**: http://seu-ip-publico:8501

## 📞 Suporte

Em caso de problemas:
1. Verificar logs dos containers
2. Consultar este guia de troubleshooting
3. Verificar configurações de rede e firewall
4. Contatar o suporte técnico se necessário