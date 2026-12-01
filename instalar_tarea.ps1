# Registra document_agent como tarea programada de Windows.
# Se ejecuta en segundo plano (pythonw.exe, sin ventana) al iniciar sesión,
# y se reinicia automáticamente si el proceso termina con error.
#
# Uso:  powershell -ExecutionPolicy Bypass -File .\instalar_tarea.ps1
#       (agregar -IniciarAhora para arrancarla inmediatamente)
#       (agregar -Exe "C:\ruta\DocumentAgent.exe" para usar el ejecutable
#        en lugar de Python; el .env debe estar junto al .exe)

param(
    [string]$NombreTarea = "DocumentAgent",
    [string]$Exe,
    [switch]$IniciarAhora
)

$ErrorActionPreference = "Stop"

$raiz = $PSScriptRoot

if ($Exe) {
    $Exe = (Resolve-Path $Exe).Path
    $carpetaExe = Split-Path $Exe
    if (-not (Test-Path (Join-Path $carpetaExe ".env"))) { throw "Falta el .env en $carpetaExe" }

    $accion = New-ScheduledTaskAction -Execute $Exe -WorkingDirectory $carpetaExe
    $logPath = Join-Path $carpetaExe "logs\document_agent.log"
}
else {
    $pythonw = Join-Path $raiz ".venv\Scripts\pythonw.exe"
    $appDir  = Join-Path $raiz "app"
    $script  = Join-Path $appDir "main.py"

    if (-not (Test-Path $pythonw)) { throw "No se encontró $pythonw. Creá el entorno virtual primero." }
    if (-not (Test-Path $script))  { throw "No se encontró $script." }

    $accion = New-ScheduledTaskAction `
        -Execute $pythonw `
        -Argument "`"$script`"" `
        -WorkingDirectory $appDir
    $logPath = Join-Path $raiz "logs\document_agent.log"
}

$disparador = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME

$config = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -MultipleInstances IgnoreNew

$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask `
    -TaskName $NombreTarea `
    -Action $accion `
    -Trigger $disparador `
    -Settings $config `
    -Principal $principal `
    -Description "Monitorea la carpeta de PDFs y los procesa con document_agent" `
    -Force | Out-Null

Write-Host "Tarea '$NombreTarea' registrada."
Write-Host "Log: $logPath"

if ($IniciarAhora) {
    Start-ScheduledTask -TaskName $NombreTarea
    Write-Host "Tarea iniciada."
}
