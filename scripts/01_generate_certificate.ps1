# ============================================================================
# Script de Génération de Certificat OpenSSL Auto-Signé
# Pour la Signature Numérique du Code (Code Signing)
# ============================================================================
# Auteur: TATBooker Development Team
# Date: 2026
# Usage: .\scripts\01_generate_certificate.ps1
# ============================================================================

param(
    [string]$CertDir = "..\certs",
    [string]$CertName = "tat_datas",
    [string]$SubjectName = "CN=Boris Vermaelen (TATDatas), O=TATDatas, C=FR",
    [int]$ValidityDays = 365,
    [switch]$Force = $false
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

# Vérifier OpenSSL
Write-Info "Vérification d'OpenSSL..."
$openssl = Get-Command openssl -ErrorAction SilentlyContinue
if (-not $openssl) {
    Write-Error "❌ OpenSSL n'est pas installé ou n'est pas dans le PATH"
    Write-Host ""
    Write-Host "Solutions :"
    Write-Host "  1. Windows Subsystem for Linux (WSL2): apt install openssl"
    Write-Host "  2. Git Bash (inclus avec Git): contient OpenSSL"
    Write-Host "  3. Windows: scoop install openssl ou chocolatey install openssl"
    exit 1
}
Write-Success "✓ OpenSSL trouvé : $($openssl.Source)"

# Créer le répertoire certs
Write-Info "Création du répertoire de certificats..."
if (-not (Test-Path $CertDir)) {
    New-Item -ItemType Directory -Path $CertDir -Force | Out-Null
    Write-Success "✓ Répertoire créé : $CertDir"
} else {
    Write-Success "✓ Répertoire existant : $CertDir"
}

# Vérifier les fichiers existants
$certPath = Join-Path $CertDir "$CertName.crt"
$keyPath = Join-Path $CertDir "$CertName.key"
$pfxPath = Join-Path $CertDir "$CertName.pfx"

$filesExist = (Test-Path $certPath) -or (Test-Path $keyPath) -or (Test-Path $pfxPath)

if ($filesExist -and -not $Force) {
    Write-Warning "`n⚠️  Des fichiers de certificat existant ont été détectés:"
    if (Test-Path $certPath) { Write-Host "  - $certPath" }
    if (Test-Path $keyPath) { Write-Host "  - $keyPath" }
    if (Test-Path $pfxPath) { Write-Host "  - $pfxPath" }
    Write-Host ""
    $response = Read-Host "Voulez-vous les remplacer ? (O/N)"
    if ($response -ne "O" -and $response -ne "o") {
        Write-Info "Opération annulée."
        exit 0
    }
}

# ============================================================================
# PHASE 1: GÉNÉRATION DE LA CLÉ PRIVÉE ET DU CERTIFICAT RACINE
# ============================================================================
Write-Info "`n=== Phase 2: Génération de la Clé Privée et du Certificat ==="

Write-Info "Génération de la clé RSA 4096 bits et certificat X.509 auto-signé..."
Write-Info "Sujet : $SubjectName"
Write-Info "Validité : $ValidityDays jours"

try {
    $opensslArgs = @(
        "req",
        "-x509",
        "-newkey", "rsa:4096",
        "-keyout", $keyPath,
        "-out", $certPath,
        "-days", $ValidityDays,
        "-nodes",
        "-subj", $SubjectName
    )
    
    & openssl @opensslArgs 2>&1 | ForEach-Object { Write-Host "  $_" }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ Certificat généré avec succès"
        Write-Host "  Clé privée : $keyPath"
        Write-Host "  Certificat : $certPath"
    } else {
        Write-Error "❌ Erreur lors de la génération du certificat (code: $LASTEXITCODE)"
        exit 1
    }
} catch {
    Write-Error "❌ Exception : $_"
    exit 1
}

# ============================================================================
# PHASE 2: EXPORTATION AU FORMAT PFX (PKCS#12)
# ============================================================================
Write-Info "`n=== Phase 3: Conversion au Format PFX ==="

