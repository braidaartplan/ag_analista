# Script de Instalação - AG Analista
# Arquivo: install.ps1

param(
    [switch]$SkipDocker,
    [switch]$SkipGit,
    [switch]$AutoYes
)

Write-Host "=== AG ANALISTA - SCRIPT DE INSTALAÇÃO ===" -ForegroundColor Cyan
Write-Host ""

# Função para verificar se um comando existe
function Test-Command($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Função para confirmar ação
function Confirm-Action($message) {
    if ($AutoYes) {
        return $true
    }
    
    $response = Read-Host "$message (Y/n)"
    return ($response -eq "" -or $response -eq "y" -or $response -eq "Y")
}

# Verificar se está executando como administrador
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")

if (-not $isAdmin) {
    Write-Host "⚠️  Este script requer privilégios de administrador para instalar software" -ForegroundColor Yellow
    Write-Host "   Clique com botão direito no PowerShell e selecione 'Executar como administrador'" -ForegroundColor Gray
    
    if (-not (Confirm-Action "Deseja continuar mesmo assim?")) {
        exit 1
    }
}

Write-Host "🔍 Verificando pré-requisitos..." -ForegroundColor Yellow

# Verificar versão do Windows
$osVersion = [System.Environment]::OSVersion.Version
Write-Host "💻 Sistema: Windows $($osVersion.Major).$($osVersion.Minor)" -ForegroundColor Cyan

if ($osVersion.Major -lt 10) {
    Write-Host "⚠️  Windows 10 ou superior é recomendado" -ForegroundColor Yellow
}

# Verificar PowerShell
$psVersion = $PSVersionTable.PSVersion
Write-Host "🔧 PowerShell: $psVersion" -ForegroundColor Cyan

if ($psVersion.Major -lt 5) {
    Write-Host "⚠️  PowerShell 5.1 ou superior é recomendado" -ForegroundColor Yellow
}

# Verificar e instalar Git
if (-not $SkipGit) {
    Write-Host ""
    Write-Host "📦 Verificando Git..." -ForegroundColor Yellow
    
    if (Test-Command "git") {
        $gitVersion = git --version
        Write-Host "✅ Git já instalado: $gitVersion" -ForegroundColor Green
    } else {
        Write-Host "❌ Git não encontrado" -ForegroundColor Red
        
        if (Confirm-Action "Deseja instalar o Git?") {
            Write-Host "📥 Baixando Git..." -ForegroundColor Yellow
            
            $gitUrl = "https://github.com/git-for-windows/git/releases/latest/download/Git-2.42.0.2-64-bit.exe"
            $gitInstaller = "$env:TEMP\GitInstaller.exe"
            
            try {
                Invoke-WebRequest -Uri $gitUrl -OutFile $gitInstaller -UseBasicParsing
                Write-Host "🔧 Instalando Git..." -ForegroundColor Yellow
                Start-Process -FilePath $gitInstaller -ArgumentList "/SILENT" -Wait
                
                # Atualizar PATH
                $env:PATH = [System.Environment]::GetEnvironmentVariable("PATH", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH", "User")
                
                if (Test-Command "git") {
                    Write-Host "✅ Git instalado com sucesso" -ForegroundColor Green
                } else {
                    Write-Host "⚠️  Git instalado, mas pode ser necessário reiniciar o terminal" -ForegroundColor Yellow
                }
                
                Remove-Item $gitInstaller -ErrorAction SilentlyContinue
            } catch {
                Write-Host "❌ Erro ao instalar Git: $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    }
}

# Verificar e instalar Docker
if (-not $SkipDocker) {
    Write-Host ""
    Write-Host "🐳 Verificando Docker..." -ForegroundColor Yellow
    
    if (Test-Command "docker") {
        try {
            $dockerVersion = docker --version
            Write-Host "✅ Docker já instalado: $dockerVersion" -ForegroundColor Green
            
            # Verificar se Docker está rodando
            docker info | Out-Null
            Write-Host "✅ Docker está rodando" -ForegroundColor Green
        } catch {
            Write-Host "⚠️  Docker instalado mas não está rodando" -ForegroundColor Yellow
            Write-Host "   Inicie o Docker Desktop manualmente" -ForegroundColor Gray
        }
    } else {
        Write-Host "❌ Docker não encontrado" -ForegroundColor Red
        
        if (Confirm-Action "Deseja instalar o Docker Desktop?") {
            Write-Host "📥 Baixando Docker Desktop..." -ForegroundColor Yellow
            
            $dockerUrl = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
            $dockerInstaller = "$env:TEMP\DockerInstaller.exe"
            
            try {
                Invoke-WebRequest -Uri $dockerUrl -OutFile $dockerInstaller -UseBasicParsing
                Write-Host "🔧 Instalando Docker Desktop..." -ForegroundColor Yellow
                Write-Host "   Isso pode demorar alguns minutos..." -ForegroundColor Gray
                
                Start-Process -FilePath $dockerInstaller -ArgumentList "install --quiet" -Wait
                
                Write-Host "✅ Docker Desktop instalado" -ForegroundColor Green
                Write-Host "⚠️  É necessário reiniciar o computador para completar a instalação" -ForegroundColor Yellow
                
                Remove-Item $dockerInstaller -ErrorAction SilentlyContinue
            } catch {
                Write-Host "❌ Erro ao instalar Docker: $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    }
}

# Verificar Hyper-V (necessário para Docker)
Write-Host ""
Write-Host "🔍 Verificando Hyper-V..." -ForegroundColor Yellow

try {
    $hyperv = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All
    if ($hyperv.State -eq "Enabled") {
        Write-Host "✅ Hyper-V está habilitado" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Hyper-V não está habilitado" -ForegroundColor Yellow
        
        if (Confirm-Action "Deseja habilitar o Hyper-V? (Requer reinicialização)") {
            Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All -All
            Write-Host "✅ Hyper-V habilitado. Reinicialização necessária." -ForegroundColor Green
        }
    }
} catch {
    Write-Host "ℹ️  Não foi possível verificar Hyper-V (pode não estar disponível nesta versão)" -ForegroundColor Blue
}

# Configurar firewall
Write-Host ""
Write-Host "🔥 Configurando firewall..." -ForegroundColor Yellow

$firewallRules = @(
    @{Name="AG Analista Frontend"; Port=3000; Description="Frontend React"},
    @{Name="AG Analista Backend"; Port=8000; Description="Backend FastAPI"},
    @{Name="AG Analista Streamlit"; Port=8501; Description="Streamlit (Legado)"},
    @{Name="MySQL"; Port=3306; Description="Banco de dados MySQL"}
)

foreach ($rule in $firewallRules) {
    try {
        $existingRule = Get-NetFirewallRule -DisplayName $rule.Name -ErrorAction SilentlyContinue
        if ($existingRule) {
            Write-Host "ℹ️  Regra '$($rule.Name)' já existe" -ForegroundColor Blue
        } else {
            New-NetFirewallRule -DisplayName $rule.Name -Direction Inbound -Protocol TCP -LocalPort $rule.Port -Action Allow -Description $rule.Description | Out-Null
            Write-Host "✅ Regra de firewall criada: $($rule.Name) (porta $($rule.Port))" -ForegroundColor Green
        }
    } catch {
        Write-Host "⚠️  Erro ao criar regra '$($rule.Name)': $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# Criar estrutura de diretórios
Write-Host ""
Write-Host "📁 Criando estrutura de diretórios..." -ForegroundColor Yellow

$directories = @("backups", "logs", "uploads", "data")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
        Write-Host "✅ Diretório criado: $dir" -ForegroundColor Green
    } else {
        Write-Host "ℹ️  Diretório já existe: $dir" -ForegroundColor Blue
    }
}

# Configurar arquivo .env
Write-Host ""
Write-Host "⚙️  Configurando variáveis de ambiente..." -ForegroundColor Yellow

if (-not (Test-Path ".env")) {
    if (Test-Path ".env.production") {
        Copy-Item ".env.production" ".env"
        Write-Host "✅ Arquivo .env criado a partir do .env.production" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Arquivo .env.production não encontrado" -ForegroundColor Yellow
    }
} else {
    Write-Host "ℹ️  Arquivo .env já existe" -ForegroundColor Blue
}

# Verificar conectividade de rede
Write-Host ""
Write-Host "🌐 Verificando conectividade..." -ForegroundColor Yellow

$testUrls = @(
    "https://github.com",
    "https://hub.docker.com",
    "https://api.openai.com"
)

foreach ($url in $testUrls) {
    try {
        $response = Invoke-WebRequest -Uri $url -TimeoutSec 5 -UseBasicParsing
        Write-Host "✅ Conectividade OK: $url" -ForegroundColor Green
    } catch {
        Write-Host "❌ Erro de conectividade: $url" -ForegroundColor Red
    }
}

# Resumo da instalação
Write-Host ""
Write-Host "📊 RESUMO DA INSTALAÇÃO" -ForegroundColor Cyan
Write-Host "========================" -ForegroundColor Cyan

$summary = @()
if (Test-Command "git") { $summary += "✅ Git" } else { $summary += "❌ Git" }
if (Test-Command "docker") { $summary += "✅ Docker" } else { $summary += "❌ Docker" }
if (Test-Path ".env") { $summary += "✅ Configuração" } else { $summary += "❌ Configuração" }

foreach ($item in $summary) {
    Write-Host "   $item" -ForegroundColor White
}

Write-Host ""
Write-Host "🎯 PRÓXIMOS PASSOS" -ForegroundColor Cyan
Write-Host "==================" -ForegroundColor Cyan

$nextSteps = @(
    "1. Configure o arquivo .env com suas chaves de API",
    "2. Execute: .\scripts\start.ps1 para iniciar a aplicação",
    "3. Acesse http://localhost:3000 para usar o frontend",
    "4. Acesse http://localhost:8000/docs para ver a API"
)

foreach ($step in $nextSteps) {
    Write-Host "   $step" -ForegroundColor White
}

if (-not (Test-Command "docker") -or -not (Test-Command "git")) {
    Write-Host ""
    Write-Host "⚠️  ATENÇÃO: Alguns componentes não foram instalados com sucesso" -ForegroundColor Yellow
    Write-Host "   Pode ser necessário instalar manualmente ou reiniciar o computador" -ForegroundColor Gray
}

Write-Host ""
Write-Host "✅ Instalação concluída!" -ForegroundColor Green
Write-Host ""