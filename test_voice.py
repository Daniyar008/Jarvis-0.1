import pyttsx3
import pygame
import time

print("Тест голосовой системы...")

# Инициализация pygame
try:
    pygame.mixer.init()
    print("✓ PyGame инициализирован")
except Exception as e:
    print(f"✗ Ошибка PyGame: {e}")

# Инициализация TTS
try:
    engine = pyttsx3.init()
    print("✓ pyttsx3 инициализирован")
    
    # Получаем голоса
    voices = engine.getProperty('voices')
    print(f"✓ Найдено голосов: {len(voices)}")
    
    for i, voice in enumerate(voices):
        print(f"\nГолос {i+1}:")
        print(f"  Имя: {voice.name}")
        print(f"  ID: {voice.id}")
        print(f"  Языки: {voice.languages}")
        
        # Тестируем русский голос
        if 'russian' in str(voice.languages).lower() or 'ru' in str(voice.id).lower():
            print("  ⚡ ТЕСТИРУЮ РУССКИЙ ГОЛОС...")
            engine.setProperty('voice', voice.id)
            engine.setProperty('rate', 180)
            engine.setProperty('volume', 1.0)
            
            print("  Говорю: 'Привет, я Джарвис'")
            engine.say("Привет, я Джарвис")
            engine.runAndWait()
            time.sleep(1)
            
            print("  Говорю: 'Тест голосовой системы пройден'")
            engine.say("Тест голосовой системы пройден")
            engine.runAndWait()
            print("  ✓ УСПЕХ!")
            break
    
except Exception as e:
    print(f"✗ Ошибка: {e}")

input("\nНажмите Enter для выхода...")