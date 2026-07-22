# ============================================================================
# PIPELINE DE BUILD COMPLÈTE
# Orchestre toutes les étapes : certificat → build → signature
# ============================================================================
# Auteur: TATBooker Development Team
# Date: 2026
# Usage: .\scripts\build_pipeline.ps1
# ============================================================================

param(
    [switch]$SkipCertificate = $false,
    [switch]$SkipBuild = $false,
    [switch]$SkipSign = $false,
    [switch]$SkipTest = $false,
    [switch]$Interactive = $true,
    [switch]$FastMode = $false
)

# Configuration globale
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$startTime = Get-Date

# Configuration de couleurs
$InfoColor = "Cyan"
$SuccessColor = "Green"
$WarningColor = "Yellow"
$ErrorColor = "Red"
$HeaderColor = "Magenta"

function Write-Header { Write-Host "`n$($args[0])" -ForegroundColor $HeaderColor -BackgroundColor Black }
function Write-Info { Write-Host $args[0] -ForegroundColor $InfoColor }
function Write-Success { Write-Host $args[0] -ForegroundColor $SuccessColor }
function Write-Warning { Write-Host $args[0] -ForegroundColor $WarningColor }
function Write-Error { Write-Host $args[0] -ForegroundColor $ErrorColor }

# ============================================================================
# MENU PRINCIPAL
# ============================================================================
function Show-Menu {
    Write-Header "╔════════════════════════════════════════════════════════════╗"
    Write-Host "║         PIPELINE DE BUILD - TATBOOKER                      ║" -ForegroundColor $HeaderColor
    Write-Host "║                                                            ║" -ForegroundColor $HeaderColor
    Write-Host "║  1. Build Complet (Certificat → Build → Signature)         ║" -ForegroundColor $HeaderColor
    Write-Host "║  2. Build Rapide (Build → Signature)                       ║" -ForegroundColor $HeaderColor
    Write-Host "║  3. Certificat Uniquement                                  ║" -ForegroundColor $HeaderColor
    Write-Host "║  4. Build PyInstaller Uniquement                           ║" -ForegroundColor $HeaderColor
    Write-Host "║  5. Signature Uniquement                                   ║" -ForegroundColor $HeaderColor
    Write-Host "║  6. Tester l'Exécutable                                    ║" -ForegroundColor $HeaderColor
    Write-Host "║  0. Quitter                                                ║" -ForegroundColor $HeaderColor
    Write-Host "║                                                            ║" -ForegroundColor $HeaderColor
    Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor $HeaderColor
    Write-Host ""
}

# ============================================================================
# ÉTAPES DU PIPELINE
# ============================================================================

function Step-GenerateCertificate {
    Write-Header "=== ÉTAPE 1: GÉNÉRATION DU CERTIFICAT ==="
    
    if ($SkipCertificate) {
        Write-Info "Certificat ignoré (--SkipCertificate)"
        return $true
    }
    
    $certPath = Join-Path $projectRoot "certs\tat_datas.pfx"
    if ((Test-Path $certPath) -and -not $Interactive) {
        Write-Success "✓ Certificat existant détecté, passage..."
        return $true
    }
    
    Push-Location $scriptDir
    & .\01_generate_certificate.ps1
    $result = $LASTEXITCODE -eq 0
    Pop-Location
    
    return $result
}

function Step-BuildPyInstaller {
    Write-Header "=== ÉTAPE 2: COMPILATION PYINSTALLER ==="
    
    if ($SkipBuild) {
        Write-Info "Build ignoré (--SkipBuild)"
        return $true
    }
    
    Push-Location $scriptDir
    if ($FastMode) {
        Write-Info "Mode rapide activé"
        & .\02_build_pyinstaller.ps1 -Clean
    } else {
        & .\02_build_pyinstaller.ps1
    }
    $result = $LASTEXITCODE -eq 0
    Pop-Location
    
    return $result
}

function Step-SignExecutable {
    Write-Header "=== ÉTAPE 3: SIGNATURE NUMÉRIQUE ==="
    
    if ($SkipSign) {
        Write-Info "Signature ignorée (--SkipSign)"
        return $true
    }
    
    Push-Location $scriptDir
    & .\03_sign_executable.ps1
    $result = $LASTEXITCODE -eq 0
    Pop-Location
    
    return $result
}

