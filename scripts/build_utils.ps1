# ============================================================================
# Utilitaires de Certificat et Build
# Fonctions réutilisables pour les scripts PowerShell
# ============================================================================
# Usage: . ".\build_utils.ps1"
# ============================================================================

# Configuration de couleurs
$Global:InfoColor = "Cyan"
$Global:SuccessColor = "Green"
$Global:WarningColor = "Yellow"
$Global:ErrorColor = "Red"
$Global:HeaderColor = "Magenta"

# ============================================================================
# FONCTIONS DE LOG
# ============================================================================

function Write-Header {
    param([string]$Message)
    Write-Host $Message -ForegroundColor $HeaderColor -BackgroundColor Black
}

function Write-Info {
    param([string]$Message)
    Write-Host $Message -ForegroundColor $InfoColor
}

function Write-Success {
    param([string]$Message)
    Write-Host $Message -ForegroundColor $SuccessColor
}

function Write-Warning {
    param([string]$Message)
    Write-Host $Message -ForegroundColor $WarningColor
}

function Write-Error {
    param([string]$Message)
    Write-Host $Message -ForegroundColor $ErrorColor
}

# ============================================================================
# VÉRIFICATIONS
# ============================================================================

function Test-Command {
    param(
        [string]$CommandName,
        [string]$InstallerUrl = ""
    )
    
    $cmd = Get-Command $CommandName -ErrorAction SilentlyContinue
    if (-not $cmd) {
        Write-Warning "❌ $CommandName non trouvé"
        if ($InstallerUrl) {
            Write-Info "   Installer depuis : $InstallerUrl"
        }
        return $false
    }
    
    Write-Success "✓ $CommandName trouvé"
    return $true
}

function Test-OpenSSL {
    Write-Info "Vérification d'OpenSSL..."
    if (-not (Test-Command "openssl")) {
        Write-Error "OpenSSL est requis. Installez-le avec :"
        Write-Host "  choco install openssl"
        Write-Host "  scoop install openssl"
        Write-Host "  Ou installez Git for Windows (contient OpenSSL)"
        return $false
    }
    return $true
}

function Test-PyInstaller {
    Write-Info "Vérification de PyInstaller..."
    $pyinstaller = & python -c "import PyInstaller; print(PyInstaller.__version__)" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "PyInstaller non installé, installation..."
        & pip install pyinstaller -q
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Échec de l'installation de PyInstaller"
            return $false
        }
    }
    Write-Success "✓ PyInstaller $pyinstaller"
    return $true
}

function Test-SignTool {
    Write-Info "Vérification de SignTool..."
    $sdkPaths = @(
        "C:\Program Files (x86)\Windows Kits\10\bin",
        "C:\Program Files (x86)\Windows Kits\11\bin",
        "C:\Program Files\Windows Kits\10\bin"
    )
    
    foreach ($sdkPath in $sdkPaths) {
        if (Test-Path $sdkPath) {
            $found = Get-ChildItem -Path $sdkPath -Filter "signtool.exe" -Recurse | Select-Object -First 1
            if ($found) {
                Write-Success "✓ SignTool trouvé : $($found.FullName)"
                return $found.FullName
            }
        }
    }
    
    Write-Error "SignTool.exe introuvable"
    Write-Info "Installez Windows SDK depuis :"
    Write-Host "  https://developer.microsoft.com/en-us/windows/downloads/windows-sdk/"
    return $null
}

# ============================================================================
# UTILITAIRES DE FICHIER
# ============================================================================

function New-SafeDirectory {
    param([string]$Path)
    
    if (-not (Test-Path $Path)) {
        New-Item -ItemType Directory -Path $Path -Force | Out-Null
        Write-Success "✓ Répertoire créé : $Path"
    }
}

function Remove-SafeDirectory {
    param([string]$Path)
    
    if (Test-Path $Path) {
        Remove-Item -Path $Path -Recurse -Force -ErrorAction SilentlyContinue
        Write-Success "✓ Répertoire supprimé : $Path"
    }
}

function Get-FileHashSHA256 {
    param([string]$FilePath)
    
    if (-not (Test-Path $FilePath)) {
        Write-Error "Fichier non trouvé : $FilePath"
        return $null
    }
    
    $hash = Get-FileHash -Path $FilePath -Algorithm SHA256
    return $hash.Hash
}

# ============================================================================
# UTILITAIRES DE CERTIFICAT
# ============================================================================

function Test-CertificateExists {
    param(
        [string]$CertDir = "certs",
        [string]$CertName = "bobo_recrute"
    )
    
    $paths = @(
        (Join-Path $CertDir "$CertName.key"),
        (Join-Path $CertDir "$CertName.crt"),
        (Join-Path $CertDir "$CertName.pfx")
    )
    
    $allExist = $true
    foreach ($path in $paths) {
        if (-not (Test-Path $path)) {
            $allExist = $false
            break
        }
    }
    
    return $allExist
}

function Show-CertificateInfo {
    param([string]$CertPath)
    
    if (-not (Test-Path $CertPath)) {
        Write-Error "Certificat non trouvé : $CertPath"
        return
    }
    
    Write-Info "Informations du certificat :"
    & openssl x509 -in $CertPath -text -noout | ForEach-Object {
        if ($_ -match "(Issuer|Subject|Not Before|Not After|Public-Key|Serial)") {
            Write-Host "  $_"
        }
    }
}

function Export-CertificatePFX {
    param(
        [string]$KeyPath,
        [string]$CertPath,
        [string]$OutputPath
    )
    
    Write-Info "Exportation au format PFX..."
    
    $args = @(
        "pkcs12",
        "-export",
        "-out", $OutputPath,
        "-inkey", $KeyPath,
        "-in", $CertPath
    )
    
    & openssl @args
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ PFX créé : $OutputPath"
        return $true
    } else {
        Write-Error "Erreur lors de l'export PFX"
        return $false
    }
}

