@echo off
chcp 65001
title Установка J.A.R.V.I.S.

echo.
echo ====================================================
echo        ПОЛНАЯ УСТАНОВКА J.A.R.V.I.S.
echo ====================================================
echo.

:: Проверка Python
echo [1/7] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не установлен!
    echo Скачайте и установите Python 3.8+ с python.org
    pause
    exit /b 1
)

:: Создание виртуального окружения
echo [2/7] Создание виртуального окружения...
python -m venv venv
if errorlevel 1 (
    echo ОШИБКА: Не удалось создать окружение!
    pause
    exit /b 1
)

:: Активация
echo [3/7] Активация окружения...
call venv\Scripts\activate.bat

:: Обновление pip
echo [4/7] Обновление pip...
python -m pip install --upgrade pip

:: Установка C++ Build Tools для PyAudio (если нужно)
echo [5/7] Установка основных библиотек...
pip install setuptools wheel

:: Установка библиотек ПО ОЧЕРЕДИ
echo [6/7] Установка SpeechRecognition...
pip install SpeechRecognition

echo Установка pygame...
pip install pygame

echo Установка pyttsx3...
pip install pyttsx3

echo Установка Edge TTS...
pip install edge-tts

echo Установка requests...
pip install requests

echo Установка Pillow...
pip install Pillow

:: Установка PyAudio через wheel
echo [7/7] Установка PyAudio...
pip install pipwin
pipwin install pyaudio

echo.
echo ====================================================
echo УСТАНОВКА ЗАВЕРШЕНА!
echo ====================================================
echo.
echo Библиотеки установлены:
echo ✓ SpeechRecognition  ✓ pygame
echo ✓ pyttsx3            ✓ edge-tts  
echo ✓ requests           ✓ Pillow
echo ✓ PyAudio (через pipwin)
echo.
echo Для запуска используйте start.bat
echo.
pause