@echo off
echo Установка J.A.R.V.I.S. для Windows
echo ===================================

REM Создание виртуального окружения
echo Создание виртуального окружения...
python -m venv venv

REM Активация виртуального окружения
echo Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Обновление pip
echo Обновление pip...
python -m pip install --upgrade pip

REM Установка зависимостей
echo Установка зависимостей...
pip install -r requirements.txt

REM Установка PyAudio (особая инструкция для Windows)
echo Установка PyAudio...
pip install PyAudio

echo.
echo Установка завершена!
echo.
echo Для запуска выполните:
echo 1. venv\Scripts\activate.bat
echo 2. python main.py
echo.
pause