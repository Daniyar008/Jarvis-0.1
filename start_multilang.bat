@echo off
chcp 65001
title J.A.R.V.I.S. Bilingual

echo.
echo ============================================
echo   J.A.R.V.I.S. - Русский/Английский ассистент
echo ============================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo Виртуальное окружение не найдено!
    echo Запустите setup.bat для установки зависимостей
    pause
    exit /b 1
)

echo Запуск двуязычного Джарвиса...
echo Система поддерживает русский и английский языки
echo.
echo Supported languages:
echo   - Russian (ru-RU-SvetlanaNeural)
echo   - English (en-GB-SoniaNeural)
echo.
python main_multilang.py

if errorlevel 1 (
    echo.
    echo Ошибка запуска!
    pause
)