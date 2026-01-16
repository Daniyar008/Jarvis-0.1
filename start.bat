@echo off
chcp 65001
title J.A.R.V.I.S.

echo.
echo ============================================
echo   Запуск J.A.R.V.I.S. Voice Assistant
echo ============================================
echo.

:: Проверяем наличие виртуального окружения
@REM if exist "venv\Scripts\activate.bat" (
@REM     echo [1/2] Активация виртуального окружения...
@REM     call venv\Scripts\activate.bat
@REM ) else (
@REM     echo ВНИМАНИЕ: Виртуальное окружение не найдено!
@REM     echo Хотите установить библиотеки? (Y/N)
@REM     choice /c YN /n
@REM     if errorlevel 2 (
@REM         echo Запуск без установки...
@REM     ) else (
@REM         echo Запускаю установку библиотек...
@REM         if exist "setup.bat" (
@REM             call setup.bat
@REM             call venv\Scripts\activate.bat
@REM         ) else (
@REM             echo Файл setup.bat не найден!
@REM             echo Создайте его по инструкции.
@REM             pause
@REM             exit /b 1
@REM         )
@REM     )
@REM )

echo [2/2] Запуск J.A.R.V.I.S....
echo.

python main.py

if errorlevel 1 (
    echo.
    echo ОШИБКА запуска!
    echo.
    echo Попробуйте:
    echo 1. Удалите папку venv и запустите setup.bat
    echo 2. Или установите библиотеки вручную:
    echo    pip install pyttsx3 SpeechRecognition pygame
    echo.
    pause
)