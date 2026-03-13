@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

color 0A
cls

REM Get the directory where this batch file is located
set SCRIPT_DIR=%~dp0

REM Check if Python is installed and accessible
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo.
    echo ╔════════════════════════════════════════════════════════════╗
    echo ║              ERROR - Python not found                      ║
    echo ╚════════════════════════════════════════════════════════════╝
    echo.
    echo Python 3.8 or higher is required.
    echo Please ensure Python is installed and added to PATH.
    echo.
    pause
    exit /b 1
)

REM Run the update script
echo.
color 0B
python "%SCRIPT_DIR%update.py"

if errorlevel 1 (
    color 0C
    echo.
    echo Update failed. Please check the error messages above.
    echo.
    pause
    exit /b 1
) else (
    color 0A
)

pause
exit /b 0
