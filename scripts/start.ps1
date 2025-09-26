# Script de Inicialização - AG Analista
# Arquivo: start.ps1

param(
    [switch]$IncludeLegacy,
    [switch]$Rebuild
)

Write-Host "=== AG ANALISTA - SCRIPT DE INICIALIZAÇÃO ===" -ForegroundColor Cyan
Write-Host ""

# Função para verificar se um comando existe
function Test-Command($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Verificar pré-requisitos
Write-Host "Verificando pré-requisitos..." -ForegroundColor Yellow

if (-not (Test-Command "docker")) {
    Write-Host "❌ Docker não encontrado. Instale o Docker Desktop primeiro." -ForegroundColor Red
    exit 1
}

if (-not (Test-Command "docker-compose")) {
    Write-Host "❌ Docker Compose não encontrado. Instale o Docker Desktop primeiro." -ForegroundColor Red
    exit 1
}

# Verificar se Docker está rodando
try {
    docker info | Out-Null
    Write-Host "✅ Docker está rodando" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Docker não está rodando. Tentando iniciar..." -ForegroundColor Yellow
    
    # Tentar iniciar Docker Desktop
    $dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dockerPath) {
        Start-Process $dockerPath
        Write-Host "Aguardando Docker inicializar..." -ForegroundColor Yellow
        
        # Aguardar até 60 segundos para Docker inicializar
        $timeout = 60
        $elapsed = 0
        while ($elapsed -lt $timeout) {
            try {
                docker info | Out-Null
                Write-Host "✅ Docker iniciado com sucesso" -ForegroundColor Green
                break
            } catch {
                Start-Sleep 5
                $elapsed += 5
                Write-Host "Aguardando... ($elapsed/$timeout segundos)" -ForegroundColor Yellow
            }
        }
        
        if ($elapsed -ge $timeout) {
            Write-Host "❌ Timeout ao iniciar Docker. Inicie manualmente e tente novamente." -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "❌ Docker Desktop não encontrado. Instale primeiro." -ForegroundColor Red
        exit 1
    }
}

# Navegar para o diretório da aplicação
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$appDir = Split-Path -Parent $scriptDir
Set-Location $appDir

Write-Host "📁 Diretório da aplicação: $appDir" -ForegroundColor Cyan

# Verificar se arquivo .env existe
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  Arquivo .env não encontrado." -ForegroundColor Yellow
    
    if (Test-Path ".env.production") {
        Write-Host "📋 Copiando .env.production para .env..." -ForegroundColor Yellow
        Copy-Item ".env.production" ".env"
        Write-Host "⚠️  IMPORTANTE: Edite o arquivo .env com suas chaves de API reais!" -ForegroundColor Red
        Write-Host "   Execute: notepad .env" -ForegroundColor Yellow
        
        $response = Read-Host "Deseja continuar mesmo assim? (y/N)"
        if ($response -ne "y" -and $response -ne "Y") {
            Write-Host "❌ Deploy cancelado. Configure o .env primeiro." -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "❌ Arquivo .env.production também não encontrado!" -ForegroundColor Red
        exit 1
    }
}

# Verificar variáveis críticas no .env
$envContent = Get-Content ".env" -Raw
$criticalVars = @("OPENAI_API_KEY", "JWT_SECRET_KEY", "DB_SENHA")
$missingVars = @()

foreach ($var in $criticalVars) {
    if ($envContent -notmatch "$var=.+") {
        $missingVars += $var
    }
}

if ($missingVars.Count -gt 0) {
    Write-Host "⚠️  Variáveis críticas não configuradas no .env:" -ForegroundColor Yellow
    foreach ($var in $missingVars) {
        Write-Host "   - $var" -ForegroundColor Red
    }
    
    $response = Read-Host "Deseja continuar mesmo assim? (y/N)"
    if ($response -ne "y" -and $response -ne "Y") {
        Write-Host "❌ Configure as variáveis no .env primeiro." -ForegroundColor Red
        exit 1
    }
}

# Build das imagens se solicitado
if ($Rebuild) {
    Write-Host "🔨 Rebuilding imagens Docker..." -ForegroundColor Yellow
    docker-compose build
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Erro no build das imagens" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Build concluído" -ForegroundColor Green
}

# Parar serviços existentes
Write-Host "🛑 Parando serviços existentes..." -ForegroundColor Yellow
docker-compose down

# Definir serviços a iniciar
$services = @("frontend", "fastapi", "mysql")
if ($IncludeLegacy) {
    $services += "streamlit"
    Write-Host "📊 Incluindo Streamlit (versão legada)" -ForegroundColor Cyan
}

# Iniciar serviços
Write-Host "🚀 Iniciando serviços: $($services -join ', ')" -ForegroundColor Green

if ($IncludeLegacy) {
    docker-compose --profile legacy up -d
} else {
    docker-compose up -d @services
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Erro ao iniciar serviços" -ForegroundColor Red
    exit 1
}

# Aguardar serviços iniciarem
Write-Host "⏳ Aguardando serviços iniciarem..." -ForegroundColor Yellow
Start-Sleep 10

# Verificar status dos serviços
Write-Host ""
Write-Host "📊 Status dos serviços:" -ForegroundColor Green
docker-compose ps

# Verificar se serviços estão saudáveis
Write-Host ""
Write-Host "🔍 Verificando saúde dos serviços..." -ForegroundColor Yellow

$healthChecks = @{
    "Frontend" = "http://localhost:3000"
    "Backend API" = "http://localhost:8000/health"
}

if ($IncludeLegacy) {
    $healthChecks["Streamlit"] = "http://localhost:8501"
}

foreach ($service in $healthChecks.GetEnumerator()) {
    try {
        $response = Invoke-WebRequest -Uri $service.Value -TimeoutSec 5 -UseBasicParsing
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ $($service.Key): OK" -ForegroundColor Green
        } else {
            Write-Host "⚠️  $($service.Key): Status $($response.StatusCode)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "❌ $($service.Key): Não acessível" -ForegroundColor Red
    }
}

# Mostrar URLs de acesso
Write-Host ""
Write-Host "🌐 URLs de Acesso:" -ForegroundColor Cyan
Write-Host "   Frontend (React):     http://localhost:3000" -ForegroundColor White
Write-Host "   Backend API:          http://localhost:8000" -ForegroundColor White
Write-Host "   Documentação API:     http://localhost:8000/docs" -ForegroundColor White

if ($IncludeLegacy) {
    Write-Host "   Streamlit (Legado):   http://localhost:8501" -ForegroundColor White
}

Write-Host ""
Write-Host "✅ AG Analista iniciado com sucesso!" -ForegroundColor Green
Write-Host ""
Write-Host "💡 Comandos úteis:" -ForegroundColor Cyan
Write-Host "   Ver logs:             docker-compose logs -f" -ForegroundColor White
Write-Host "   Parar serviços:       .\scripts\stop.ps1" -ForegroundColor White
Write-Host "   Atualizar aplicação:  .\scripts\update.ps1" -ForegroundColor White
Write-Host ""