Write-Info "Exportation au format PKCS#12 (PFX)..."
Write-Host "Vous serez invité à entrer un mot de passe pour protéger le fichier PFX."
Write-Host "Ce mot de passe sera utilisé lors de la signature numérique."

try {
    $opensslArgs = @(
        "pkcs12",
        "-export",
        "-out", $pfxPath,
        "-inkey", $keyPath,
        "-in", $certPath
    )
    
    & openssl @opensslArgs 2>&1 | ForEach-Object { Write-Host "  $_" }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ Fichier PFX généré avec succès"
        Write-Host "  Chemin : $pfxPath"
    } else {
        Write-Error "❌ Erreur lors de l'exportation PFX (code: $LASTEXITCODE)"
        exit 1
    }
} catch {
    Write-Error "❌ Exception : $_"
    exit 1
}

# ============================================================================
# PHASE 3: AFFICHAGE DES INFORMATIONS DU CERTIFICAT
# ============================================================================
Write-Info "`n=== Phase 4: Informations du Certificat ==="

Write-Info "Détails du certificat généré :"
Write-Host ""
& openssl x509 -in $certPath -text -noout | ForEach-Object {
    if ($_ -match "(Issuer|Subject|Not Before|Not After|Public-Key)") {
        Write-Host "  $_" -ForegroundColor White
    }
}

# ============================================================================
# PHASE 5: INSTALLATION AUTOMATIQUE (NÉCESSITE ADMIN)
# ============================================================================
Write-Info "`n=== Phase 5: Tentative d'Installation Automatique ==="
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")

if ($isAdmin) {
    Write-Info "Privilèges Administrateur détectés. Installation dans le magasin racine..."
    # Ajoute le certificat public (.crt) au magasin Root de la machine
    & certutil -addstore -f "Root" $certPath 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ Certificat installé avec succès dans 'Autorités de certification racines de confiance'."
    } else {
        Write-Warning "⚠️ Échec de l'installation automatique via certutil (Exécutez PowerShell en Admin)."
    }
} else {
    Write-Warning "ℹ️ Privilèges Administrateur non détectés. Installation automatique ignorée."
}

# ============================================================================
# VÉRIFICATION ET RÉSUMÉ
# ============================================================================
Write-Success "`n✓ Certificat généré avec succès !"
Write-Host ""
Write-Host "Fichiers créés :" -ForegroundColor Cyan
Write-Host "  1. Clé privée (PEM)   : $(Split-Path -Leaf $keyPath)"
Write-Host "  2. Certificat (X.509) : $(Split-Path -Leaf $certPath)"
Write-Host "  3. Archive (PFX)      : $(Split-Path -Leaf $pfxPath)"
Write-Host ""
Write-Host "Certificat généré : certs/$CertName.pfx" -ForegroundColor Green

# Suggestion pour la remédiation de confiance Windows
Write-Host "`n[CONSEIL BÉTA]" -ForegroundColor Yellow
Write-Host "Si l'installation automatique (Phase 5) a échoué :"
Write-Host "1. Double-cliquez sur certs/$CertName.crt"
Write-Host "2. 'Installer le certificat' -> 'Machine locale'"
Write-Host "3. Placer dans : 'Autorités de certification racines de confiance'"
Write-Host ""
Write-Host "Prochaines étapes :" -ForegroundColor Cyan
Write-Host "  1. Utiliser '.\scripts\02_build_pyinstaller.ps1' pour compiler l'application"
Write-Host "  2. Le script de signature utilisera automatiquement le certificat PFX"
Write-Host "  3. Vérifier la signature : signtool verify /pa /v dist\TATBooker.exe"
Write-Host ""
Write-Host "Sécurité :" -ForegroundColor Yellow
Write-Host "  ⚠️  Conservez la clé privée ($CertName.key) en lieu sûr"
Write-Host "  ⚠️  Le mot de passe du PFX est stocké sur votre ordinateur"
Write-Host "  ⚠️  Pour la production, utilisez un certificat d'une AC reconnue"
Write-Host ""
