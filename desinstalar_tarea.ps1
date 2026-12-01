# Detiene y elimina la tarea programada de document_agent.
# Uso:  powershell -ExecutionPolicy Bypass -File .\desinstalar_tarea.ps1

param([string]$NombreTarea = "DocumentAgent")

Stop-ScheduledTask -TaskName $NombreTarea -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName $NombreTarea -Confirm:$false
Write-Host "Tarea '$NombreTarea' eliminada."
