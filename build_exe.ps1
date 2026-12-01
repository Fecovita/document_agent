# Genera dist\DocumentAgent.exe (sin ventana de consola).
# Uso:  powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
#
# Para ejecutarlo, copiar junto al .exe el archivo .env.
# El log se crea en logs\ al lado del .exe.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& .\.venv\Scripts\python.exe -m pip install -q pyinstaller

& .\.venv\Scripts\pyinstaller.exe `
    --noconfirm `
    --clean `
    --onefile `
    --noconsole `
    --name DocumentAgent `
    --paths app `
    --collect-all oracledb `
    --collect-submodules cryptography `
    --copy-metadata cryptography `
    --collect-submodules sqlalchemy.dialects.oracle `
    --collect-all pymupdf `
    --collect-all pymupdf4llm `
    --collect-all agents `
    --collect-submodules tiktoken_ext `
    --copy-metadata mcp `
    --copy-metadata openai `
    --copy-metadata openai-agents `
    --copy-metadata pydantic `
    --copy-metadata pymupdf `
    app\main.py

if ($LASTEXITCODE -ne 0) { throw "Falló PyInstaller" }

Write-Host ""
Write-Host "Listo: $(Join-Path $PSScriptRoot 'dist\DocumentAgent.exe')"
Write-Host "Copiá el .env en la misma carpeta que el .exe antes de ejecutarlo."
