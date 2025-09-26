# Script de Parada - AG Analista
# Arquivo: stop.ps1

param(
    [switch]$RemoveVolumes,
    [switch]$RemoveImages
)

Write-Host "=== AG ANALISTA - SCRIPT DE PARADA ===" -ForegroundColor Cyan
Write-Host ""

# Navegar para o diretório da aplicação
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$appDir = Split-Path -Parent $scriptDir
Set-Location $appDir

Write-Host "📁 Diretório da aplicação: $appDir" -ForegroundColor Cyan

# Verificar se há containers rodando
Write-Host "🔍 Verificando containers em execução..." -ForegroundColor Yellow

try {
    $runningContainers = docker-compose ps -q
    if (-not $runningContainers) {
        Write-Host "ℹ️  Nenhum container em execução" -ForegroundColor Blue
    } else {
        Write-Host "📊 Containers atualmente em execução:" -ForegroundColor Green
        docker-compose ps
        Write-Host ""
    }
} catch {
    Write-Host "⚠️  Erro ao verificar containers" -ForegroundColor Yellow
}

# Parar e remover containers
Write-Host "🛑 Parando serviços..." -ForegroundColor Yellow

if ($RemoveVolumes) {
    Write-Host "⚠️  Removendo volumes (dados serão perdidos!)" -ForegroundColor Red
    docker-compose down -v
} else {
    docker-compose down
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Serviços parados com sucesso" -ForegroundColor Green
} else {
    Write-Host "⚠️  Alguns serviços podem não ter parado corretamente" -ForegroundColor Yellow
}

# Remover imagens se solicitado
if ($RemoveImages) {
    Write-Host ""
    Write-Host "🗑️  Removendo imagens Docker..." -ForegroundColor Yellow
    
    # Listar imagens do projeto
    $images = docker images --filter "reference=ag_analista*" -q
    if ($images) {
        docker rmi $images -f
        Write-Host "✅ Imagens removidas" -ForegroundColor Green
    } else {
        Write-Host "ℹ️  Nenhuma imagem do projeto encontrada" -ForegroundColor Blue
    }
}

# Verificar se ainda há containers rodando
Write-Host ""
Write-Host "🔍 Verificação final..." -ForegroundColor Yellow

try {
    $remainingContainers = docker-compose ps -q
    if (-not $remainingContainers) {
        Write-Host "✅ Todos os containers foram parados" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Alguns containers ainda estão rodando:" -ForegroundColor Yellow
        docker-compose ps
    }
} catch {
    Write-Host "ℹ️  Verificação final não pôde ser realizada" -ForegroundColor Blue
}

# Mostrar estatísticas de limpeza
Write-Host ""
Write-Host "📊 Estatísticas do sistema:" -ForegroundColor Cyan

try {
    # Espaço em disco usado pelo Docker
    $dockerSystemDf = docker system df
    Write-Host "💾 Uso de espaço Docker:" -ForegroundColor White
    $dockerSystemDf | ForEach-Object { Write-Host "   $_" -ForegroundColor Gray }
} catch {
    Write-Host "ℹ️  Não foi possível obter estatísticas do Docker" -ForegroundColor Blue
}

Write-Host ""
Write-Host "✅ AG Analista parado com sucesso!" -ForegroundColor Green
Write-Host ""

# Mostrar comandos úteis
Write-Host "💡 Comandos úteis:" -ForegroundColor Cyan
Write-Host "   Iniciar novamente:    .\scripts\start.ps1" -ForegroundColor White
Write-Host "   Limpar sistema:       docker system prune -a" -ForegroundColor White
Write-Host "   Ver containers:       docker ps -a" -ForegroundColor White
Write-Host "   Ver imagens:          docker images" -ForegroundColor White

if (-not $RemoveVolumes) {
    Write-Host ""
    Write-Host "ℹ️  Os dados do banco foram preservados." -ForegroundColor Blue
    Write-Host "   Para remover dados: .\scripts\stop.ps1 -RemoveVolumes" -ForegroundColor Gray
}

if (-not $RemoveImages) {
    Write-Host ""
    Write-Host "ℹ️  As imagens Docker foram preservadas para inicialização mais rápida." -ForegroundColor Blue
    Write-Host "   Para remover imagens: .\scripts\stop.ps1 -RemoveImages" -ForegroundColor Gray
}

Write-Host ""