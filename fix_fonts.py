# fix_fonts.py
import re

with open('jarvis_final.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Удаляем font= из button_style
content = re.sub(r"'font'\s*:\s*Fonts\.[A-Z_]+,", "", content)

# Заменяем конкретные шрифты на Fonts константы
replacements = {
    'font=("Inter", 14, "bold")': 'font=Fonts.HEADING',
    'font=("Inter", 12)': 'font=Fonts.SUBHEADING',
    'font=("Inter", 11)': 'font=Fonts.NORMAL',
    'font=("Inter", 10)': 'font=Fonts.SMALL',
    'font=("Inter", 9)': 'font=Fonts.TINY',
    'font=("Consolas", 10)': 'font=Fonts.MONO',
    'font=("Consolas", 10, "bold")': 'font=Fonts.BUTTON',
}

for old, new in replacements.items():
    content = content.replace(old, new)

# Удаляем font= из button_style в setup_styles
if "'font': Fonts." in content:
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if "'font': Fonts." in line and "self.button_style" in "".join(new_lines[-5:]):
            continue  # Пропускаем эту строку
        new_lines.append(line)
    content = '\n'.join(new_lines)

with open('jarvis_final_fixed.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Шрифты исправлены! Запускайте: python jarvis_final_fixed.py")