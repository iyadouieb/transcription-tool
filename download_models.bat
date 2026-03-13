@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

color 0B
cls

REM Get the directory where this batch file is located
set SCRIPT_DIR=%~dp0

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo.
    echo ╔════════════════════════════════════════════════════════════╗
    echo ║              ERROR - Python not found                      ║
    echo ╚════════════════════════════════════════════════════════════╝
    echo.
    echo Python 3.8 or higher is required.
    echo.
    pause
    exit /b 1
)

REM Run the download script
echo.
python "%SCRIPT_DIR%download_models.py"

pause
exit /b 0