function Step-TestExecutable {
    Write-Header "=== ÉTAPE 4: TEST DE L'EXÉCUTABLE ==="
    
    if ($SkipTest) {
        Write-Info "Test ignoré (--SkipTest)"
        return $true
    }
    
    # Chercher l'exécutable
    $exePaths = @(
        (Join-Path $projectRoot "dist\TATBooker\TATBooker.exe"),
        (Join-Path $projectRoot "dist\TATBooker.exe")
    )
    
    $exePath = $null
    foreach ($path in $exePaths) {
        if (Test-Path $path) {
            $exePath = $path
            break
        }
    }
    
    if (-not $exePath) {
        Write-Warning "⚠️  Exécutable non trouvé"
        return $false
    }
    
    Write-Info "Exécutable trouvé : $exePath"
    $exeInfo = Get-Item $exePath
    Write-Info "Taille : $([Math]::Round($exeInfo.Length / 1MB, 2)) MB"
    Write-Info "Créé : $($exeInfo.CreationTime)"
    Write-Host ""
    
    # Afficher les propriétés
    Write-Info "Propriétés du fichier :"
    Write-Host "  Version produit : $([Diagnostics.FileVersionInfo]::GetVersionInfo($exePath).ProductVersion)"
    Write-Host "  Version fichier : $([Diagnostics.FileVersionInfo]::GetVersionInfo($exePath).FileVersion)"
    Write-Host ""
    
    # Tester le démarrage
    Write-Info "Démarrage de l'application pour vérification..."
    $process = Start-Process -FilePath $exePath -PassThru -NoNewWindow
    Start-Sleep -Seconds 3
    
    if ($process.HasExited) {
        Write-Warning "⚠️  L'application s'est fermée rapidement (peut être normal pour une app GUI)"
    } else {
        Write-Success "✓ L'application a démarré correctement"
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
    
    return $true
}

# ============================================================================
# EXÉCUTION PIPELINE
# ============================================================================

function Run-Pipeline {
    param([int]$Mode)
    
    Write-Header "╔════════════════════════════════════════════════════════════╗"
    Write-Host "║             DÉMARRAGE DU PIPELINE DE BUILD                 ║" -ForegroundColor $HeaderColor
    Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor $HeaderColor
    
    $steps = @()
    $stepNames = @()
    
    switch ($Mode) {
        1 {
            # Build complet
            Write-Info "Mode : Build Complet"
            $steps = @(
                { Step-GenerateCertificate },
                { Step-BuildPyInstaller },
                { Step-SignExecutable },
                { Step-TestExecutable }
            )
            $stepNames = @("Certificat", "Build", "Signature", "Test")
        }
        2 {
            # Build rapide
            Write-Info "Mode : Build Rapide"
            $steps = @(
                { Step-BuildPyInstaller },
                { Step-SignExecutable }
            )
            $stepNames = @("Build", "Signature")
        }
        3 {
            # Certificat uniquement
            Write-Info "Mode : Certificat Uniquement"
            $steps = @({ Step-GenerateCertificate })
            $stepNames = @("Certificat")
        }
        4 {
            # Build uniquement
            Write-Info "Mode : Build Uniquement"
            $steps = @({ Step-BuildPyInstaller })
            $stepNames = @("Build")
        }
        5 {
            # Signature uniquement
            Write-Info "Mode : Signature Uniquement"
            $steps = @({ Step-SignExecutable })
            $stepNames = @("Signature")
        }
        6 {
            # Test uniquement
            Write-Info "Mode : Test Uniquement"
            $steps = @({ Step-TestExecutable })
            $stepNames = @("Test")
        }
        default {
            Write-Error "Mode invalide : $Mode"
            return $false
        }
    }
    
    Write-Host ""
    
    # Exécuter les étapes
    $stepsCompleted = 0
    $totalSteps = $steps.Count
    
    for ($i = 0; $i -lt $totalSteps; $i++) {
        Write-Host "[$($i + 1)/$totalSteps] Exécution : $($stepNames[$i])" -ForegroundColor $InfoColor
        
        $result = & $steps[$i]
        
        if ($result) {
            Write-Success "✓ $($stepNames[$i]) terminée avec succès"
            $stepsCompleted++
        } else {
            Write-Error "❌ $($stepNames[$i]) a échoué"
            Write-Warning "Pipeline arrêté à l'étape $($i + 1)/$totalSteps"
            return $false
        }
        
        Write-Host ""
    }
    
    return $true
}

# ============================================================================
# PROGRAMME PRINCIPAL
# ============================================================================

# Mode interactif ou ligne de commande
$mode = $null

if ($Interactive -and $PSBoundParameters.Count -eq 0) {
    # Mode interactif complet
    do {
        Show-Menu
        $input = Read-Host "Sélectionnez une option"
        $mode = [int]$input
        
        if ($mode -eq 0) {
            Write-Info "Au revoir !"
            exit 0
        }
        
        if ($mode -ge 1 -and $mode -le 6) {
            break
        }
        
        Write-Error "Option invalide. Essayez à nouveau."
        Write-Host ""
    } while ($true)
} else {
    # Mode directe (paramètres)
    if ($SkipCertificate -and $SkipBuild -and $SkipSign) {
        $mode = 6  # Test uniquement
    } elseif ($SkipCertificate -and $SkipSign) {
        $mode = 4  # Build uniquement
    } elseif ($SkipBuild -and $SkipSign) {
        $mode = 3  # Certificat uniquement
    } elseif ($SkipCertificate) {
        $mode = 2  # Build rapide
    } else {
        $mode = 1  # Build complet
    }
}

# Exécuter le pipeline
$success = Run-Pipeline -Mode $mode

# Résumé final
$endTime = Get-Date
$duration = ($endTime - $startTime).TotalSeconds

Write-Header "╔════════════════════════════════════════════════════════════╗"

if ($success) {
    Write-Host "║             ✓ PIPELINE TERMINÉ AVEC SUCCÈS                ║" -ForegroundColor $SuccessColor
} else {
    Write-Host "║             ❌ PIPELINE ÉCHOUÉ                            ║" -ForegroundColor $ErrorColor
}

Write-Host "║  Durée totale : $([Math]::Round($duration, 2)) secondes" -ForegroundColor $HeaderColor
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor $HeaderColor

exit if ($success) { 0 } else { 1 }