# ============================================================================
# UTILITAIRES DE BUILD
# ============================================================================

function Test-ExecutableValid {
    param([string]$ExePath)
    
    if (-not (Test-Path $ExePath)) {
        return $false
    }
    
    try {
        $version = [Diagnostics.FileVersionInfo]::GetVersionInfo($ExePath)
        return $true
    } catch {
        return $false
    }
}

function Get-ExecutableInfo {
    param([string]$ExePath)
    
    if (-not (Test-Path $ExePath)) {
        Write-Error "Exécutable non trouvé : $ExePath"
        return $null
    }
    
    $fileInfo = Get-Item $ExePath
    $version = [Diagnostics.FileVersionInfo]::GetVersionInfo($ExePath)
    
    return @{
        Path = $ExePath
        Name = $fileInfo.Name
        Size = "$([Math]::Round($fileInfo.Length / 1MB, 2)) MB"
        Created = $fileInfo.CreationTime
        Version = $version.FileVersion
        Manufacturer = $version.CompanyName
    }
}

# ============================================================================
# UTILITAIRES DE SIGNATURE
# ============================================================================

function Test-CodeSignature {
    param(
        [string]$ExePath,
        [string]$SignToolPath
    )
    
    if (-not (Test-Path $ExePath)) {
        Write-Error "Exécutable non trouvé : $ExePath"
        return $false
    }
    
    if (-not $SignToolPath) {
        $SignToolPath = "signtool"
    }
    
    Write-Info "Vérification de la signature..."
    & $SignToolPath verify /pa /v $ExePath
    
    return $LASTEXITCODE -eq 0
}

function Get-SignatureInfo {
    param([string]$ExePath)
    
    if (-not (Test-Path $ExePath)) {
        Write-Error "Exécutable non trouvé : $ExePath"
        return $null
    }
    
    $signature = Get-AuthenticodeSignature -FilePath $ExePath
    
    return @{
        Status = $signature.Status
        SignerCertificate = $signature.SignerCertificate.Subject
        TimeStamperCertificate = $signature.TimeStamperCertificate.Subject
        Valid = ($signature.Status -eq "Valid")
    }
}

# ============================================================================
# UTILITAIRES DE MESURE
# ============================================================================

function Measure-ExecutionTime {
    param(
        [scriptblock]$ScriptBlock,
        [string]$Description = "Opération"
    )
    
    Write-Info "Démarrage : $Description"
    $startTime = Get-Date
    
    & $ScriptBlock
    
    $endTime = Get-Date
    $duration = ($endTime - $startTime).TotalSeconds
    
    Write-Success "Durée : $([Math]::Round($duration, 2)) secondes"
    return $duration
}

function Show-DirectorySize {
    param([string]$Path)
    
    if (-not (Test-Path $Path)) {
        Write-Error "Répertoire non trouvé : $Path"
        return
    }
    
    $size = (Get-ChildItem -Path $Path -Recurse | Measure-Object -Property Length -Sum).Sum
    $sizeMB = [Math]::Round($size / 1MB, 2)
    
    Write-Info "Taille de $Path : $sizeMB MB"
}

# ============================================================================
# UTILITAIRES DE CONFIGURATION
# ============================================================================

function Read-ConfigFile {
    param([string]$ConfigPath)
    
    if (-not (Test-Path $ConfigPath)) {
        Write-Error "Fichier de config non trouvé : $ConfigPath"
        return $null
    }
    
    $config = @{}
    $currentSection = ""
    
    Get-Content $ConfigPath | ForEach-Object {
        if ($_ -match "^\[(.+)\]$") {
            $currentSection = $Matches[1]
            $config[$currentSection] = @{}
        } elseif ($_ -match "^(.+)\s*=\s*(.+)$") {
            $key = $Matches[1].Trim()
            $value = $Matches[2].Trim()
            if ($currentSection) {
                $config[$currentSection][$key] = $value
            }
        }
    }
    
    return $config
}

# ============================================================================
# UTILITAIRES DE MENU
# ============================================================================

function Show-SelectionMenu {
    param(
        [array]$Options,
        [string]$Title = "Sélectionner une option"
    )
    
    Write-Host ""
    Write-Host $Title -ForegroundColor $HeaderColor
    Write-Host ""
    
    for ($i = 0; $i -lt $Options.Count; $i++) {
        Write-Host "  $($i + 1). $($Options[$i])"
    }
    Write-Host "  0. Quitter"
    Write-Host ""
    
    do {
        $choice = Read-Host "Votre choix (0-$($Options.Count))"
        $choice = [int]$choice
    } while ($choice -lt 0 -or $choice -gt $Options.Count)
    
    return $choice
}

# ============================================================================
# EXPORT DES FONCTIONS
# ============================================================================

Export-ModuleMember -Function @(
    "Write-Header", "Write-Info", "Write-Success", "Write-Warning", "Write-Error",
    "Test-Command", "Test-OpenSSL", "Test-PyInstaller", "Test-SignTool",
    "New-SafeDirectory", "Remove-SafeDirectory", "Get-FileHashSHA256",
    "Test-CertificateExists", "Show-CertificateInfo", "Export-CertificatePFX",
    "Test-ExecutableValid", "Get-ExecutableInfo",
    "Test-CodeSignature", "Get-SignatureInfo",
    "Measure-ExecutionTime", "Show-DirectorySize",
    "Read-ConfigFile",
    "Show-SelectionMenu"
)

Write-Success "✓ Build utilities loaded"
