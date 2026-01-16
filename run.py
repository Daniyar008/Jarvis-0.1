import subprocess
import sys
import os

print("Запуск J.A.R.V.I.S...")
print("=" * 50)

# Проверяем виртуальное окружение
if os.path.exists("venv"):
    print("Используется виртуальное окружение...")
    
    # Активируем и запускаем
    if sys.platform == "win32":
        subprocess.run([os.path.join("venv", "Scripts", "python.exe"), "main.py"])
    else:
        subprocess.run([os.path.join("venv", "bin", "python"), "main.py"])
else:
    print("Виртуальное окружение не найдено, запускаю напрямую...")
    subprocess.run([sys.executable, "main.py"])

input("\nНажмите Enter для выхода...")