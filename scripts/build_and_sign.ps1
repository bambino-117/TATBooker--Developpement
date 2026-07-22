# Script de build et signature pour TATBooker
# Requiert PyInstaller et le SDK Windows (SignTool)

$AppName = "TATBooker"
$MainScript = "main.py"
$CertPath = "certs/tat_datas.pfx" # Ajuster le chemin si nécessaire
$TimestampUrl = "http://timestamp.digicert.com"

# 0. Vérification de sécurité (Obj 42/53)
if (-not (Test-Path $CertPath)) {
    Write-Host "--- [ERREUR] Certificat introuvable : $CertPath ---" -ForegroundColor Red
    Write-Host "Veuillez générer le certificat en lançant : scripts\generate_certificate.bat" -ForegroundColor Yellow
    exit 1
}

# 1. Nettoyage des anciens builds
Write-Host "--- Nettoyage des dossiers build/dist et caches Python ---" -ForegroundColor Cyan
Get-ChildItem -Path . -Include "__pycache__","*.pyc","*.pyo" -Recurse -Force | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
if (Test-Path "./build") { Remove-Item -Path "./build" -Recurse -Force }
if (Test-Path "./dist") { Remove-Item -Path "./dist" -Recurse -Force }

# 2. Compilation avec PyInstaller
Write-Host "--- Compilation de l'exécutable ---" -ForegroundColor Cyan
# --onefile : un seul EXE | --windowed : pas de console | --noconfirm : écrase sans demander
# --version-file : ajoute les métadonnées Boris Vermaelen (TATDatas)
python -m Pyinstaller --noconfirm --onefile --windowed --version-file "scripts/version_info.txt" --name $AppName $MainScript

if ($LASTEXITCODE -ne 0) {
    Write-Error "Échec de la compilation PyInstaller."
    exit $LASTEXITCODE
}

# 3. Localisation de SignTool.exe
Write-Host "--- Localisation de SignTool.exe ---" -ForegroundColor Cyan
$sdkPaths = @(
    "C:\Program Files (x86)\Windows Kits\10\bin",
    "C:\Program Files (x86)\Windows Kits\11\bin"
)

$signTool = $null
foreach ($path in $sdkPaths) {
    if (Test-Path $path) {
        $signTool = Get-ChildItem -Path $path -Filter "signtool.exe" -Recurse | Select-Object -First 1 -ExpandProperty FullName
        if ($signTool) { break }
    }
}

if (-not $signTool) {
    Write-Error "SignTool.exe est introuvable. Veuillez installer le SDK Windows."
    exit 1
}

# 4. Signature numérique
Write-Host "--- Signature du binaire ---" -ForegroundColor Cyan
$exePath = "dist/$AppName.exe"
$password = Read-Host -AsSecureString "Entrez le mot de passe du certificat .pfx"
$passPlainText = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto([System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($password))

# Commande de signature avec SHA256 et horodatage
& $signTool sign /f $CertPath /p $passPlainText /tr $TimestampUrl /td sha256 /fd sha256 /v $exePath

if ($LASTEXITCODE -eq 0) {
    Write-Host "--- Build et Signature terminés avec succès : $exePath ---" -ForegroundColor Green
} else {
    Write-Error "Échec de la signature numérique."
    exit $LASTEXITCODE
}