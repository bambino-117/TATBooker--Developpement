# Clean build artifacts: dist/, build/, __pycache__, *.pyc, *.pyo
# Usage: .\scripts\clean_build.ps1

$projectRoot = Split-Path -Parent $PSScriptRoot

Write-Host "Cleaning build artifacts..." -ForegroundColor Cyan

foreach ($dir in @("dist", "build")) {
    $path = Join-Path $projectRoot $dir
    if (Test-Path $path) {
        Remove-Item $path -Recurse -Force
        Write-Host "  OK $dir/ removed" -ForegroundColor Green
    }
}

Get-ChildItem -Path $projectRoot -Filter "*.spec" -File | Where-Object {
    $_.Name -ne "TATBooker.spec"
} | ForEach-Object {
    Remove-Item $_.FullName -Force
    Write-Host "  OK $($_.Name) removed" -ForegroundColor Green
}

Get-ChildItem -Path $projectRoot -Include "__pycache__" -Recurse -Directory | ForEach-Object {
    Remove-Item $_.FullName -Recurse -Force
    Write-Host "  OK $($_.FullName.Replace($projectRoot, '.')) removed" -ForegroundColor DarkGray
}

Get-ChildItem -Path $projectRoot -Include "*.pyc", "*.pyo" -Recurse -File | ForEach-Object {
    Remove-Item $_.FullName -Force
}

Write-Host "Done." -ForegroundColor Green
