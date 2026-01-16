@echo off
chcp 65001 > nul
echo.
echo ================================================
echo    J.A.R.V.I.S. Voice Assistant Installation
echo ================================================
echo.

:: Проверка Python
python --version > nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create venv
    pause
    exit /b 1
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing dependencies...
pip install --upgrade pip
pip install pyttsx3 SpeechRecognition pygame requests
pip install piper-tts onnxruntime sounddevice

:: Специально для Windows
echo [4/4] Installing Windows-specific dependencies...
pip install pywin32 comtypes

echo.
echo ================================================
echo    Downloading J.A.R.V.I.S. voice model...
echo ================================================
echo.

:: Создаем папку для моделей
if not exist models mkdir models

:: Проверяем PowerShell
powershell -Command "& {[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.SecurityProtocolType]::Tls12; }" > nul 2>&1

echo Downloading voice model (this may take a minute)...
powershell -Command "& {
    $url = 'https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en_GB-joe-medium.onnx'
    $output = 'models\jarvis_voice.onnx'
    (New-Object System.Net.WebClient).DownloadFile($url, $output)
    Write-Host 'Voice model downloaded successfully!' -ForegroundColor Green
}"

echo.
echo ================================================
echo    INSTALLATION COMPLETE!
echo ================================================
echo.
echo To run J.A.R.V.I.S.:
echo 1. venv\Scripts\activate.bat
echo 2. python main.py
echo.
echo Press any key to test the installation...
pause > nul

:: Тестовый запуск
echo.
echo Testing J.A.R.V.I.S....
python -c "
import sys
sys.path.append('.')
try:
    print('Testing imports...')
    import pygame
    import pyttsx3
    print('All good! J.A.R.V.I.S. is ready.')
except Exception as e:
    print(f'Error: {e}')
"

echo.
echo Installation complete! Press any key to exit...
pause > nul