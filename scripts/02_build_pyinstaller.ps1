# ============================================================================
# Script de Compilation PyInstaller avec Options Avancées
# Génère un exécutable autonome et optimisé pour TATBooker
# ============================================================================
# Auteur: TATBooker Development Team
# Date: 2026
# Usage: .\scripts\02_build_pyinstaller.ps1 [-OutputName "Custom"] [-OneFile]
# ============================================================================

param(
    [string]$OutputName = "TATBooker",
    [string]$MainScript = "..\main_webapp.py",
    [string]$SpecFile = "..\TATBooker.spec",
    [switch]$OneFile = $false,
    [switch]$Console = $false,
    [switch]$Clean = $false,
    [switch]$Verbose = $false,
    [switch]$NoConfirm = $true
)

# Configuration de couleurs
$InfoColor = "Cyan"
$SuccessColor = "Green"
$WarningColor = "Yellow"
$ErrorColor = "Red"

function Write-Info { Write-Host $args[0] -ForegroundColor $InfoColor }
function Write-Success { Write-Host $args[0] -ForegroundColor $SuccessColor }
function Write-Warning { Write-Host $args[0] -ForegroundColor $WarningColor }
function Write-Error { Write-Host $args[0] -ForegroundColor $ErrorColor }

# ============================================================================
# VÉRIFICATIONS PRÉALABLES
# ============================================================================
Write-Info "=== Phase 1: Vérifications Préalables ==="

# Vérifier Python
Write-Info "Vérification de Python..."
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Error "❌ Python n'est pas installé ou n'est pas dans le PATH"
    exit 1
}
Write-Success "✓ Python trouvé : $($python.Source)"
$pythonVersion = & python --version 2>&1
Write-Info "  Version : $pythonVersion"

# Vérifier PyInstaller
Write-Info "Vérification de PyInstaller..."
$pyinstaller = & python -c "import PyInstaller; print(PyInstaller.__version__)" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Error "❌ PyInstaller n'est pas installé"
    Write-Info "Installation en cours..."
    & pip install pyinstaller -q
    if ($LASTEXITCODE -ne 0) {
        Write-Error "❌ Impossible d'installer PyInstaller"
        exit 1
    }
    Write-Success "✓ PyInstaller installé"
} else {
    Write-Success "✓ PyInstaller trouvé (version $pyinstaller)"
}

# Vérifier le fichier spec
if (-not (Test-Path $SpecFile)) {
    Write-Warning "⚠️  Fichier spec non trouvé : $SpecFile"
    Write-Info "Utilisation des options de ligne de commande à la place"
    $UseSpec = $false
} else {
    Write-Success "✓ Fichier spec trouvé : $SpecFile"
    $UseSpec = $true
}

# Vérifier le script principal
if (-not (Test-Path $MainScript)) {
    Write-Error "❌ Script principal non trouvé : $MainScript"
    exit 1
}
Write-Success "✓ Script principal trouvé : $MainScript"

# ============================================================================
# NETTOYAGE DES ANCIENS BUILDS
# ============================================================================
if ($Clean -or $true) {
    Write-Info "`n=== Phase 2: Nettoyage des Anciens Builds ==="
    
    $dirsToClean = @("build", "dist", "__pycache__", ".pytest_cache")
    foreach ($dir in $dirsToClean) {
        if (Test-Path $dir) {
            Write-Info "Suppression de $dir..."
            Remove-Item -Path $dir -Recurse -Force -ErrorAction SilentlyContinue
            Write-Success "✓ $dir supprimé"
        }
    }
}

# ============================================================================
# COMPILATION AVEC PYINSTALLER
# ============================================================================
Write-Info "`n=== Phase 3: Compilation PyInstaller ==="
Write-Host ""

$startTime = Get-Date

