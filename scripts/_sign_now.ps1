$signtool = "C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\signtool.exe"
$pfx      = "certs\bobo_recrute.pfx"
$exe      = "dist\TATBooker.exe"

& $signtool sign /f $pfx /p "" /fd SHA256 /td sha256 /tr "http://timestamp.digicert.com" /v $exe
exit $LASTEXITCODE
