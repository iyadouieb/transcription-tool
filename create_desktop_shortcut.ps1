# PowerShell script to create desktop shortcut for Meeting Transcription Tool
# This script creates a shortcut on the desktop with the custom icon

# Enable error output
$ErrorActionPreference = "Continue"

# Get the directory where this script is located
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Script directory: $scriptDir"

# Paths
$launcherPath = Join-Path $scriptDir "launcher.py"
$iconPath = Join-Path $scriptDir "icon.ico"
$desktopPath = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktopPath "Outil de Transcription.lnk"

Write-Host "Launcher path: $launcherPath"
Write-Host "Desktop path: $desktopPath"
Write-Host "Shortcut path: $shortcutPath"

# Check if launcher.py exists
if (-not (Test-Path $launcherPath)) {
    Write-Host "ERROR: launcher.py not found at $launcherPath"
    Read-Host "Press Enter to continue"
    exit 1
}

# Check if we need to create icon from logo.png
$logoPngPath = Join-Path $scriptDir "logo.png"
if ((Test-Path $logoPngPath) -and -not (Test-Path $iconPath)) {
    Write-Host "Converting logo.png to icon.ico..."
    
    $pythonCode = @"
from PIL import Image
import sys

try:
    img = Image.open(r'$logoPngPath')
    # Ensure it's RGB
    if img.mode != 'RGB':
        img = img.convert('RGB')
    # Resize to common icon sizes
    img.save(r'$iconPath', 'ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
    print(f"Icon created successfully: $iconPath")
except Exception as e:
    print(f"Icon creation failed: {e}")
    sys.exit(1)
"@
    
    python -c $pythonCode
    
    if (-not (Test-Path $iconPath)) {
        Write-Host "Warning: Could not create .ico file"
    }
}

# Get Python executable path
try {
    $pythonExe = (Get-Command python -ErrorAction Stop).Source
    Write-Host "Python path: $pythonExe"
} catch {
    Write-Host "ERROR: Python not found in PATH"
    Read-Host "Press Enter to continue"
    exit 1
}

# Create shortcut using COM object
try {
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut($shortcutPath)
    
    # Set target to python launcher
    $Shortcut.TargetPath = $pythonExe
    $Shortcut.Arguments = "`"$launcherPath`""
    $Shortcut.WorkingDirectory = $scriptDir
    $Shortcut.Description = "Outil de Transcription de Reunion"
    $Shortcut.WindowStyle = 1  # Normal window
    
    # Set icon if it exists
    if (Test-Path $iconPath) {
        Write-Host "Setting icon: $iconPath"
        $Shortcut.IconLocation = $iconPath
    }
    
    # Save the shortcut
    $Shortcut.Save()
    
    Write-Host ""
    Write-Host "========================================"
    Write-Host "✓ Raccourci cree avec succes!"
    Write-Host "========================================"
    Write-Host "Location: $shortcutPath"
    Write-Host ""
    Write-Host "Vous pouvez maintenant double-cliquer sur"
    Write-Host "'Outil de Transcription' sur votre bureau"
    Write-Host "pour lancer l'application."
    Write-Host ""
    
} catch {
    Write-Host "ERROR: Failed to create shortcut"
    Write-Host "Error details: $_"
    Read-Host "Press Enter to continue"
    exit 1
}

Read-Host "Press Enter to close this window"

