# Build + flash the desk-buddy firmware over a USB data cable (Windows version of tools/flash.sh).
# Writes the bootloader, partition table, program (slot app0, made the boot slot) and, unless -NoArt,
# Lump's drawings (firmware/data/lump.bin) into the "lump" partition.
#
#   powershell -ExecutionPolicy Bypass -File tools\flash.ps1            # everything
#   powershell -ExecutionPolicy Bypass -File tools\flash.ps1 -NoArt     # just the program
#   ... -Port COM7      pick the port yourself (default: found by the board's USB ids)
#   ... -Paced          the slow, byte-paced upload flash.sh uses (needed on macOS; try it if a write fails)
#
# Needs the venv made by tools\install_bridge.ps1 (or: python -m venv %USERPROFILE%\.desk-buddy\venv,
# then pip install platformio esptool pyserial).
param([string]$Port = "", [switch]$NoArt, [switch]$Paced)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $env:USERPROFILE ".desk-buddy\venv\Scripts\python.exe"
$Pio = Join-Path $env:USERPROFILE ".desk-buddy\venv\Scripts\pio.exe"
if (-not (Test-Path $Py)) { throw "No venv at $Py - run tools\install_bridge.ps1 first." }

if (-not $Port) {
    # CH343 USB-serial (1A86:55D3) on the prism, or the ESP32-S3's own USB (303A:1001)
    $Port = & $Py -c "from serial.tools import list_ports as l; ids={(0x1A86,0x55D3),(0x1A86,0x55D4),(0x303A,0x1001)}; print(next((p.device for p in l.comports() if (p.vid,p.pid) in ids),''))"
}
if (-not $Port) { throw "No Lump board found - is it plugged in with a data cable?" }
Write-Host "Board on $Port"

# the bridge holds the serial port: pause it while flashing, start it again afterwards
$Task = Get-ScheduledTask -TaskName "DeskBuddy Bridge" -ErrorAction SilentlyContinue
if ($Task) { Stop-ScheduledTask -TaskName "DeskBuddy Bridge"; Start-Sleep -Seconds 1 }
try {
    Push-Location (Join-Path $Root "firmware")
    & $Pio run
    if ($LASTEXITCODE) { throw "build failed" }
    Pop-Location

    $B = Join-Path $Root "firmware\.pio\build\buddy"
    $BootApp0 = Get-ChildItem (Join-Path $env:USERPROFILE ".platformio\packages") -Recurse -Filter boot_app0.bin |
        Where-Object { $_.FullName -match 'framework-arduinoespressif32' } | Select-Object -First 1 -ExpandProperty FullName
    if (-not $BootApp0) { throw "boot_app0.bin not found under ~/.platformio/packages" }
    $Images = @("0x0", "$B\bootloader.bin", "0x8000", "$B\partitions.bin", "0xe000", $BootApp0, "0x10000", "$B\firmware.bin")
    if (-not $NoArt) { $Images += @("0x410000", (Join-Path $Root "firmware\data\lump.bin")) }   # the "lump" partition

    if ($Paced) {
        & $Py -I (Join-Path $Root "tools\paced_esptool.py") --chip esp32s3 --port $Port --no-stub --baud 921600 `
            write-flash --flash-mode dio --flash-size 16MB @Images
    } else {
        & $Py -m esptool --chip esp32s3 --port $Port --baud 921600 write-flash --flash-mode dio --flash-size 16MB @Images
    }
    if ($LASTEXITCODE) { throw "flashing failed (try -Paced)" }
} finally {
    if ($Task) { Start-ScheduledTask -TaskName "DeskBuddy Bridge" }
}
