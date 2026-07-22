# ============================================================================
# Script de Signature Numerique de l'Executable
# Signe l'EXE genere par PyInstaller avec un certificat OpenSSL
# ============================================================================
# Usage: .\scripts\03_sign_executable.ps1 [-ExePath "dist\Custom.exe"]
# ============================================================================

param(
    [string]$ExePath = "dist\TATBooker\TATBooker.exe",
    [string]$CertPath = "certs\tat_datas.pfx",
    [string]$TimestampUrl = "http://timestamp.digicert.com",
    [switch]$SkipPassword = $false
)

$InfoColor    = "Cyan"
$SuccessColor = "Green"
$WarningColor = "Yellow"
$ErrorColor   = "Red"

function Write-Info    { Write-Host $args[0] -ForegroundColor $InfoColor }
function Write-Success { Write-Host $args[0] -ForegroundColor $SuccessColor }
function Write-Warn    { Write-Host $args[0] -ForegroundColor $WarningColor }
function Write-Err     { Write-Host $args[0] -ForegroundColor $ErrorColor }

# ============================================================================
# VERIFICATIONS PREALABLES
# ============================================================================
Write-Info "=== Phase 1: Verifications Prealables ==="

# Verifier l'executable
if (-not (Test-Path $ExePath)) {
    Write-Err "[ERREUR] Executable non trouve : $ExePath"
    Write-Info "Chemins possibles :"
    Write-Info "  dist\TATBooker\TATBooker.exe (mode onedir)"
    Write-Info "  dist\TATBooker.exe (mode onefile)"
    $buildPath = Read-Host "Entrez le chemin vers l'executable (Entree pour annuler)"
    if ([string]::IsNullOrEmpty($buildPath)) { exit 0 }
    $ExePath = $buildPath
    if (-not (Test-Path $ExePath)) {
        Write-Err "[ERREUR] Fichier introuvable : $ExePath"
        exit 1
    }
}

$exeInfo = Get-Item $ExePath
Write-Success "[OK] Executable trouve : $ExePath"
Write-Host "  Taille : $([Math]::Round($exeInfo.Length / 1MB, 2)) MB"
Write-Host "  Cree   : $($exeInfo.CreationTime)"

# Verifier le certificat PFX
if (-not (Test-Path $CertPath)) {
    Write-Err "[ERREUR] Certificat PFX non trouve : $CertPath"
    Write-Info "Executez d'abord : .\scripts\01_generate_certificate.ps1"
    exit 1
}
Write-Success "[OK] Certificat PFX trouve : $CertPath"

# Localiser SignTool
Write-Info "Localisation de SignTool.exe..."
$sdkPaths = @(
    "C:\Program Files (x86)\Windows Kits\10\bin",
    "C:\Program Files (x86)\Windows Kits\11\bin",
    "C:\Program Files\Windows Kits\10\bin"
)

$signTool = $null
foreach ($sdkPath in $sdkPaths) {
    if (Test-Path $sdkPath) {
        $all = Get-ChildItem -Path $sdkPath -Filter "signtool.exe" -Recurse -ErrorAction SilentlyContinue
        $found = $all | Where-Object { $_.FullName -match "\\x64\\" } | Select-Object -First 1
        if (-not $found) { $found = $all | Where-Object { $_.FullName -match "\\x86\\" } | Select-Object -First 1 }
        if (-not $found) { $found = $all | Select-Object -First 1 }
        if ($found) { $signTool = $found.FullName; break }
    }
}

if (-not $signTool) {
    Write-Err "[ERREUR] SignTool.exe introuvable"
    Write-Host "Solutions :" -ForegroundColor Yellow
    Write-Host "  1. Installer Windows SDK : https://developer.microsoft.com/windows/downloads/windows-sdk/"
    Write-Host "  2. winget install Windows.SDK"
    exit 1
}
Write-Success "[OK] SignTool trouve : $signTool"

# ============================================================================
# MOT DE PASSE
# ============================================================================
Write-Info "`n=== Phase 2: Authentification ==="

$password = $null
if (-not $SkipPassword) {
    Write-Info "Entrez le mot de passe du certificat PFX (non affiche)"
    $password = Read-Host -AsSecureString "Mot de passe"
} else {
    Write-Warn "[INFO] Mode sans mot de passe (PFX sans protection)"
}

# ============================================================================
# SIGNATURE NUMERIQUE
# ============================================================================
Write-Info "`n=== Phase 3: Signature Numerique ==="
Write-Info "  Certificat : $(Split-Path -Leaf $CertPath)"
Write-Info "  Algorithme : SHA256 + horodatage"
Write-Info "  Serveur    : $TimestampUrl"

try {
    $signArgs = @(
        "sign",
        "/f", $CertPath,
        "/tr", $TimestampUrl,
        "/td", "sha256",
        "/fd", "sha256",
        "/v"
    )

    if ($password) {
        $passPlain = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto(
            [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
        )
        $signArgs += "/p", $passPlain
    }

    $signArgs += $ExePath

    $startTime = Get-Date
    & $signTool $signArgs
    $signExitCode = $LASTEXITCODE
    $duration = ((Get-Date) - $startTime).TotalSeconds

    if ($password) { $passPlain = "" }

    if ($signExitCode -eq 0) {
        Write-Success "[OK] Signature reussie en $([Math]::Round($duration, 2)) secondes"
    } else {
        Write-Err "[ERREUR] Signature echouee (code: $signExitCode)"
        exit $signExitCode
    }
} catch {
    Write-Err "[ERREUR] Exception : $_"
    exit 1
}

# ============================================================================
# VERIFICATION DE LA SIGNATURE
# ============================================================================
Write-Info "`n=== Phase 4: Verification ==="

try {
    & $signTool verify /pa /v $ExePath
    $verifyCode = $LASTEXITCODE
    if ($verifyCode -eq 0) {
        Write-Success "[OK] Signature verifiee avec succes"
    } else {
        Write-Warn "[AVERT] Verification code $verifyCode (normal pour cert auto-signe)"
    }
} catch {
    Write-Warn "[AVERT] Impossible de verifier : $_"
}

# ============================================================================
# RESUME
# ============================================================================
Write-Success "`n[OK] Signature numerique completee !"
Write-Host ""
Write-Host "Fichier signe    : $ExePath" -ForegroundColor Cyan
Write-Host "Certificat       : $(Split-Path -Leaf $CertPath)" -ForegroundColor Cyan
Write-Host "Algorithme       : SHA256" -ForegroundColor Cyan
Write-Host "Horodatage       : $TimestampUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "[NOTE] Certificat auto-signe : non reconnu par les AC publiques" -ForegroundColor Yellow
Write-Host "[NOTE] Pour la production, utiliser un certificat Sectigo/DigiCert" -ForegroundColor Yellow
Write-Host ""