if ($UseSpec) {
    Write-Info "Utilisation du fichier spec : $(Split-Path -Leaf $SpecFile)"
    Write-Info "Lancement de PyInstaller..."
    
    $args = @("--noconfirm", $SpecFile)
    
    if ($Verbose) {
        $args += "--debug=all"
    }
    
    & pyinstaller $args
} else {
    Write-Info "Compilation avec options en ligne de commande..."
    
    $args = @(
        "--noconfirm",
        "--onedir"
    )
    
    if ($OneFile) {
        $args = $args | Where-Object { $_ -ne "--onedir" }
        $args += "--onefile"
        Write-Info "Mode : Fichier unique (--onefile)"
    } else {
        Write-Info "Mode : Répertoire (--onedir)"
    }
    
    if (-not $Console) {
        $args += "--windowed"
        Write-Info "Interface : Sans console (--windowed)"
    }
    
    $args += "--name", $OutputName
    $args += "--icon=..\..\Installer-TATBooker\logorezos.ico" -ErrorAction SilentlyContinue
    $args += "--add-data", "..\webapp;webapp"
    $args += "--add-data", "..\assets;assets"
    $args += "--add-data", "..\secret.key;."
    $args += "--add-data", "..\tatbooker.db;."
    $args += "--add-data", "..\..\Installer-TATBooker\logorezos.ico;."
    $args += "--hidden-import", "webview"
    $args += "--hidden-import", "bottle"
    $args += $MainScript
    
    if ($Verbose) {
        $args += "--debug=all"
    }
    
    Write-Host ""
    & pyinstaller $args
}

if ($LASTEXITCODE -ne 0) {
    Write-Error "`n❌ Erreur lors de la compilation PyInstaller (code: $LASTEXITCODE)"
    exit $LASTEXITCODE
}

$endTime = Get-Date
$duration = ($endTime - $startTime).TotalSeconds

Write-Success "`n✓ Compilation réussie en $([Math]::Round($duration, 2)) secondes"

# ============================================================================
# VÉRIFICATION DU RÉSULTAT
# ============================================================================
Write-Info "`n=== Phase 4: Vérification du Build ==="

$exePath = if ($OneFile) {
    "dist\$OutputName.exe"
} else {
    "dist\$OutputName\$OutputName.exe"
}

if (Test-Path $exePath) {
    $fileInfo = Get-Item $exePath
    $fileSizeMB = [Math]::Round($fileInfo.Length / 1MB, 2)
    Write-Success "✓ Exécutable généré"
    Write-Host "  Chemin : $exePath"
    Write-Host "  Taille : $fileSizeMB MB"
    Write-Host "  Créé : $($fileInfo.CreationTime)"
} else {
    Write-Error "❌ L'exécutable n'a pas été trouvé à : $exePath"
    exit 1
}

# ============================================================================
# ANALYSE ET STATISTIQUES
# ============================================================================
Write-Info "`n=== Phase 5: Statistiques du Build ==="

if (-not $OneFile) {
    $distDir = Get-Item "dist\$OutputName"
    $fileCount = (Get-ChildItem -Recurse $distDir | Measure-Object).Count
    $dirSize = (Get-ChildItem -Recurse $distDir | Measure-Object -Property Length -Sum).Sum
    $dirSizeMB = [Math]::Round($dirSize / 1MB, 2)
    
    Write-Host "Répertoire build :" -ForegroundColor Cyan
    Write-Host "  Fichiers : $fileCount"
    Write-Host "  Taille totale : $dirSizeMB MB"
}

# ============================================================================
# RÉSUMÉ ET PROCHAINES ÉTAPES
# ============================================================================
Write-Success "`n✓ Build PyInstaller complété avec succès !"
Write-Host ""
Write-Host "Résumé :" -ForegroundColor Cyan
Write-Host "  Application : $OutputName"
Write-Host "  Mode de build : $(if ($OneFile) { 'Fichier unique' } else { 'Répertoire' })"
Write-Host "  Temps de compilation : $([Math]::Round($duration, 2))s"
Write-Host ""
Write-Host "Fichiers générés :" -ForegroundColor Cyan
Write-Host "  • Exécutable : $exePath"
Write-Host "  • Dossier build : build\"
Write-Host "  • Dossier dist : dist\"
Write-Host ""
Write-Host "Prochaines étapes :" -ForegroundColor Cyan
Write-Host "  1. Tester l'exécutable : .\$(Split-Path -Leaf $exePath)"
Write-Host "  2. Signer l'exécutable : .\scripts\03_sign_executable.ps1"
Write-Host "  3. Distribuer l'application"
Write-Host ""
Write-Host "Options de test :" -ForegroundColor Yellow
Write-Host "  • Vérifier la signature : signtool verify /pa /v $exePath"
Write-Host "  • Déboguer : lancer avec --debug ou modifier TATBooker.spec"
Write-Host ""
