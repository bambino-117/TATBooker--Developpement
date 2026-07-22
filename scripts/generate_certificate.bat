REM Script de génération de certificat auto-signé pour Windows Code Signing
@echo off
REM Requiert OpenSSL installé et dans le PATH

set CERT_DIR=..\certs
if not exist %CERT_DIR% mkdir %CERT_DIR%

echo --- 1. Generation de la cle privee et du certificat racine ---
openssl req -x509 -newkey rsa:4096 -keyout %CERT_DIR%\bobo_recrute.key -out %CERT_DIR%\bobo_recrute.crt -days 365 -nodes -subj "/CN=Boris Vermaelen (TATDatas)"

echo.
echo --- 2. Exportation au format PFX (PKCS#12) pour SignTool ---
echo [NOTE] Un mot de passe vous sera demande pour proteger le fichier .pfx
openssl pkcs12 -export -out %CERT_DIR%\bobo_recrute.pfx -inkey %CERT_DIR%\bobo_recrute.key -in %CERT_DIR%\bobo_recrute.crt

echo.
echo Certificat genere dans : %CERT_DIR%\bobo_recrute.pfx
pause