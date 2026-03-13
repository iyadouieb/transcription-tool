@echo off
chcp 65001 > nul
cd /d "%~dp0"

echo Outil de Transcription de Reunion
echo.
echo 1. Lancer l'application
echo 2. Creer un raccourci sur le bureau
echo 3. Quitter
echo.
set /p choice="Choisissez une option (1-3): "

if "%choice%"=="1" (
    python launcher.py
    exit /b
) else if "%choice%"=="2" (
    echo.
    echo Veuillez patienter pendant la creation du raccourci...
    echo.
    python create_shortcut.py
    exit /b
) else (
    exit /b
)


