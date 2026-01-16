@echo off
chcp 65001 > nul
echo.
echo Starting J.A.R.V.I.S....
echo.

:: Проверяем виртуальное окружение
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found!
    echo Run install_jarvis.bat first
    pause
    exit /b 1
)

:: Активируем и запускаем
call venv\Scripts\activate.bat
python main.py

:: Если ошибка
if errorlevel 1 (
    echo.
    echo Failed to start J.A.R.V.I.S.
    echo Try running: pip install -r requirements.txt
    pause
)