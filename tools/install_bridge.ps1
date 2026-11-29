# Install (or update) the Desk Buddy bridge on Windows (the Windows version of tools/install_bridge.sh).
#   Scheduled task "DeskBuddy Bridge": runs the Python bridge (Claude Code hooks -> Lump over USB) at logon,
#   hidden, and restarts it if it stops. There's no app watcher on Windows (the Swift helper reads the macOS
#   accessibility tree), so Chat and Cowork don't move him; Claude Code does.
# Runtime lives in %USERPROFILE%\.desk-buddy:  venv\  bridge.py  bridge.log  sounds\
#
#   powershell -ExecutionPolicy Bypass -File tools\install_bridge.ps1
#   powershell -ExecutionPolicy Bypass -File tools\install_bridge.ps1 -Uninstall
param([switch]$Uninstall)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$RT = Join-Path $env:USERPROFILE ".desk-buddy"
$Name = "DeskBuddy Bridge"

if (Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue) {
    Stop-ScheduledTask -TaskName $Name
    Unregister-ScheduledTask -TaskName $Name -Confirm:$false
}
if ($Uninstall) { Write-Host "Bridge removed (runtime left in $RT)."; exit 0 }

New-Item -ItemType Directory -Force $RT | Out-Null
$Py = Join-Path $RT "venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { python -m venv (Join-Path $RT "venv") }
& $Py -m pip -q install --disable-pip-version-check pyserial icalendar recurring-ical-events platformio esptool
Copy-Item (Join-Path $Root "tools\buddy_bridge.py") (Join-Path $RT "bridge.py") -Force
# Lump's voice (and sounds.json, the first time), then the sound effects for his tap gags
& $Py (Join-Path $Root "tools\make_sounds.py")
& $Py (Join-Path $Root "tools\make_gag_sounds.py")

$Action = New-ScheduledTaskAction -Execute (Join-Path $RT "venv\Scripts\pythonw.exe") `
    -Argument "-u `"$(Join-Path $RT 'bridge.py')`"" -WorkingDirectory $RT
$Trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
    -MultipleInstances IgnoreNew
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $Name -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal `
    -Description "Lump desk buddy: Claude Code -> ESP32 bridge (github.com/joebentham/desk-buddy)" | Out-Null
Start-ScheduledTask -TaskName $Name

Start-Sleep -Seconds 3
try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 http://127.0.0.1:47823/status).Content } catch { Write-Host "Bridge not answering yet: see $RT\bridge.log" }
Write-Host "Bridge running as scheduled task '$Name'."
