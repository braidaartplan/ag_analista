# Script de Atualização - AG Analista
# Arquivo: update.ps1

param(
    [switch]$SkipBackup,
    [switch]$Force,
    [string]$Branch = "main"
)

Write-Host "=== AG ANALISTA - SCRIPT DE ATUALIZAÇÃO ===" -ForegroundColor Cyan
Write-Host ""

# Função para verificar se um comando existe
function Test-Command($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Verificar pré-requisitos
if (-not (Test-Command "git")) {
    Write-Host "❌ Git não encontrado. Instale o Git primeiro." -ForegroundColor Red
    exit 1
}

if (-not (Test-Command "docker")) {
    Write-Host "❌ Docker não encontrado. Instale o Docker Desktop primeiro." -ForegroundColor Red
    exit 1
}

# Navegar para o diretório da aplicação
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$appDir = Split-Path -Parent $scriptDir
Set-Location $appDir

Write-Host "📁 Diretório da aplicação: $appDir" -ForegroundColor Cyan

# Verificar se é um repositório Git
if (-not (Test-Path ".git")) {
    Write-Host "❌ Este não é um repositório Git válido" -ForegroundColor Red
    exit 1
}

# Verificar status do repositório
Write-Host "🔍 Verificando status do repositório..." -ForegroundColor Yellow

$gitStatus = git status --porcelain
if ($gitStatus -and -not $Force) {
    Write-Host "⚠️  Há alterações não commitadas no repositório:" -ForegroundColor Yellow
    git status --short
    Write-Host ""
    
    $response = Read-Host "Deseja continuar mesmo assim? Alterações locais podem ser perdidas. (y/N)"
    if ($response -ne "y" -and $response -ne "Y") {
        Write-Host "❌ Atualização cancelada" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "⚠️  Fazendo stash das alterações locais..." -ForegroundColor Yellow
    git stash push -m "Auto-stash antes da atualização - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
}

# Backup do banco de dados (se não foi pulado)
if (-not $SkipBackup) {
    Write-Host "💾 Fazendo backup do banco de dados..." -ForegroundColor Yellow
    
    $backupDir = "backups"
    if (-not (Test-Path $backupDir)) {
        New-Item -ItemType Directory -Path $backupDir | Out-Null
    }
    
    $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $backupFile = "$backupDir\backup_$timestamp.sql"
    
    try {
        # Verificar se MySQL está rodando
        $mysqlContainer = docker-compose ps -q mysql
        if ($mysqlContainer) {
            docker-compose exec -T mysql mysqldump -u root -p$env:DB_SENHA campanhas > $backupFile
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✅ Backup salvo em: $backupFile" -ForegroundColor Green
            } else {
                Write-Host "⚠️  Erro no backup, mas continuando..." -ForegroundColor Yellow
            }
        } else {
            Write-Host "ℹ️  MySQL não está rodando, pulando backup" -ForegroundColor Blue
        }
    } catch {
        Write-Host "⚠️  Erro no backup: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# Parar serviços
Write-Host "🛑 Parando serviços..." -ForegroundColor Yellow
docker-compose down

# Atualizar código
Write-Host "📥 Atualizando código do repositório..." -ForegroundColor Yellow

# Fetch das últimas alterações
git fetch origin

# Verificar se há atualizações disponíveis
$currentCommit = git rev-parse HEAD
$remoteCommit = git rev-parse "origin/$Branch"

if ($currentCommit -eq $remoteCommit) {
    Write-Host "ℹ️  Já está na versão mais recente" -ForegroundColor Blue
} else {
    Write-Host "📦 Atualizações disponíveis. Aplicando..." -ForegroundColor Green
    
    # Fazer pull das alterações
    git reset --hard "origin/$Branch"
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Código atualizado com sucesso" -ForegroundColor Green
        
        # Mostrar log das alterações
        Write-Host ""
        Write-Host "📋 Alterações aplicadas:" -ForegroundColor Cyan
        git log --oneline "$currentCommit..HEAD" | ForEach-Object {
            Write-Host "   $_" -ForegroundColor Gray
        }
    } else {
        Write-Host "❌ Erro ao atualizar código" -ForegroundColor Red
        exit 1
    }
}

# Verificar se houve mudanças nos arquivos Docker
$dockerFiles = @("docker-compose.yml", "docker/Dockerfile.frontend", "docker/Dockerfile.fastapi", "docker/Dockerfile.streamlit")
$dockerChanged = $false

foreach ($file in $dockerFiles) {
    if (Test-Path $file) {
        $changes = git diff "$currentCommit..HEAD" --name-only | Where-Object { $_ -eq $file }
        if ($changes) {
            $dockerChanged = $true
            break
        }
    }
}

# Rebuild imagens se necessário
if ($dockerChanged -or $Force) {
    Write-Host "🔨 Rebuilding imagens Docker..." -ForegroundColor Yellow
    docker-compose build --no-cache
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Imagens rebuilded com sucesso" -ForegroundColor Green
    } else {
        Write-Host "❌ Erro no build das imagens" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "ℹ️  Nenhuma alteração nos arquivos Docker detectada" -ForegroundColor Blue
}

# Verificar se arquivo .env precisa ser atualizado
if (Test-Path ".env.production") {
    $envProductionHash = Get-FileHash ".env.production" -Algorithm MD5
    
    if (Test-Path ".env") {
        $envHash = Get-FileHash ".env" -Algorithm MD5
        
        if ($envProductionHash.Hash -ne $envHash.Hash) {
            Write-Host "⚠️  O arquivo .env.production foi atualizado" -ForegroundColor Yellow
            Write-Host "   Verifique se há novas variáveis de ambiente necessárias" -ForegroundColor Yellow
            Write-Host "   Compare: fc .env .env.production" -ForegroundColor Gray
        }
    }
}

# Iniciar serviços atualizados
Write-Host "🚀 Iniciando serviços atualizados..." -ForegroundColor Green
docker-compose up -d frontend fastapi mysql

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Serviços iniciados com sucesso" -ForegroundColor Green
} else {
    Write-Host "❌ Erro ao iniciar serviços" -ForegroundColor Red
    exit 1
}

# Aguardar serviços iniciarem
Write-Host "⏳ Aguardando serviços iniciarem..." -ForegroundColor Yellow
Start-Sleep 15

# Verificar status dos serviços
Write-Host ""
Write-Host "📊 Status dos serviços:" -ForegroundColor Green
docker-compose ps

# Verificar saúde dos serviços
Write-Host ""
Write-Host "🔍 Verificando saúde dos serviços..." -ForegroundColor Yellow

$healthChecks = @{
    "Frontend" = "http://localhost:3000"
    "Backend API" = "http://localhost:8000/health"
}

foreach ($service in $healthChecks.GetEnumerator()) {
    try {
        $response = Invoke-WebRequest -Uri $service.Value -TimeoutSec 10 -UseBasicParsing
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ $($service.Key): OK" -ForegroundColor Green
        } else {
            Write-Host "⚠️  $($service.Key): Status $($response.StatusCode)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "❌ $($service.Key): Não acessível" -ForegroundColor Red
    }
}

# Limpeza de imagens antigas
Write-Host ""
Write-Host "🧹 Limpando imagens antigas..." -ForegroundColor Yellow
docker image prune -f | Out-Null

# Resumo da atualização
Write-Host ""
Write-Host "✅ Atualização concluída com sucesso!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Resumo:" -ForegroundColor Cyan
Write-Host "   Commit anterior: $($currentCommit.Substring(0,8))" -ForegroundColor White
Write-Host "   Commit atual:    $($remoteCommit.Substring(0,8))" -ForegroundColor White
Write-Host "   Branch:          $Branch" -ForegroundColor White

if (-not $SkipBackup -and (Test-Path $backupFile)) {
    Write-Host "   Backup:          $backupFile" -ForegroundColor White
}

Write-Host ""
Write-Host "🌐 URLs de Acesso:" -ForegroundColor Cyan
Write-Host "   Frontend:        http://localhost:3000" -ForegroundColor White
Write-Host "   Backend API:     http://localhost:8000" -ForegroundColor White
Write-Host "   Documentação:    http://localhost:8000/docs" -ForegroundColor White

Write-Host ""
Write-Host "💡 Comandos úteis:" -ForegroundColor Cyan
Write-Host "   Ver logs:        docker-compose logs -f" -ForegroundColor White
Write-Host "   Parar serviços:  .\scripts\stop.ps1" -ForegroundColor White
Write-Host "   Reiniciar:       .\scripts\start.ps1" -ForegroundColor White
Write-Host ""