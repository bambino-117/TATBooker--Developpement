# TATBooker Bootstrapper pour Windows
# Ce script est lancé par l'application principale pour effectuer une mise à jour.
# Il attend que l'application se ferme, exécute l'installeur, puis relance l'application.

param(
    [string]$InstallerPath,
    [string]$ParentPID
)

# --- Configuration du Logging ---
$LogFile = Join-Path $env:TEMP "tatbooker_updater.log"
function Write-Log {
    param([string]$Message)
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "[$Timestamp] $Message" | Out-File -FilePath $LogFile -Append
}

Write-Log "--- Début du processus de mise à jour ---"
Write-Log "Installeur: $InstallerPath"
Write-Log "PID Parent: $ParentPID"

# --- 1. Attendre la fermeture de l'application principale ---
Write-Log "Attente de la fermeture de TATBooker (PID: $ParentPID)..."
$ProcessActive = $true
while ($ProcessActive) {
    Start-Sleep -Seconds 1
    try {
        Get-Process -Id $ParentPID -ErrorAction Stop | Out-Null
        # Si la commande réussit, le processus existe toujours
    } catch {
        # Si Get-Process lève une exception, le processus n'existe plus
        $ProcessActive = $false
        Write-Log "Le processus parent (PID: $ParentPID) est terminé."
    }
}

# --- 2. Lancer l'installeur téléchargé ---
if (-not (Test-Path -Path $InstallerPath)) {
    Write-Log "ERREUR: Fichier d'installation introuvable à '$InstallerPath'."
    Write-Log "--- Fin du processus de mise à jour (Échec) ---"
    exit 1
}

Write-Log "Lancement de l'installeur en mode silencieux: $InstallerPath"
try {
    # /S est un argument courant pour les installeurs Inno Setup/NSIS pour une installation silencieuse.
    # -Wait attend que l'installeur ait terminé son travail.
    Start-Process -FilePath $InstallerPath -ArgumentList "/S" -Wait -ErrorAction Stop
    Write-Log "L'installeur a terminé son exécution."
} catch {
    Write-Log "ERREUR: L'exécution de l'installeur a échoué: $_"
    Write-Log "--- Fin du processus de mise à jour (Échec) ---"
    exit 1
}

# --- 3. Relancer l'application ---
# On suppose que l'installeur a mis à jour les fichiers dans le répertoire d'origine.
$AppExecutablePath = Join-Path $PSScriptRoot "..\TATBooker.exe"

Write-Log "Relancement de l'application depuis: $AppExecutablePath"
Start-Process -FilePath $AppExecutablePath

Write-Log "Application relancée avec succès."
Write-Log "--- Fin du processus de mise à jour (Succès) ---"

Remove-Item -Path $InstallerPath -Force -ErrorAction SilentlyContinue