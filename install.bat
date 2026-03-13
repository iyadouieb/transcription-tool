@echo off
chcp 65001 > nul
title Installation - Outil de Transcription de Reunion

echo.
echo ============================================================
echo   INSTALLATION - Outil de Transcription de Reunion
echo ============================================================
echo.
echo Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python n'est pas installe ou non accessible dans PATH
    echo.
    echo Veuillez installer Python 3.8+ depuis https://www.python.org
    echo N'oubliez pas de cocher "Add Python to PATH" lors de l'installation
    echo.
    pause
    exit /b 1
)

echo.
echo Lancement du programme d'installation...
echo.
python setup.py

if errorlevel 1 (
    echo.
    echo Installation terminee avec des avertissements.
) else (
    echo.
    echo Installation terminee avec succes!
)

echo.
pause
