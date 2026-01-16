import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font
import threading
import queue
import json
import os
import sys
import subprocess
import datetime
import time
import webbrowser
import warnings
import random
import pygame
import tempfile
import pyautogui
import platform
import atexit
import re

warnings.filterwarnings("ignore")

# ========== ПРОВЕРКА ОС ==========
print(f"ОС: {platform.system()} {platform.release()}")

# ========== ПРОВЕРКА БИБЛИОТЕК ==========
print("\n" + "=" * 60)
print("J.A.R.V.I.S. - Voice Assistant v4.0")
print("MATRIX STYLE WITH COMMAND BUILDER")
print("=" * 60)
print("\n🔍 Проверка зависимостей...")

deps = {}

try:
    import pyttsx3
    deps['pyttsx3'] = True
    print("  ✅ pyttsx3")
except ImportError:
    deps['pyttsx3'] = False
    print("  ❌ pyttsx3")

try:
    import speech_recognition as sr
    deps['speech_recognition'] = True
    print("  ✅ SpeechRecognition")
except ImportError:
    deps['speech_recognition'] = False
    print("  ❌ SpeechRecognition")

try:
    import pygame
    deps['pygame'] = True
    print("  ✅ pygame")
except ImportError:
    deps['pygame'] = False
    print("  ❌ pygame")

try:
    import pyaudio
    deps['pyaudio'] = True
    print("  ✅ PyAudio")
except ImportError:
    deps['pyaudio'] = False
    print("  ❌ PyAudio")

try:
    import pyautogui
    deps['pyautogui'] = True
    print("  ✅ pyautogui")
except ImportError:
    deps['pyautogui'] = False
    print("  ❌ pyautogui")

print("\n" + "=" * 60)

# ========== ПРЕДОПРЕДЕЛЕННЫЕ ГОЛОСА ==========
VOICES = {
    "Русские": {
        "Ирина": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_RU-RU_IRINA_11.0",
        "Павел": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_RU-RU_PAVEL_11.0",
        "Мария": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\MSTTS_V110_ruRU_MariaM"
    },
    "Английские": {
        "David": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_DAVID_11.0",
        "Zira": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_ZIRA_11.0",
        "Mark": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_MARK_11.0",
        "George": "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\MSTTS_V110_enGB_GeorgeM"
    }
}

# ========== СТИЛИ МАТРИЦЫ ==========
class MatrixStyles:
    COLORS = {
        "bg_dark": "#0a0a0a",
        "bg_darker": "#000000",
        "bg_card": "#001100",
        "bg_input": "#002200",
        "primary": "#00ff00",
        "primary_light": "#00ff88",
        "primary_dark": "#008800",
        "secondary": "#00aa00",
        "accent": "#00cc00",
        "text": "#00ff00",
        "text_secondary": "#00aa00",
        "text_muted": "#008800",
        "success": "#00ff00",
        "warning": "#ffff00",
        "error": "#ff0000",
        "border": "#003300",
        "button_bg": "#002200",
        "button_hover": "#004400",
        "button_active": "#001100",
        "scrollbar": "#004400",
        "scrollbar_bg": "#001100",
        "matrix_glow": "#00ff00",
        "terminal_bg": "#001100",
        "terminal_text": "#00ff00",
    }
    
    FONTS = {
        "title": ("Courier New", 28, "bold"),
        "subtitle": ("Courier New", 10, "italic"),
        "heading": ("Courier New", 12, "bold"),
        "subheading": ("Courier New", 10, "bold"),
        "normal": ("Consolas", 10),
        "mono": ("Consolas", 10),
        "small": ("Consolas", 9),
        "button": ("Consolas", 10, "bold")
    }
    
    @staticmethod
    def create_button(parent, text, command, **kwargs):
        bg = kwargs.get('bg', MatrixStyles.COLORS['button_bg'])
        fg = kwargs.get('fg', MatrixStyles.COLORS['text'])
        font = kwargs.get('font', MatrixStyles.FONTS['button'])
        padx = kwargs.get('padx', 15)
        pady = kwargs.get('pady', 8)
        
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            relief='flat',
            bd=0,
            cursor='hand2',
            activebackground=MatrixStyles.COLORS['button_hover'],
            activeforeground=MatrixStyles.COLORS['text']
        )
        
        def on_enter(e):
            btn.config(bg=MatrixStyles.COLORS['button_hover'])
        
        def on_leave(e):
            btn.config(bg=bg)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    @staticmethod
    def create_card(parent, **kwargs):
        """Создает карточку в стиле матрицы"""
        bg = kwargs.get('bg', MatrixStyles.COLORS['bg_card'])
        relief = kwargs.get('relief', 'flat')
        bd = kwargs.get('bd', 1)
        
        card = tk.Frame(
            parent,
            bg=bg,
            relief=relief,
            bd=bd,
            highlightbackground=MatrixStyles.COLORS['border'],
            highlightthickness=1
        )
        
        return card
    
    @staticmethod
    def create_label(parent, text, **kwargs):
        """Создает метку в стиле матрицы"""
        bg = kwargs.get('bg', MatrixStyles.COLORS['bg_card'])
        fg = kwargs.get('fg', MatrixStyles.COLORS['text'])
        font = kwargs.get('font', MatrixStyles.FONTS['normal'])
        
        label = tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            justify=kwargs.get('justify', 'left')
        )
        
        return label

# ========== ГОЛОСОВОЙ АССИСТЕНТ ==========
class VoiceAssistant:
    def __init__(self, message_queue=None):
        self.is_listening = False
        self.is_activated = False
        self.mouse_moving = False
        self.mouse_direction = None
        self.commands = {}
        self.audio_queue = queue.Queue()
        self.message_queue = message_queue if message_queue else queue.Queue()
        self.current_language = "ru"
        self.tts_mode = "pyttsx3"
        
        self.activation_phrases = [
            "джарвис", "jarvis", "привет джарвис", "эй джарвис", 
            "джарвис ты здесь", "джарвис где ты", "слушай джарвис"
        ]
        
        self.available_voices = VOICES
        self.current_voice_name = "Ирина"
        self.current_voice_id = None
        
        self.setup_tts()
        self.setup_speech_recognition()
        self.test_voice_initialization()

        self.audio_thread = threading.Thread(target=self.audio_worker, daemon=True)
        self.audio_thread.start()
        
        self.mouse_thread = None
        
        self.load_commands()
        
        print(f"✓ Язык: {self.current_language}, Режим TTS: {self.tts_mode}")
        print(f"✓ Используются предустановленные голоса")
    
    def test_voice_initialization(self):
        """Тестовая инициализация голоса"""
        print("\n" + "="*60)
        print("🔊 ТЕСТИРОВАНИЕ ГОЛОСОВОЙ СИСТЕМЫ")
        print("="*60)
        
        if self.tts_mode == "pyttsx3":
            try:
                # Получаем список доступных голосов
                voices = self.pyttsx3_engine.getProperty('voices')
                print(f"✓ Найдено голосов в системе: {len(voices)}")
                
                for i, voice in enumerate(voices):
                    print(f"  {i+1}. {voice.name}")
                    print(f"     ID: {voice.id}")
                    print(f"     Язык: {voice.languages}")
                
                # Пробуем установить русский голос
                for voice in voices:
                    if 'russian' in str(voice.languages).lower() or 'ru' in str(voice.id).lower():
                        self.pyttsx3_engine.setProperty('voice', voice.id)
                        print(f"✓ Установлен русский голос: {voice.name}")
                        break
                
                # Тестовое произнесение
                print("✓ Пробую сказать тестовую фразу...")
                self.pyttsx3_engine.say("Тест голосовой системы. Джарвис активирован.")
                self.pyttsx3_engine.runAndWait()
                print("✓ Тест голоса пройден успешно!")
                
            except Exception as e:
                print(f"✗ Ошибка теста голоса: {e}")
        else:
            print("✗ Голосовой движок не инициализирован")
        
        print("="*60 + "\n")

    def setup_tts(self):
        if deps.get('pyttsx3', False):
            print("✓ Используем pyttsx3")
            try:
                self.pyttsx3_engine = pyttsx3.init()
                self.pyttsx3_engine.setProperty('rate', 180)
                self.pyttsx3_engine.setProperty('volume', 1.0)
                
                self.tts_mode = "pyttsx3"
                print("  ✓ Голосовой движок инициализирован")
                
                # Устанавливаем голос Ирина по умолчанию
                self.set_voice_by_name("Ирина")
                
            except Exception as e:
                print(f"✗ Ошибка pyttsx3: {e}")
                self.tts_mode = "none"
        else:
            print("✗ TTS недоступен")
            self.tts_mode = "none"
    
    def set_voice_by_name(self, voice_name):
        """Установка голоса по имени из предопределенного списка"""
        if self.tts_mode != "pyttsx3":
            return False
        
        for lang_category, voices in self.available_voices.items():
            if voice_name in voices:
                try:
                    voice_id = voices[voice_name]
                    
                    # Получаем все доступные голоса
                    all_voices = self.pyttsx3_engine.getProperty('voices')
                    found = False
                    
                    # Ищем голос по ID
                    for voice in all_voices:
                        if voice_id in voice.id:
                            self.pyttsx3_engine.setProperty('voice', voice.id)
                            self.current_voice_name = voice_name
                            self.current_voice_id = voice.id
                            found = True
                            
                            # Устанавливаем язык
                            if "рус" in lang_category.lower():
                                self.current_language = "ru"
                            elif "англ" in lang_category.lower():
                                self.current_language = "en"
                            
                            print(f"✓ Голос установлен: {voice_name} (язык: {self.current_language})")
                            break
                    
                    if not found:
                        print(f"✗ Голос {voice_name} не найден в системе")
                        return False
                    
                    return True
                    
                except Exception as e:
                    print(f"Ошибка установки голоса {voice_name}: {e}")
                    return False
        
        print(f"✗ Голос '{voice_name}' не найден в списке доступных")
        return False
    
    def change_voice(self, voice_name):
        if self.set_voice_by_name(voice_name):
            response = f"Голос изменен на {voice_name}"
            self.speak(response)
            return response
        return f"Не удалось изменить голос на {voice_name}"
    
    def setup_speech_recognition(self):
        if deps.get('speech_recognition', False) and deps.get('pyaudio', False):
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=2)
                print("✓ Распознавание речи готово")
            except Exception as e:
                print(f"✗ Ошибка микрофона: {e}")
                self.recognizer = None
                self.microphone = None
        else:
            print("✗ Распознавание речи недоступно")
            self.recognizer = None
            self.microphone = None
    
    def can_listen(self):
        return self.recognizer is not None and self.microphone is not None
    
    def audio_worker(self):
        while True:
            try:
                audio_data = self.audio_queue.get(timeout=1)
                if audio_data["type"] == "file":
                    pygame.mixer.music.load(audio_data["path"])
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10)
                    try:
                        os.unlink(audio_data["path"])
                    except:
                        pass
            except queue.Empty:
                continue
    
    def speak(self, text):
        """Произнесение текста - исправленная версия"""
        if self.tts_mode == "none":
            print(f"[TTS]: {text}")
            return
        
        # Используем отдельный поток для каждого вызова с собственным движком
        thread = threading.Thread(target=self._speak_with_new_engine, args=(text,), daemon=True)
        thread.start()

    def _speak_with_new_engine(self, text):
        """Произносит текст используя новый экземпляр движка"""
        try:
            # Создаем новый движок для каждого вызова
            engine = pyttsx3.init()
            
            # Устанавливаем настройки
            if hasattr(self, 'current_voice_id') and self.current_voice_id:
                engine.setProperty('voice', self.current_voice_id)
            else:
                # Ищем русский голос по умолчанию
                voices = engine.getProperty('voices')
                for voice in voices:
                    if 'russian' in str(voice.languages).lower() or 'ru' in str(voice.id).lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            engine.setProperty('rate', 180)
            engine.setProperty('volume', 1.0)
            
            # Произносим текст
            print(f"[TTS Speaking]: {text[:50]}...")
            engine.say(text)
            engine.runAndWait()
            
            # Останавливаем и удаляем движок
            engine.stop()
            
        except RuntimeError as e:
            if "run loop already started" in str(e):
                print(f"[TTS Warning]: Движок уже работает, пропускаю: {text[:30]}...")
            else:
                print(f"[TTS Error]: {e}")
        except Exception as e:
            print(f"[TTS Error]: {e}")

    def _speak_thread_safe(self, text):
        """Поток для синтеза речи с обработкой ошибок и предотвращением блокировок"""
        try:
            if self.tts_mode == "pyttsx3":
                # Создаем новый движок для каждого вызова, чтобы избежать блокировок
                engine = pyttsx3.init()
                
                # Копируем настройки из основного движка
                if hasattr(self, 'current_voice_id') and self.current_voice_id:
                    engine.setProperty('voice', self.current_voice_id)
                else:
                    # Ищем русский голос
                    voices = engine.getProperty('voices')
                    for voice in voices:
                        if 'russian' in str(voice.languages).lower() or 'ru' in str(voice.id).lower():
                            engine.setProperty('voice', voice.id)
                            break
                
                engine.setProperty('rate', 180)
                engine.setProperty('volume', 1.0)
                
                # Произносим текст
                engine.say(text)
                engine.runAndWait()
                
                # Уничтожаем движок после использования
                engine.stop()
                del engine
                
        except RuntimeError as e:
            if "run loop already started" in str(e):
                # Это нормально, движок уже работает в другом потоке
                print(f"[TTS Info]: {text[:50]}... (уже говорю)")
            else:
                print(f"[TTS Error]: {e}")
        except Exception as e:
            print(f"[TTS Error]: {e} - текст: {text[:30]}...")
        
        def _speak_thread(self, text):
            """Поток для синтеза речи с обработкой ошибок"""
            try:
                if self.tts_mode == "pyttsx3":
                    # Останавливаем предыдущее воспроизведение
                    self.pyttsx3_engine.stop()
                    # Произносим текст
                    self.pyttsx3_engine.say(text)
                    self.pyttsx3_engine.runAndWait()
            except Exception as e:
                print(f"Ошибка синтеза речи: {e}")
                # Если произошла ошибка, выводим текст в консоль
                print(f"[TTS ERROR, text was]: {text}")
    
    def check_activation(self, text):
        text_lower = text.lower()
        for phrase in self.activation_phrases:
            if phrase in text_lower:
                return True
        return False
    
    def load_commands(self):
        """Загрузка команд из файла"""
        try:
            if os.path.exists('commands.json'):
                with open('commands.json', 'r', encoding='utf-8') as f:
                    self.commands = json.load(f)
                print(f"✓ Загружено {len(self.commands)} команд")
            else:
                self.create_default_commands()
        except Exception as e:
            print(f"Ошибка загрузки команд: {e}")
            self.create_default_commands()
    
    def create_default_commands(self):
        """Создание команд по умолчанию"""
        self.commands = {
            "джарвис": {"action": "say", "params": "Да, сэр? Слушаю вас."},
            "привет": {"action": "say", "params": "Добрый вечер, сэр. Джарвис к вашим услугам."},
            "как дела": {"action": "say", "params": "Всё функционирует в штатном режиме, сэр."},
            "время": {"action": "time", "params": ""},
            "дата": {"action": "date", "params": ""},
            "выключись": {"action": "say", "params": "До свидания, сэр. Выключаюсь."},
            "спасибо": {"action": "say", "params": "Всегда к вашим услугам, сэр."},
            "тест": {"action": "say", "params": "Тест пройден успешно, сэр."},
            
            "открой яндекс": {"action": "open_url", "params": "https://yandex.ru"},
            "открой браузер": {"action": "open_url", "params": "https://google.com"},
            "открой гитхаб": {"action": "open_url", "params": "https://github.com"},
            "открой youtube": {"action": "open_url", "params": "https://youtube.com"},
            
            "запусти калькулятор": {"action": "run_program", "params": "calc.exe"},
            "запусти блокнот": {"action": "run_program", "params": "notepad.exe"},
            "запусти проводник": {"action": "run_program", "params": "explorer.exe"},
            
            "сверни окно": {"action": "minimize_window", "params": ""},
            "разверни окно": {"action": "maximize_window", "params": ""},
            "закрой окно": {"action": "close_window", "params": ""},
            "переключи окно": {"action": "switch_window", "params": ""},
            
            "громче": {"action": "volume_up", "params": ""},
            "тише": {"action": "volume_down", "params": ""},
            "громкость на максимум": {"action": "volume_max", "params": ""},
            "выключи звук": {"action": "volume_mute", "params": ""},
            "включи звук": {"action": "volume_unmute", "params": ""},
            
            "смени голос": {"action": "open_voice_window", "params": ""},
            "голос ирина": {"action": "set_voice", "params": "Ирина"},
            "голос павел": {"action": "set_voice", "params": "Павел"},
            "голос давид": {"action": "set_voice", "params": "David"},
            "голос зира": {"action": "set_voice", "params": "Zira"},
            "английский голос": {"action": "set_voice", "params": "David"},
            "русский голос": {"action": "set_voice", "params": "Ирина"},
            "английский язык": {"action": "change_language", "params": "en"},
            "русский язык": {"action": "change_language", "params": "ru"},
            
            "список команд": {"action": "list_commands", "params": ""},
            
            "двигай мышь вправо": {"action": "start_mouse_move", "params": "right"},
            "двигай мышь влево": {"action": "start_mouse_move", "params": "left"},
            "двигай мышь вверх": {"action": "start_mouse_move", "params": "up"},
            "двигай мышь вниз": {"action": "start_mouse_move", "params": "down"},
            "останови мышь": {"action": "stop_mouse_move", "params": ""},
            "кликни мышью": {"action": "mouse_click", "params": ""},
            "двойной клик": {"action": "double_click", "params": ""},
            "правый клик": {"action": "right_click", "params": ""},
            
            "сделай скриншот": {"action": "take_screenshot", "params": ""},
            "напечатай": {"action": "type_text", "params": ""},
            
            "создай команду": {"action": "open_command_builder", "params": ""},
            "редактировать команды": {"action": "edit_commands", "params": ""},
            
            # ... существующие команды ...
            
            # Добавьте эти команды:
            "тише": {"action": "volume_down", "params": ""},
            "громче": {"action": "volume_up", "params": ""},
            "сверни окно": {"action": "minimize_window", "params": ""},
            "разверни окно": {"action": "maximize_window", "params": ""},
            "переключи окно": {"action": "switch_window", "params": ""},
            "двигай мышь вправо": {"action": "start_mouse_move", "params": "right"},
            "двигай мышь влево": {"action": "start_mouse_move", "params": "left"},
            "двигай мышь вверх": {"action": "start_mouse_move", "params": "up"},
            "двигай мышь вниз": {"action": "start_mouse_move", "params": "down"},
            "останови мышь": {"action": "stop_mouse_move", "params": ""},
            
            # Улучшенные команды для Windows
            "сверни все окна": {"action": "run_program", "params": "explorer shell:::{3080F90D-D7AD-11D9-BD98-0000947B0257}"},
            "покажи рабочий стол": {"action": "run_program", "params": "explorer shell:::{3080F90D-D7AD-11D9-BD98-0000947B0257}"},
            
            # Добавьте эти команды для тестирования
            "тест звука": {"action": "say", "params": "Тестирую звуковую систему. Раз, два, три. Тест завершен."},
            "проверка микрофона": {"action": "say", "params": "Микрофон проверен. Я вас слышу."},
            "настройки": {"action": "run_program", "params": "ms-settings:"},
        }
        self.save_commands()
    
    def save_commands(self):
        """Сохранение команд в файл"""
        try:
            with open('commands.json', 'w', encoding='utf-8') as f:
                json.dump(self.commands, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения команд: {e}")
            return False
    
    def add_command(self, command, action, params):
        """Добавление новой команды"""
        self.commands[command.lower()] = {"action": action, "params": params}
        if self.save_commands():
            return f"Команда '{command}' добавлена"
        return "Ошибка добавления команды"
    
    def remove_command(self, command):
        """Удаление команды"""
        if command in self.commands:
            del self.commands[command]
            if self.save_commands():
                return f"Команда '{command}' удалена"
        return f"Команда '{command}' не найдена"
    
    def process_command(self, text):
        """Обработка голосовой команды - улучшенная версия"""
        text_lower = text.lower()
        
        # Проверяем активацию
        if not self.is_activated and self.check_activation(text_lower):
            self.is_activated = True
            if self.message_queue:
                self.message_queue.put({'type': 'activation', 'activated': True})
            response = "Да, сэр? Чем могу помочь?"
            self.speak(response)
            return response
        
        if not self.is_activated:
            return "Скажите 'Джарвис' для активации"
        
        # Проверяем точные совпадения
        for command, data in self.commands.items():
            if command == text_lower:
                response = self.execute_command(data["action"], data["params"])
                return response
        
        # Проверяем частичные совпадения (команда содержится в сказанном)
        for command, data in self.commands.items():
            if command in text_lower:
                response = self.execute_command(data["action"], data["params"])
                return response
        
        # Динамические команды
        dynamic_commands = {
            "открой ": ("open_url", self.extract_website),
            "запусти ": ("run_program", self.extract_program),
            "напечатай ": ("type_text", self.extract_text),
            "найди ": ("search_web", self.extract_search),
            "скажи ": ("say", self.extract_text)
        }
        
        for prefix, (action, extractor) in dynamic_commands.items():
            if text_lower.startswith(prefix):
                params = extractor(text_lower[len(prefix):])
                if params:
                    response = self.execute_command(action, params)
                    return response
        
        # Если команда не найдена
        responses = ["Не понял команду", "Повторите, пожалуйста", "Можете повторить?"]
        response = random.choice(responses)
        self.speak(response)
        return response
    
    def extract_website(self, text):
        """Извлечение названия сайта из команды"""
        websites = {
            "яндекс": "https://yandex.ru",
            "гугл": "https://google.com",
            "ютуб": "https://youtube.com",
            "гитхаб": "https://github.com",
            "вк": "https://vk.com",
            "инстаграм": "https://instagram.com",
            "телеграм": "https://web.telegram.org",
            "обсидиан": "obsidian://open",  # Пример для Obsidian
        }
        
        for name, url in websites.items():
            if name in text:
                return url
        
        # Если сайт не найден в списке, пытаемся угадать
        if "." in text:
            if not text.startswith("http"):
                return f"https://{text}"
            return text
        
        return None
    
    def extract_program(self, text):
        """Извлечение названия программы"""
        programs = {
            "калькулятор": "calc.exe",
            "блокнот": "notepad.exe",
            "проводник": "explorer.exe",
            "пайнт": "mspaint.exe",
            "ворд": "winword.exe",
            "эксель": "excel.exe",
            "пауэрпоинт": "powerpnt.exe",
            "код": "code.exe",  # VS Code
            "обсидиан": "obsidian.exe",  # Obsidian
            "фотошоп": "photoshop.exe",
            "браузер": "chrome.exe",
            "опера": "opera.exe",
            "файрфокс": "firefox.exe",
            "телеграм": "telegram.exe",
            "дискорд": "discord.exe"
        }
        
        for name, exe in programs.items():
            if name in text:
                return exe
        
        # Если программа не найдена, добавляем .exe
        if not text.endswith(".exe"):
            return f"{text}.exe"
        
        return text
    
    def extract_text(self, text):
        """Извлечение текста для произнесения или печати"""
        return text.strip()
    
    def extract_search(self, text):
        """Извлечение текста для поиска"""
        return text.strip()
    
    def execute_command(self, action, params):
        """Выполнение команды - улучшенная версия"""
        try:
            if action == "say":
                self.speak(params)
                return params
            
            elif action == "time":
                current_time = datetime.datetime.now().strftime("%H:%M")
                response = f"Сейчас {current_time}"
                self.speak(response)
                return response
            
            elif action == "date":
                months = ["января", "февраля", "марта", "апреля", "мая", "июня",
                         "июля", "августа", "сентября", "октября", "ноября", "декабря"]
                now = datetime.datetime.now()
                response = f"Сегодня {now.day} {months[now.month-1]} {now.year} года"
                self.speak(response)
                return response
            
            elif action == "open_url":
                try:
                    webbrowser.open(params)
                    site_name = params.split('//')[-1].split('/')[0]
                    response = f"Открываю {site_name}"
                    self.speak(response)
                    return response
                except Exception as e:
                    response = f"Не удалось открыть сайт: {str(e)[:30]}"
                    self.speak(response)
                    return response
            
            elif action == "run_program":
                try:
                    # Проверяем существование файла
                    if os.path.exists(params) or self.find_program(params):
                        subprocess.Popen(params, shell=True)
                        prog_name = os.path.basename(params).split('.')[0]
                        response = f"Запускаю {prog_name}"
                        self.speak(response)
                        return response
                    else:
                        response = f"Программа {params} не найдена"
                        self.speak(response)
                        return response
                except Exception as e:
                    response = f"Не удалось запустить программу: {str(e)[:30]}"
                    self.speak(response)
                    return response
            
            elif action == "search_web":
                try:
                    search_url = f"https://www.google.com/search?q={params.replace(' ', '+')}"
                    webbrowser.open(search_url)
                    response = f"Ищу {params} в интернете"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось выполнить поиск"
                    self.speak(response)
                    return response
            
            elif action == "minimize_window":
                try:
                    pyautogui.hotkey('win', 'down')
                    response = "Окно свернуто"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось свернуть окно"
                    self.speak(response)
                    return response
            
            elif action == "maximize_window":
                try:
                    pyautogui.hotkey('win', 'up')
                    response = "Окно развернуто"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось развернуть окно"
                    self.speak(response)
                    return response
            
            elif action == "close_window":
                try:
                    pyautogui.hotkey('alt', 'f4')
                    response = "Окно закрыто"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось закрыть окно"
                    self.speak(response)
                    return response
            
            elif action == "switch_window":
                try:
                    pyautogui.hotkey('alt', 'tab')
                    response = "Переключил окно"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось переключить окно"
                    self.speak(response)
                    return response
            
            elif action == "volume_up":
                try:
                    for _ in range(5):
                        pyautogui.press('volumeup')
                    response = "Громкость увеличена"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось изменить громкость"
                    self.speak(response)
                    return response
            
            elif action == "volume_down":
                try:
                    for _ in range(5):
                        pyautogui.press('volumedown')
                    response = "Громкость уменьшена"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось изменить громкость"
                    self.speak(response)
                    return response
            
            elif action == "volume_max":
                try:
                    for _ in range(50):
                        pyautogui.press('volumeup')
                    response = "Громкость на максимум"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось изменить громкость"
                    self.speak(response)
                    return response
            
            elif action == "volume_mute":
                try:
                    pyautogui.press('volumemute')
                    response = "Звук выключен"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось выключить звук"
                    self.speak(response)
                    return response
            
            elif action == "volume_unmute":
                try:
                    pyautogui.press('volumemute')
                    response = "Звук включен"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось включить звук"
                    self.speak(response)
                    return response
            
            elif action == "open_voice_window":
                response = "Открываю настройки голоса"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'open_voice_window'})
                return response
            
            elif action == "set_voice":
                result = self.change_voice(params)
                return result
            
            elif action == "change_language":
                if params == "en":
                    self.current_language = "en"
                    response = "Language changed to English"
                else:
                    self.current_language = "ru"
                    response = "Язык изменен на русский"
                self.speak(response)
                return response
            
            elif action == "open_command_builder":
                response = "Открываю конструктор команд"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'open_command_builder'})
                return response
            
            elif action == "edit_commands":
                response = "Открываю редактор команд"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'edit_commands'})
                return response
            
            elif action == "list_voices":
                response = "Открываю выбор голосов"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'open_voice_window'})
                return response
            
            elif action == "start_mouse_move":
                if deps.get('pyautogui', False):
                    self.mouse_moving = True
                    self.mouse_direction = params
                    if self.mouse_thread is None or not self.mouse_thread.is_alive():
                        self.mouse_thread = threading.Thread(target=self.move_mouse_loop, daemon=True)
                        self.mouse_thread.start()
                    response = f"Двигаю мышь {params}"
                    self.speak(response)
                    return response
                else:
                    response = "Управление мышью недоступно"
                    self.speak(response)
                    return response
            
            elif action == "stop_mouse_move":
                self.mouse_moving = False
                self.mouse_direction = None
                response = "Мышь остановлена"
                self.speak(response)
                return response
            
            elif action == "mouse_click":
                if deps.get('pyautogui', False):
                    try:
                        pyautogui.click()
                        response = "Клик выполнен"
                        self.speak(response)
                        return response
                    except:
                        response = "Не удалось выполнить клик"
                        self.speak(response)
                        return response
                else:
                    response = "Управление мышью недоступно"
                    self.speak(response)
                    return response
            
            elif action == "double_click":
                if deps.get('pyautogui', False):
                    try:
                        pyautogui.doubleClick()
                        response = "Двойной клик выполнен"
                        self.speak(response)
                        return response
                    except:
                        response = "Не удалось выполнить двойной клик"
                        self.speak(response)
                        return response
                else:
                    response = "Управление мышью недоступно"
                    self.speak(response)
                    return response
            
            elif action == "right_click":
                if deps.get('pyautogui', False):
                    try:
                        pyautogui.rightClick()
                        response = "Правый клик выполнен"
                        self.speak(response)
                        return response
                    except:
                        response = "Не удалось выполнить правый клик"
                        self.speak(response)
                        return response
                else:
                    response = "Управление мышью недоступно"
                    self.speak(response)
                    return response
            
            elif action == "take_screenshot":
                try:
                    screenshot = pyautogui.screenshot()
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"screenshot_{timestamp}.png"
                    screenshot.save(filename)
                    response = f"Скриншот сохранен как {filename}"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось сделать скриншот"
                    self.speak(response)
                    return response
            
            elif action == "type_text":
                if deps.get('pyautogui', False):
                    try:
                        pyautogui.write(params, interval=0.05)
                        response = f"Напечатано: {params[:20]}..."
                        self.speak(response)
                        return response
                    except:
                        response = "Не удалось напечатать текст"
                        self.speak(response)
                        return response
                else:
                    response = "Печать текста недоступна"
                    self.speak(response)
                    return response
            
            elif action == "list_commands":
                commands_list = "\n".join([f"• {cmd}" for cmd in self.commands.keys()])
                response = f"Доступные команды:\n{commands_list}"
                print("\n" + "="*60)
                print("📋 ДОСТУПНЫЕ КОМАНДЫ:")
                print("="*60)
                print(commands_list)
                print("="*60)
                self.speak("Команды перечислены в консоли")
                return "Команды в консоли"
        
        except Exception as e:
            response = f"Ошибка выполнения: {str(e)[:50]}"
            self.speak(response)
            return response
        
        return "Команда выполнена"
    
    def find_program(self, program_name):
        """Поиск программы в стандартных путях"""
        paths = [
            os.path.expandvars("%ProgramFiles%"),
            os.path.expandvars("%ProgramFiles(x86)%"),
            os.path.expandvars("%LOCALAPPDATA%\\Programs"),
            os.path.expandvars("%APPDATA%"),
            "C:\\",
            os.path.expanduser("~")
        ]
        
        for path in paths:
            try:
                for root, dirs, files in os.walk(path, topdown=True):
                    # Ограничиваем глубину поиска - только первые 3 уровня
                    depth = root[len(path):].count(os.sep)
                    if depth > 2:
                        dirs[:] = []  # Не заходить глубже
                        continue
                        
                    for file in files:
                        if file.lower() == program_name.lower():
                            return os.path.join(root, file)
            except Exception as e:
                continue  # Пропускаем ошибки доступа
        
        return None
    
    def move_mouse_loop(self):
        step = 10
        
        while self.mouse_moving and self.mouse_direction:
            try:
                x, y = pyautogui.position()
                
                if self.mouse_direction == "right":
                    pyautogui.moveTo(x + step, y)
                elif self.mouse_direction == "left":
                    pyautogui.moveTo(x - step, y)
                elif self.mouse_direction == "up":
                    pyautogui.moveTo(x, y - step)
                elif self.mouse_direction == "down":
                    pyautogui.moveTo(x, y + step)
                
                time.sleep(0.05)
                
            except:
                break
            
def main():
    try:
        # Инициализация pygame для звука
        try:
            pygame.mixer.init()
            print("✓ PyGame звуковая система инициализирована")
        except Exception as e:
            print(f"✗ Ошибка инициализации звука: {e}")
        
        root = tk.Tk()
        app = JarvisGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"\n❌ Ошибка запуска: {e}")
        print("=" * 60)
        input("\nНажмите Enter для выхода...")

# ========== ГЛАВНЫЙ ИНТЕРФЕЙС ==========
class JarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🔊 J.A.R.V.I.S. v4.0")
        self.root.geometry("1200x700")
        self.root.configure(bg=MatrixStyles.COLORS['bg_dark'])
        
        self.message_queue = queue.Queue()
        self.assistant = VoiceAssistant(self.message_queue)
        
        self.setup_ui()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.check_queue()
        self.root.after(1000, self.after_init)
        
        self.root.bind('<Control-j>', lambda e: self.start_listening())
        self.root.bind('<Control-k>', lambda e: self.stop_listening())
        self.root.bind('<Control-v>', lambda e: self.open_voice_window())
        self.root.bind('<Control-h>', lambda e: self.show_help())
        self.root.bind('<Control-b>', lambda e: self.open_command_builder())
        self.root.bind('<Control-e>', lambda e: self.edit_commands_file())
    
    def setup_ui(self):
        main_container = tk.Frame(self.root, bg=MatrixStyles.COLORS['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_navbar(main_container)
        
        self.notebook = self.create_notebook(main_container)
        
        self.create_statusbar(main_container)
    
    def create_navbar(self, parent):
        navbar = tk.Frame(parent, bg=MatrixStyles.COLORS['bg_darker'], height=40)
        navbar.pack(fill=tk.X, side=tk.TOP)
        navbar.pack_propagate(False)
        
        logo_frame = tk.Frame(navbar, bg=MatrixStyles.COLORS['bg_darker'])
        logo_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Label(logo_frame, text="J.A.R.V.I.S.", 
                font=MatrixStyles.FONTS['heading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_darker']).pack(side=tk.LEFT)
        
        nav_buttons = tk.Frame(navbar, bg=MatrixStyles.COLORS['bg_darker'])
        nav_buttons.pack(side=tk.LEFT, padx=50)
        
        nav_items = [
            ("🏠 Главная", self.show_home),
            ("🎤 Голос", self.show_voice),
            ("⚙️ Команды", self.show_commands),
            ("🔨 Конструктор", self.open_command_builder),
            ("🎮 Управление", self.show_control),
            ("📊 Статус", self.show_status),
            ("❓ Помощь", self.show_help)
        ]
        
        for text, command in nav_items:
            btn = tk.Button(nav_buttons, text=text, command=command,
                          bg=MatrixStyles.COLORS['button_bg'],
                          fg=MatrixStyles.COLORS['text'],
                          font=MatrixStyles.FONTS['small'],
                          padx=10,
                          pady=5,
                          relief='flat',
                          bd=0,
                          cursor='hand2')
            btn.pack(side=tk.LEFT, padx=2)
            
            def on_enter(e, b=btn):
                b.config(bg=MatrixStyles.COLORS['button_hover'])
            
            def on_leave(e, b=btn):
                b.config(bg=MatrixStyles.COLORS['button_bg'])
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
        
        control_frame = tk.Frame(navbar, bg=MatrixStyles.COLORS['bg_darker'])
        control_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Button(control_frame, text="✕", command=self.on_closing,
                 bg=MatrixStyles.COLORS['error'],
                 fg=MatrixStyles.COLORS['text'],
                 font=("Arial", 12),
                 padx=8,
                 pady=2,
                 relief='flat',
                 bd=0).pack(side=tk.LEFT, padx=2)
    
    def create_notebook(self, parent):
        style = ttk.Style()
        style.theme_create("matrix", settings={
            "TNotebook": {
                "configure": {
                    "background": MatrixStyles.COLORS['bg_dark'],
                    "tabmargins": [2, 5, 2, 0]
                }
            },
            "TNotebook.Tab": {
                "configure": {
                    "background": MatrixStyles.COLORS['bg_card'],
                    "foreground": MatrixStyles.COLORS['text'],
                    "padding": [10, 5],
                    "font": MatrixStyles.FONTS['normal']
                },
                "map": {
                    "background": [("selected", MatrixStyles.COLORS['button_bg'])],
                    "foreground": [("selected", MatrixStyles.COLORS['primary'])]
                }
            }
        })
        style.theme_use("matrix")
        
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.tab_home = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.tab_voice = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.tab_commands = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.tab_control = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.tab_status = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        
        notebook.add(self.tab_home, text="💻 Терминал")
        notebook.add(self.tab_voice, text="🎤 Голос")
        notebook.add(self.tab_commands, text="⚙️ Команды")
        notebook.add(self.tab_control, text="🎮 Управление")
        notebook.add(self.tab_status, text="📊 Статус")
        
        self.create_home_tab()
        self.create_voice_tab()
        self.create_commands_tab()
        self.create_control_tab()
        self.create_status_tab()
        
        return notebook
    
    def create_home_tab(self):
        left_frame = tk.Frame(self.tab_home, bg=MatrixStyles.COLORS['bg_dark'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5), pady=10)
        
        console_header = tk.Frame(left_frame, bg=MatrixStyles.COLORS['bg_card'])
        console_header.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(console_header, text="📟 СИСТЕМНЫЙ ТЕРМИНАЛ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=10,
                pady=8).pack(side=tk.LEFT)
        
        tk.Button(console_header, text="🗑️ Очистить", command=self.clear_console,
                 bg=MatrixStyles.COLORS['button_bg'],
                 fg=MatrixStyles.COLORS['text'],
                 font=MatrixStyles.FONTS['small'],
                 padx=8,
                 pady=2,
                 relief='flat',
                 bd=0).pack(side=tk.RIGHT, padx=10)
        
        terminal_frame = tk.Frame(left_frame, bg=MatrixStyles.COLORS['bg_input'])
        terminal_frame.pack(fill=tk.BOTH, expand=True)
        
        self.console_text = scrolledtext.ScrolledText(terminal_frame,
                                                     height=30,
                                                     bg=MatrixStyles.COLORS['terminal_bg'],
                                                     fg=MatrixStyles.COLORS['terminal_text'],
                                                     font=MatrixStyles.FONTS['mono'],
                                                     insertbackground=MatrixStyles.COLORS['primary'],
                                                     relief='flat',
                                                     borderwidth=0)
        self.console_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        self.console_text.tag_config('system', foreground=MatrixStyles.COLORS['secondary'])
        self.console_text.tag_config('user', foreground=MatrixStyles.COLORS['accent'])
        self.console_text.tag_config('jarvis', foreground=MatrixStyles.COLORS['primary'])
        self.console_text.tag_config('activation', foreground=MatrixStyles.COLORS['warning'])
        self.console_text.tag_config('error', foreground=MatrixStyles.COLORS['error'])
        
        right_frame = tk.Frame(self.tab_home, bg=MatrixStyles.COLORS['bg_dark'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=10)
        
        quick_frame = MatrixStyles.create_card(right_frame)
        quick_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(quick_frame, text="⚡ БЫСТРЫЕ ДЕЙСТВИЯ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack()
        
        buttons_frame = tk.Frame(quick_frame, bg=MatrixStyles.COLORS['bg_card'])
        buttons_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        quick_actions = [
            ("🎤 Тест голоса", self.test_voice),
            ("🔊 Тест звука", self.test_audio),
            ("🔊 Тест GUI", self.test_voice_in_gui),
            ("🎧 Тест микрофона", self.test_microphone),
            ("📝 Редактор команд", self.edit_commands_file),
            ("🔨 Конструктор", self.open_command_builder),
            ("🎭 Голоса", self.open_voice_window),
            ("🔄 Обновить", self.refresh_status),
            ("💾 Сохранить", self.save_settings)
        ]
        
        for text, command in quick_actions:
            btn = MatrixStyles.create_button(buttons_frame, text, command,
                                           bg=MatrixStyles.COLORS['button_bg'],
                                           pady=8)
            btn.pack(fill=tk.X, pady=3)
    
    def create_voice_tab(self):
        status_frame = MatrixStyles.create_card(self.tab_voice)
        status_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        tk.Label(status_frame, text="🎤 ГОЛОСОВОЕ УПРАВЛЕНИЕ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack()
        
        state_frame = tk.Frame(status_frame, bg=MatrixStyles.COLORS['bg_card'])
        state_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        self.mic_status_label = tk.Label(state_frame,
                                        text="🔴 МИКРОФОН: ОТКЛЮЧЕН",
                                        font=MatrixStyles.FONTS['normal'],
                                        fg=MatrixStyles.COLORS['error'],
                                        bg=MatrixStyles.COLORS['bg_card'])
        self.mic_status_label.pack(side=tk.LEFT)
        
        self.activation_status_label = tk.Label(state_frame,
                                               text="🔴 СИСТЕМА: НЕ АКТИВИРОВАНА",
                                               font=MatrixStyles.FONTS['normal'],
                                               fg=MatrixStyles.COLORS['error'],
                                               bg=MatrixStyles.COLORS['bg_card'])
        self.activation_status_label.pack(side=tk.RIGHT)
        
        control_frame = MatrixStyles.create_card(self.tab_voice)
        control_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        buttons_grid = tk.Frame(control_frame, bg=MatrixStyles.COLORS['bg_card'])
        buttons_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        button_defs = [
            ("▶ АКТИВИРОВАТЬ СИСТЕМУ", self.activate_system, MatrixStyles.COLORS['success']),
            ("⏹ ДЕАКТИВИРОВАТЬ", self.deactivate_system, MatrixStyles.COLORS['error']),
            ("🎤 НАЧАТЬ ПРОСЛУШИВАНИЕ", self.start_listening, MatrixStyles.COLORS['button_bg']),
            ("⏹ ОСТАНОВИТЬ ПРОСЛУШИВАНИЕ", self.stop_listening, MatrixStyles.COLORS['button_bg'])
        ]
        
        for i, (text, command, color) in enumerate(button_defs):
            row = i // 2
            col = i % 2
            
            if col == 0:
                row_frame = tk.Frame(buttons_grid, bg=MatrixStyles.COLORS['bg_card'])
                row_frame.pack(fill=tk.X, pady=5)
            
            btn = MatrixStyles.create_button(row_frame, text, command, bg=color, pady=12)
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10) if col == 0 else (0, 0))
    
    def create_commands_tab(self):
        main_frame = tk.Frame(self.tab_commands, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="📋 СПИСОК КОМАНД",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        # Создаем Treeview для отображения команд
        tree_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('command', 'action', 'params')
        self.commands_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        self.commands_tree.heading('command', text='КОМАНДА')
        self.commands_tree.heading('action', text='ДЕЙСТВИЕ')
        self.commands_tree.heading('params', text='ПАРАМЕТРЫ')
        
        self.commands_tree.column('command', width=250)
        self.commands_tree.column('action', width=150)
        self.commands_tree.column('params', width=400)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.commands_tree.yview)
        self.commands_tree.configure(yscroll=scrollbar.set)
        
        self.commands_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Заполняем дерево командами
        self.refresh_commands_tree()
        
        # Кнопки управления
        button_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        MatrixStyles.create_button(button_frame, "🔄 Обновить", 
                                 self.refresh_commands_tree,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(button_frame, "✏️ Редактировать", 
                                 self.edit_commands_file,
                                 bg=MatrixStyles.COLORS['secondary']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(button_frame, "❌ Удалить выбранную", 
                                 self.delete_selected_command,
                                 bg=MatrixStyles.COLORS['error']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(button_frame, "🔨 Конструктор", 
                                 self.open_command_builder,
                                 bg=MatrixStyles.COLORS['primary']).pack(side=tk.LEFT)
    
    def create_control_tab(self):
        main_frame = tk.Frame(self.tab_control, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="🎮 УПРАВЛЕНИЕ СИСТЕМОЙ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        grid_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        control_buttons = [
            ("🔊 ГРОМЧЕ", "громче"),
            ("🔈 ТИШЕ", "тише"),
            ("🎭 СМЕНИТЬ ГОЛОС", "смени голос"),
            ("🇷🇺 РУССКИЙ ЯЗЫК", "русский язык"),
            ("🇬🇧 АНГЛИЙСКИЙ ЯЗЫК", "английский язык"),
            ("📷 СКРИНШОТ", "сделай скриншот"),
            ("🖱️ КЛИК", "кликни мышью"),
            ("🖱️ ДВОЙНОЙ КЛИК", "двойной клик"),
            ("🖱️ ПРАВЫЙ КЛИК", "правый клик"),
            ("⌨️ ПЕЧАТАТЬ ТЕКСТ", lambda: self.ask_and_type()),
            ("⬇ СВЕРНУТЬ ОКНО", "сверни окно"),
            ("⬆ РАЗВЕРНУТЬ ОКНО", "разверни окно"),
            ("❌ ЗАКРЫТЬ ОКНО", "закрой окно"),
            ("🔄 ПЕРЕКЛЮЧИТЬ ОКНО", "переключи окно"),
            ("➡️ МЫШЬ ВПРАВО", "двигай мышь вправо"),
            ("⬅️ МЫШЬ ВЛЕВО", "двигай мышь влево"),
            ("⏹ ОСТАНОВИТЬ МЫШЬ", "останови мышь"),
            ("⏰ ВРЕМЯ", "время"),
            ("📅 ДАТА", "дата"),
            ("🌐 ОТКРЫТЬ БРАУЗЕР", "открой браузер"),
            ("▶️ ЗАПУСТИТЬ КАЛЬКУЛЯТОР", "запусти калькулятор"),
            ("📝 ЗАПУСТИТЬ БЛОКНОТ", "запусти блокнот")
        ]
        
        for i in range(0, len(control_buttons), 3):
            row_frame = tk.Frame(grid_frame, bg=MatrixStyles.COLORS['bg_dark'])
            row_frame.pack(fill=tk.X, pady=3)
            
            for j in range(3):
                idx = i + j
                if idx < len(control_buttons):
                    text, command = control_buttons[idx]
                    if callable(command):
                        btn = tk.Button(row_frame, text=text,
                                      command=command,
                                      bg=MatrixStyles.COLORS['button_bg'],
                                      fg=MatrixStyles.COLORS['text'],
                                      font=MatrixStyles.FONTS['small'],
                                      padx=10,
                                      pady=8,
                                      relief='flat',
                                      bd=0)
                    else:
                        btn = tk.Button(row_frame, text=text,
                                      command=lambda cmd=command: self.quick_command(cmd),
                                      bg=MatrixStyles.COLORS['button_bg'],
                                      fg=MatrixStyles.COLORS['text'],
                                      font=MatrixStyles.FONTS['small'],
                                      padx=10,
                                      pady=8,
                                      relief='flat',
                                      bd=0)
                    btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
                    
                    def on_enter(e, b=btn):
                        b.config(bg=MatrixStyles.COLORS['button_hover'])
                    
                    def on_leave(e, b=btn):
                        b.config(bg=MatrixStyles.COLORS['button_bg'])
                    
                    btn.bind("<Enter>", on_enter)
                    btn.bind("<Leave>", on_leave)
        
        test_frame = MatrixStyles.create_card(main_frame)
        test_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(test_frame, text="🧪 ТЕСТ КОМАНДЫ",
                font=MatrixStyles.FONTS['small'],
                fg=MatrixStyles.COLORS['text_secondary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack(anchor='w')
        
        input_frame = tk.Frame(test_frame, bg=MatrixStyles.COLORS['bg_card'])
        input_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.test_entry = tk.Entry(input_frame,
                                  bg=MatrixStyles.COLORS['bg_input'],
                                  fg=MatrixStyles.COLORS['text'],
                                  font=MatrixStyles.FONTS['normal'],
                                  width=40,
                                  insertbackground=MatrixStyles.COLORS['primary'])
        self.test_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.test_entry.insert(0, "джарвис")
        self.test_entry.bind('<Return>', lambda e: self.test_command())
        
        tk.Button(input_frame, text="▶ ИСПОЛНИТЬ",
                 command=self.test_command,
                 bg=MatrixStyles.COLORS['button_bg'],
                 fg=MatrixStyles.COLORS['text'],
                 padx=15,
                 pady=5).pack(side=tk.LEFT)
    
    def create_status_tab(self):
        main_frame = tk.Frame(self.tab_status, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="📊 СТАТУС СИСТЕМЫ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        cards_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        cards_frame.pack(fill=tk.BOTH, expand=True)
        
        module_card = MatrixStyles.create_card(cards_frame)
        module_card.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(module_card, text="📦 МОДУЛИ СИСТЕМЫ",
                font=MatrixStyles.FONTS['small'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack(anchor='w')
        
        module_frame = tk.Frame(module_card, bg=MatrixStyles.COLORS['bg_card'])
        module_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        modules = [
            ("🎤 Распознавание речи", self.assistant.can_listen()),
            ("🔊 Синтез речи", deps.get('pyttsx3', False)),
            ("🖱️ Управление мышью", deps.get('pyautogui', False)),
            ("🎵 Воспроизведение звука", deps.get('pygame', False))
        ]
        
        for name, status in modules:
            frame = tk.Frame(module_frame, bg=MatrixStyles.COLORS['bg_card'])
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(frame, text=name,
                    fg=MatrixStyles.COLORS['text'],
                    bg=MatrixStyles.COLORS['bg_card'],
                    font=MatrixStyles.FONTS['small']).pack(side=tk.LEFT)
            
            status_text = "✅" if status else "❌"
            status_color = MatrixStyles.COLORS['success'] if status else MatrixStyles.COLORS['error']
            
            tk.Label(frame, text=status_text,
                    fg=status_color,
                    bg=MatrixStyles.COLORS['bg_card'],
                    font=MatrixStyles.FONTS['small']).pack(side=tk.RIGHT)
        
        voice_card = MatrixStyles.create_card(cards_frame)
        voice_card.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(voice_card, text="🎭 ГОЛОСОВЫЕ НАСТРОЙКИ",
                font=MatrixStyles.FONTS['small'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack(anchor='w')
        
        voice_frame = tk.Frame(voice_card, bg=MatrixStyles.COLORS['bg_card'])
        voice_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        tk.Label(voice_frame, text=f"Текущий голос: {self.assistant.current_voice_name}",
                fg=MatrixStyles.COLORS['text'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['normal']).pack(anchor='w', pady=2)
        
        tk.Label(voice_frame, text=f"Язык: {self.assistant.current_language}",
                fg=MatrixStyles.COLORS['text_secondary'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=2)
        
        tk.Label(voice_frame, text=f"Режим TTS: {self.assistant.tts_mode}",
                fg=MatrixStyles.COLORS['text_secondary'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=2)
        
        MatrixStyles.create_button(voice_frame, "🎭 СМЕНИТЬ ГОЛОС",
                                 self.open_voice_window,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(pady=(10, 0))
    
    def create_statusbar(self, parent):
        statusbar = tk.Frame(parent, bg=MatrixStyles.COLORS['bg_darker'], height=30)
        statusbar.pack(fill=tk.X, side=tk.BOTTOM)
        statusbar.pack_propagate(False)
        
        hotkeys_frame = tk.Frame(statusbar, bg=MatrixStyles.COLORS['bg_darker'])
        hotkeys_frame.pack(side=tk.LEFT, padx=20)
        
        hotkeys = [
            ("Ctrl+J", "Начать слушать"),
            ("Ctrl+K", "Остановить"),
            ("Ctrl+V", "Голос"),
            ("Ctrl+B", "Конструктор"),
            ("Ctrl+E", "Редактор"),
            ("Ctrl+H", "Помощь")
        ]
        
        for key, desc in hotkeys:
            tk.Label(hotkeys_frame, text=f"{key}: {desc}",
                    fg=MatrixStyles.COLORS['text_secondary'],
                    bg=MatrixStyles.COLORS['bg_darker'],
                    font=MatrixStyles.FONTS['small']).pack(side=tk.LEFT, padx=(0, 10))
        
        self.system_status_label = tk.Label(statusbar,
                                          text="⚡ СИСТЕМА ГОТОВА",
                                          fg=MatrixStyles.COLORS['success'],
                                          bg=MatrixStyles.COLORS['bg_darker'],
                                          font=MatrixStyles.FONTS['small'])
        self.system_status_label.pack(side=tk.RIGHT, padx=20)
    
    def log_message(self, message, sender="JARVIS", color='jarvis'):
        try:
            timestamp = datetime.datetime.now().strftime("%H:%M:%S")
            sender_icon = {
                "SYSTEM": "⚙",
                "ВЫ": "🎤",
                "JARVIS": "🤖"
            }.get(sender, "📝")
            
            formatted_message = f"[{timestamp}] {sender_icon} {sender}: {message}\n"
            
            self.console_text.insert(tk.END, formatted_message)
            self.console_text.tag_add(color, f"end-{len(formatted_message)}c", "end")
            self.console_text.see(tk.END)
            
            lines = int(self.console_text.index('end-1c').split('.')[0])
            if lines > 200:
                self.console_text.delete(1.0, f"{lines-100}.0")
        except:
            pass
    
    def clear_console(self):
        self.console_text.delete(1.0, tk.END)
        self.log_message("Консоль очищена", sender="SYSTEM", color='system')
    
    def check_queue(self):
        try:
            while True:
                message = self.message_queue.get_nowait()
                if message['type'] == 'log':
                    self.log_message(message['message'], 
                                   message.get('sender', 'JARVIS'),
                                   message.get('color', 'jarvis'))
                elif message['type'] == 'status':
                    self.system_status_label.config(text=f"⚡ {message['message']}")
                elif message['type'] == 'activation':
                    if message['activated']:
                        self.activation_status_label.config(
                            text="🟢 СИСТЕМА: АКТИВИРОВАНА",
                            fg=MatrixStyles.COLORS['success'])
                    else:
                        self.activation_status_label.config(
                            text="🔴 СИСТЕМА: НЕ АКТИВИРОВАНА",
                            fg=MatrixStyles.COLORS['error'])
                elif message['type'] == 'mic_status':
                    if message['listening']:
                        self.mic_status_label.config(
                            text="🟢 МИКРОФОН: АКТИВЕН",
                            fg=MatrixStyles.COLORS['success'])
                    else:
                        self.mic_status_label.config(
                            text="🔴 МИКРОФОН: ОТКЛЮЧЕН",
                            fg=MatrixStyles.COLORS['error'])
                elif message['type'] == 'open_voice_window':
                    self.open_voice_window()
                elif message['type'] == 'open_command_builder':
                    self.open_command_builder()
                elif message['type'] == 'edit_commands':
                    self.edit_commands_file()
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)
    
    def after_init(self):
        self.log_message("J.A.R.V.I.S. v4.0 загружен", sender="SYSTEM", color='system')
        self.log_message(f"Загружено {len(self.assistant.commands)} команд", sender="SYSTEM", color='system')
        self.log_message(f"Текущий голос: {self.assistant.current_voice_name}", sender="SYSTEM", color='system')
        self.log_message("Скажите 'Джарвис' для активации", sender="SYSTEM", color='system')
        
        if not self.assistant.can_listen():
            self.log_message("ВНИМАНИЕ: Распознавание речи недоступно", 
                           sender="SYSTEM", color='error')
        
        # Тест голоса при запуске
        self.assistant.speak("Система J.A.R.V.I.S. загружена. Скажите 'Джарвис' для активации.")
    
    def activate_system(self):
        self.assistant.is_activated = True
        self.message_queue.put({'type': 'activation', 'activated': True})
        self.log_message("Система активирована", sender="SYSTEM", color='system')
        self.assistant.speak("Система активирована. Чем могу помочь?")
    
    def deactivate_system(self):
        self.assistant.is_activated = False
        self.message_queue.put({'type': 'activation', 'activated': False})
        self.log_message("Система деактивирована", sender="SYSTEM", color='system')
        self.assistant.speak("Система деактивирована.")
    
    def start_listening(self):
        if not self.assistant.can_listen():
            self.log_message("Микрофон недоступен", sender="SYSTEM", color='error')
            messagebox.showerror("Ошибка", "Микрофон недоступен. Проверьте подключение.")
            return
        
        if not self.assistant.is_listening:
            self.assistant.is_listening = True
            self.message_queue.put({'type': 'mic_status', 'listening': True})
            self.log_message("Прослушивание микрофона активировано", sender="SYSTEM", color='system')
            self.assistant.speak("Включено прослушивание. Скажите 'Джарвис'.")
            
            thread = threading.Thread(target=self.listen_loop)
            thread.daemon = True
            thread.start()
    
    def stop_listening(self):
        self.assistant.is_listening = False
        self.assistant.is_activated = False
        self.assistant.mouse_moving = False
        self.message_queue.put({'type': 'mic_status', 'listening': False})
        self.message_queue.put({'type': 'activation', 'activated': False})
        self.log_message("Прослушивание микрофона остановлено", sender="SYSTEM", color='system')
        self.assistant.speak("Прослушивание отключено.")
    
    def listen_loop(self):
        """Улучшенный цикл прослушивания с обработкой молчания"""
        try:
            with self.assistant.microphone as source:
                self.assistant.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                while self.assistant.is_listening:
                    try:
                        audio = self.assistant.recognizer.listen(
                            source, 
                            timeout=2, 
                            phrase_time_limit=4
                        )
                        
                        text = self.assistant.recognizer.recognize_google(
                            audio, 
                            language="ru-RU"
                        )
                        
                        self.message_queue.put({
                            'type': 'log',
                            'message': text,
                            'sender': 'ВЫ',
                            'color': 'user'
                        })
                        
                        if not self.assistant.is_activated:
                            if self.assistant.check_activation(text.lower()):
                                self.assistant.is_activated = True
                                self.message_queue.put({'type': 'activation', 'activated': True})
                                self.message_queue.put({
                                    'type': 'log',
                                    'message': f"Активирован: {text}",
                                    'sender': 'SYSTEM',
                                    'color': 'activation'
                                })
                                self.assistant.speak("Да, сэр? Чем могу помочь?")
                                continue
                            else:
                                continue
                        
                        response = self.assistant.process_command(text)
                        self.message_queue.put({
                            'type': 'log',
                            'message': response,
                            'sender': 'JARVIS',
                            'color': 'jarvis'
                        })
                        
                    except sr.WaitTimeoutError:
                        # Таймаут - нет речи, продолжаем слушать
                        continue
                    except sr.UnknownValueError:
                        # Не распознана речь, продолжаем слушать
                        continue
                    except Exception as e:
                        if "timeout" not in str(e).lower():
                            self.message_queue.put({
                                'type': 'log',
                                'message': f"Ошибка: {e}",
                                'sender': 'SYSTEM',
                                'color': 'error'
                            })
                        
        except Exception as e:
            self.message_queue.put({
                'type': 'log',
                'message': f"Ошибка микрофона: {e}",
                'sender': 'SYSTEM',
                'color': 'error'
            })
            self.assistant.is_listening = False
            self.message_queue.put({'type': 'mic_status', 'listening': False})
    
    def test_command(self):
        command = self.test_entry.get()
        if command:
            self.test_entry.delete(0, tk.END)
            self.log_message(command, sender="ВЫ", color='user')
            response = self.assistant.process_command(command)
            self.log_message(response, sender="JARVIS", color='jarvis')
    
    def quick_command(self, command):
        self.log_message(command, sender="ВЫ", color='user')
        response = self.assistant.process_command(command)
        self.log_message(response, sender="JARVIS", color='jarvis')
    
    def test_voice(self):
        self.assistant.speak("Тест голосового модуля. Система функционирует нормально.")
        self.log_message("Тест голоса выполнен", sender="SYSTEM", color='system')
    
    def test_audio(self):
        """Тест звуковой системы"""
        try:
            # Простой звуковой тест
            self.assistant.speak("Тест звуковой системы. Один, два, три. Тест завершен.")
            self.log_message("Тест звука выполнен", sender="SYSTEM", color='system')
        except Exception as e:
            self.log_message(f"Ошибка теста звука: {e}", sender="SYSTEM", color='error')
    
    def test_microphone(self):
        if not self.assistant.can_listen():
            self.log_message("Микрофон недоступен для тестирования", sender="SYSTEM", color='error')
            return
        
        self.log_message("Тестирование микрофона...", sender="SYSTEM", color='system')
        self.assistant.speak("Тестирование микрофона. Скажите что-нибудь.")
        
        def test_record():
            try:
                with self.assistant.microphone as source:
                    audio = self.assistant.recognizer.listen(source, timeout=3, phrase_time_limit=3)
                    text = self.assistant.recognizer.recognize_google(audio, language="ru-RU")
                    self.log_message(f"Распознано: {text}", sender="SYSTEM", color='system')
                    self.assistant.speak(f"Распознано: {text}. Микрофон работает нормально.")
            except sr.WaitTimeoutError:
                self.log_message("Таймаут: не удалось записать звук", sender="SYSTEM", color='error')
                self.assistant.speak("Не удалось записать звук. Проверьте микрофон.")
            except sr.UnknownValueError:
                self.log_message("Не распознана речь", sender="SYSTEM", color='warning')
                self.assistant.speak("Речь не распознана. Попробуйте говорить четче.")
            except Exception as e:
                self.log_message(f"Ошибка теста микрофона: {e}", sender="SYSTEM", color='error')
                self.assistant.speak("Ошибка тестирования микрофона.")
        
        threading.Thread(target=test_record, daemon=True).start()
    
    def open_voice_window(self):
        VoiceSelectionWindow(self)
    
    def open_command_builder(self):
        CommandBuilderWindow(self)
    
    def edit_commands_file(self):
        """Открыть файл команд для редактирования"""
        try:
            if os.path.exists('commands.json'):
                # Используем стандартный текстовый редактор
                if platform.system() == "Windows":
                    os.startfile('commands.json')
                else:
                    subprocess.Popen(['xdg-open', 'commands.json'])
                self.log_message("Файл команд открыт для редактирования", sender="SYSTEM", color='system')
            else:
                messagebox.showinfo("Информация", "Файл commands.json не найден. Создан новый.")
                self.assistant.create_default_commands()
                if platform.system() == "Windows":
                    os.startfile('commands.json')
                else:
                    subprocess.Popen(['xdg-open', 'commands.json'])
        except Exception as e:
            self.log_message(f"Ошибка открытия файла: {e}", sender="SYSTEM", color='error')
            messagebox.showerror("Ошибка", f"Не удалось открыть файл: {e}")
    
    def refresh_status(self):
        self.log_message("Обновление статуса системы...", sender="SYSTEM", color='system')
        
        mic_available = self.assistant.can_listen()
        if mic_available:
            self.mic_status_label.config(
                text="🟢 МИКРОФОН: ГОТОВ",
                fg=MatrixStyles.COLORS['success'])
        else:
            self.mic_status_label.config(
                text="🔴 МИКРОФОН: НЕДОСТУПЕН",
                fg=MatrixStyles.COLORS['error'])
        
        self.log_message("Статус системы обновлен", sender="SYSTEM", color='system')
    
    def refresh_commands_tree(self):
        """Обновление дерева команд"""
        for item in self.commands_tree.get_children():
            self.commands_tree.delete(item)
        
        for command, data in self.assistant.commands.items():
            self.commands_tree.insert('', tk.END, values=(
                command, 
                data.get('action', ''), 
                data.get('params', '')[:50] + '...' if len(data.get('params', '')) > 50 else data.get('params', '')
            ))
    
    def delete_selected_command(self):
        """Удаление выбранной команды"""
        selection = self.commands_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите команду для удаления")
            return
        
        for item in selection:
            values = self.commands_tree.item(item, 'values')
            if values:
                command = values[0]
                if messagebox.askyesno("Подтверждение", f"Удалить команду '{command}'?"):
                    result = self.assistant.remove_command(command)
                    self.log_message(result, sender="SYSTEM", color='system')
        
        self.refresh_commands_tree()
    
    def save_settings(self):
        """Сохранение настроек"""
        self.log_message("Сохранение настроек...", sender="SYSTEM", color='system')
        # Здесь можно добавить сохранение настроек
        self.log_message("Настройки сохранены", sender="SYSTEM", color='system')
    
    def ask_and_type(self):
        """Запрос текста для печати"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Введите текст для печати")
        dialog.geometry("400x150")
        dialog.configure(bg=MatrixStyles.COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Введите текст для печати:",
                fg=MatrixStyles.COLORS['text'],
                bg=MatrixStyles.COLORS['bg_dark'],
                font=MatrixStyles.FONTS['normal']).pack(pady=10)
        
        text_entry = tk.Entry(dialog,
                            bg=MatrixStyles.COLORS['bg_input'],
                            fg=MatrixStyles.COLORS['text'],
                            font=MatrixStyles.FONTS['normal'],
                            width=40)
        text_entry.pack(pady=5)
        text_entry.focus_set()
        
        def type_text():
            text = text_entry.get()
            if text:
                self.quick_command(f"напечатай {text}")
            dialog.destroy()
        
        text_entry.bind('<Return>', lambda e: type_text())
        
        tk.Button(dialog, text="Напечатать",
                 command=type_text,
                 bg=MatrixStyles.COLORS['button_bg'],
                 fg=MatrixStyles.COLORS['text'],
                 padx=20,
                 pady=5).pack(pady=10)
    
    def show_home(self):
        self.notebook.select(0)
    
    def show_voice(self):
        self.notebook.select(1)
    
    def show_commands(self):
        self.notebook.select(2)
    
    def show_control(self):
        self.notebook.select(3)
    
    def show_status(self):
        self.notebook.select(4)
    
    def show_help(self):
        help_text = """
        🎮 J.A.R.V.I.S. v4.0 - Справка
        
        📋 ОСНОВНЫЕ КОМАНДЫ:
        • "Джарвис" - Активация системы
        • "Время" - Текущее время
        • "Дата" - Текущая дата
        • "Список команд" - Все доступные команды
        
        🎭 УПРАВЛЕНИЕ ГОЛОСОМ:
        • "Смени голос" - Открыть выбор голоса
        • "Голос Ирина" - Установить голос Ирина
        • "Голос Павел" - Установить голос Павел
        • "Голос Давид" - Установить английский голос David
        • "Голос Зира" - Установить английский голос Zira
        • "Русский язык" - Переключить на русский
        • "Английский язык" - Переключить на английский
        
        🌐 ОТКРЫТИЕ САЙТОВ:
        • "Открой яндекс" - Яндекс
        • "Открой браузер" - Google
        • "Открой гитхаб" - GitHub
        • "Открой youtube" - YouTube
        • "Открой [название]" - Открыть любой сайт
        
        🖥️ ЗАПУСК ПРОГРАММ:
        • "Запусти калькулятор" - Калькулятор
        • "Запусти блокнот" - Блокнот
        • "Запусти проводник" - Проводник
        • "Запусти [название]" - Запустить любую программу
        
        🖱️ УПРАВЛЕНИЕ МЫШЬЮ:
        • "Двигай мышь вправо/влево/вверх/вниз"
        • "Останови мышь" - Остановить движение
        • "Кликни мышью" - Левая кнопка мыши
        • "Двойной клик" - Двойной клик
        • "Правый клик" - Правый клик
        
        ⌨️ ПЕЧАТЬ ТЕКСТА:
        • "Напечатай [текст]" - Напечатать текст
        
        🔨 КОНСТРУКТОР КОМАНД:
        • "Создай команду" - Открыть конструктор
        • Можно создавать собственные команды
        
        🎯 ГОРЯЧИЕ КЛАВИШИ:
        • Ctrl+J - Начать слушать
        • Ctrl+K - Остановить прослушивание
        • Ctrl+V - Открыть выбор голоса
        • Ctrl+B - Открыть конструктор команд
        • Ctrl+E - Редактор команд
        • Ctrl+H - Показать справку
        """
        messagebox.showinfo("Справка J.A.R.V.I.S.", help_text)
    
    def on_closing(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.stop_listening()
            self.root.quit()
    
    def test_voice_in_gui(self):
        """Тест голоса непосредственно из GUI"""
        print("🔊 Тестирую голос из GUI...")
        
        # Тест 1: Просто через ассистента
        self.assistant.speak("Тест голоса из интерфейса. Раз, два, три.")
        
        # Тест 2: Прямой вызов pyttsx3
        import pyttsx3
        try:
            print("Создаю новый движок для теста...")
            engine = pyttsx3.init()
            
            voices = engine.getProperty('voices')
            print(f"Доступные голоса: {len(voices)}")
            
            for voice in voices:
                if 'russian' in str(voice.languages).lower():
                    engine.setProperty('voice', voice.id)
                    print(f"Использую голос: {voice.name}")
                    break
            
            engine.setProperty('rate', 180)
            engine.setProperty('volume', 1.0)
            
            print("Говорю тестовую фразу...")
            engine.say("Прямой тест голосового движка из интерфейса")
            engine.runAndWait()
            engine.stop()
            print("Тест завершен!")
            
        except Exception as e:
            print(f"Ошибка теста: {e}")

# ========== ОКНО ВЫБОРА ГОЛОСА ==========
class VoiceSelectionWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent.root)
        self.window.title("🎭 Выбор голоса")
        self.window.geometry("600x500")
        self.window.configure(bg=MatrixStyles.COLORS['bg_dark'])
        self.window.resizable(False, False)
        
        self.window.transient(parent.root)
        self.window.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = tk.Frame(self.window, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="🎭 ВЫБОР ГОЛОСА ДЖАРВИСА",
                font=MatrixStyles.FONTS['heading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        current_frame = MatrixStyles.create_card(main_frame)
        current_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(current_frame,
                text=f"ТЕКУЩИЙ: {self.parent.assistant.current_voice_name}",
                font=MatrixStyles.FONTS['normal'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack()
        
        list_frame = MatrixStyles.create_card(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        listbox_frame = tk.Frame(list_frame, bg=MatrixStyles.COLORS['bg_card'])
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        voices_listbox = tk.Listbox(listbox_frame,
                                   bg=MatrixStyles.COLORS['bg_input'],
                                   fg=MatrixStyles.COLORS['text'],
                                   font=MatrixStyles.FONTS['normal'],
                                   selectbackground=MatrixStyles.COLORS['button_hover'],
                                   selectforeground=MatrixStyles.COLORS['text'],
                                   relief='flat')
        
        scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL)
        voices_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=voices_listbox.yview)
        
        voices_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        all_voices = []
        for lang_category, voices in VOICES.items():
            for voice_name in voices.keys():
                display_name = f"{voice_name} ({lang_category})"
                all_voices.append((display_name, voice_name))
        
        for display_name, voice in all_voices:
            voices_listbox.insert(tk.END, display_name)
        
        buttons_frame = tk.Frame(list_frame, bg=MatrixStyles.COLORS['bg_card'])
        buttons_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        def test_selected():
            selection = voices_listbox.curselection()
            if selection:
                display_name = voices_listbox.get(selection[0])
                voice_name = all_voices[selection[0]][1]
                self.test_voice(voice_name)
        
        def select_voice():
            selection = voices_listbox.curselection()
            if selection:
                display_name = voices_listbox.get(selection[0])
                voice_name = all_voices[selection[0]][1]
                self.select_voice(voice_name)
        
        MatrixStyles.create_button(buttons_frame, "🎧 ТЕСТ", test_selected,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(buttons_frame, "✅ ВЫБРАТЬ", select_voice,
                                 bg=MatrixStyles.COLORS['success']).pack(side=tk.LEFT)
        
        control_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        control_frame.pack(fill=tk.X)
        
        MatrixStyles.create_button(control_frame, "🎧 ТЕСТ ТЕКУЩЕГО",
                                 self.test_current_voice,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT)
        
        MatrixStyles.create_button(control_frame, "✕ ЗАКРЫТЬ",
                                 self.window.destroy,
                                 bg=MatrixStyles.COLORS['error']).pack(side=tk.RIGHT)
    
    def test_voice(self, voice_name):
        current_voice = self.parent.assistant.current_voice_name
        current_id = self.parent.assistant.current_voice_id
        
        if self.parent.assistant.set_voice_by_name(voice_name):
            self.parent.assistant.speak(f"Тестирую голос {voice_name}. Всё работает отлично.")
            
            if current_id:
                self.parent.assistant.pyttsx3_engine.setProperty('voice', current_id)
                self.parent.assistant.current_voice_name = current_voice
                self.parent.assistant.current_voice_id = current_id
    
    def select_voice(self, voice_name):
        result = self.parent.assistant.change_voice(voice_name)
        self.parent.log_message(result, sender="SYSTEM", color='system')
        self.window.destroy()
    
    def test_current_voice(self):
        self.parent.assistant.speak(f"Тест текущего голоса {self.parent.assistant.current_voice_name}. Всё работает отлично.")

# ========== КОНСТРУКТОР КОМАНД ==========
class CommandBuilderWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent.root)
        self.window.title("🔨 Конструктор команд")
        self.window.geometry("700x500")
        self.window.configure(bg=MatrixStyles.COLORS['bg_dark'])
        self.window.resizable(False, False)
        
        self.window.transient(parent.root)
        self.window.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = tk.Frame(self.window, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="🔨 КОНСТРУКТОР КОМАНД",
                font=MatrixStyles.FONTS['heading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        # Форма создания команды
        form_frame = MatrixStyles.create_card(main_frame)
        form_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="Создать новую команду",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack(anchor='w')
        
        content_frame = tk.Frame(form_frame, bg=MatrixStyles.COLORS['bg_card'])
        content_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Поле для команды
        tk.Label(content_frame, text="Команда (что говорить):",
                fg=MatrixStyles.COLORS['text'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=(5, 0))
        
        self.command_entry = tk.Entry(content_frame,
                                    bg=MatrixStyles.COLORS['bg_input'],
                                    fg=MatrixStyles.COLORS['text'],
                                    font=MatrixStyles.FONTS['normal'],
                                    width=50)
        self.command_entry.pack(fill=tk.X, pady=2)
        self.command_entry.insert(0, "открой обсидиан")
        
        # Выбор действия
        tk.Label(content_frame, text="Действие:",
                fg=MatrixStyles.COLORS['text'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=(10, 0))
        
        self.action_var = tk.StringVar(value="run_program")
        action_frame = tk.Frame(content_frame, bg=MatrixStyles.COLORS['bg_card'])
        action_frame.pack(fill=tk.X, pady=2)
        
        actions = [
            ("say", "Произнести текст"),
            ("open_url", "Открыть сайт"),
            ("run_program", "Запустить программу"),
            ("time", "Сказать время"),
            ("date", "Сказать дату"),
            ("volume_up", "Громче"),
            ("volume_down", "Тише"),
            ("minimize_window", "Свернуть окно"),
            ("maximize_window", "Развернуть окно"),
            ("mouse_click", "Клик мышью"),
            ("take_screenshot", "Скриншот")
        ]
        
        for i, (action, desc) in enumerate(actions):
            rb = tk.Radiobutton(action_frame, text=desc,
                              variable=self.action_var, value=action,
                              fg=MatrixStyles.COLORS['text'],
                              bg=MatrixStyles.COLORS['bg_card'],
                              font=MatrixStyles.FONTS['small'],
                              selectcolor=MatrixStyles.COLORS['bg_input'])
            rb.pack(side=tk.LEFT, padx=(0, 10))
        
        # Параметры
        tk.Label(content_frame, text="Параметры (для say, open_url, run_program):",
                fg=MatrixStyles.COLORS['text'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=(10, 0))
        
        self.params_entry = tk.Entry(content_frame,
                                   bg=MatrixStyles.COLORS['bg_input'],
                                   fg=MatrixStyles.COLORS['text'],
                                   font=MatrixStyles.FONTS['normal'],
                                   width=50)
        self.params_entry.pack(fill=tk.X, pady=2)
        self.params_entry.insert(0, "obsidian.exe")
        
        # Примеры
        tk.Label(content_frame, text="Примеры:",
                fg=MatrixStyles.COLORS['text_secondary'],
                bg=MatrixStyles.COLORS['bg_card'],
                font=MatrixStyles.FONTS['small']).pack(anchor='w', pady=(10, 0))
        
        examples = [
            "Команда: 'открой яндекс', Действие: open_url, Параметры: https://yandex.ru",
            "Команда: 'запусти фотошоп', Действие: run_program, Параметры: photoshop.exe",
            "Команда: 'приветствие', Действие: say, Параметры: Добро пожаловать, сэр!"
        ]
        
        for example in examples:
            tk.Label(content_frame, text=f"• {example}",
                    fg=MatrixStyles.COLORS['text_muted'],
                    bg=MatrixStyles.COLORS['bg_card'],
                    font=MatrixStyles.FONTS['small'],
                    justify=tk.LEFT).pack(anchor='w', pady=1)
        
        # Кнопки
        button_frame = tk.Frame(form_frame, bg=MatrixStyles.COLORS['bg_card'])
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        MatrixStyles.create_button(button_frame, "➕ ДОБАВИТЬ КОМАНДУ",
                                 self.add_command,
                                 bg=MatrixStyles.COLORS['success']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(button_frame, "🔄 СБРОС",
                                 self.reset_form,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT)
        
        # Список существующих команд
        list_frame = MatrixStyles.create_card(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(list_frame, text="СУЩЕСТВУЮЩИЕ КОМАНДЫ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack(anchor='w')
        
        listbox_frame = tk.Frame(list_frame, bg=MatrixStyles.COLORS['bg_card'])
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.commands_listbox = tk.Listbox(listbox_frame,
                                         bg=MatrixStyles.COLORS['bg_input'],
                                         fg=MatrixStyles.COLORS['text'],
                                         font=MatrixStyles.FONTS['normal'],
                                         selectbackground=MatrixStyles.COLORS['button_hover'],
                                         selectforeground=MatrixStyles.COLORS['text'],
                                         relief='flat')
        
        scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL)
        self.commands_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.commands_listbox.yview)
        
        self.commands_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_commands_list()
        
        # Кнопки управления списком
        list_buttons_frame = tk.Frame(list_frame, bg=MatrixStyles.COLORS['bg_card'])
        list_buttons_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        MatrixStyles.create_button(list_buttons_frame, "🗑️ УДАЛИТЬ ВЫБРАННУЮ",
                                 self.delete_selected_command,
                                 bg=MatrixStyles.COLORS['error']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(list_buttons_frame, "✕ ЗАКРЫТЬ",
                                 self.window.destroy,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.RIGHT)
    
    def add_command(self):
        """Добавление новой команды"""
        command = self.command_entry.get().strip().lower()
        action = self.action_var.get()
        params = self.params_entry.get().strip()
        
        if not command:
            messagebox.showwarning("Ошибка", "Введите команду")
            return
        
        if action in ["say", "open_url", "run_program"] and not params:
            messagebox.showwarning("Ошибка", "Введите параметры для выбранного действия")
            return
        
        # Добавляем команду
        result = self.parent.assistant.add_command(command, action, params)
        self.parent.log_message(result, sender="SYSTEM", color='system')
        
        # Обновляем списки
        self.refresh_commands_list()
        if hasattr(self.parent, 'refresh_commands_tree'):
            self.parent.refresh_commands_tree()
        
        # Очищаем форму
        self.reset_form()
        
        messagebox.showinfo("Успех", f"Команда '{command}' добавлена!")
    
    def reset_form(self):
        """Сброс формы"""
        self.command_entry.delete(0, tk.END)
        self.command_entry.insert(0, "открой ")
        self.action_var.set("run_program")
        self.params_entry.delete(0, tk.END)
        self.params_entry.insert(0, "")
    
    def refresh_commands_list(self):
        """Обновление списка команд"""
        self.commands_listbox.delete(0, tk.END)
        
        for command, data in self.parent.assistant.commands.items():
            display_text = f"{command} -> {data['action']}: {data['params'][:30]}..."
            self.commands_listbox.insert(tk.END, display_text)
    
    def delete_selected_command(self):
        """Удаление выбранной команды"""
        selection = self.commands_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите команду для удаления")
            return
        
        index = selection[0]
        command_text = self.commands_listbox.get(index)
        command = command_text.split(" -> ")[0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить команду '{command}'?"):
            result = self.parent.assistant.remove_command(command)
            self.parent.log_message(result, sender="SYSTEM", color='system')
            self.refresh_commands_list()
            if hasattr(self.parent, 'refresh_commands_tree'):
                self.parent.refresh_commands_tree()

# ========== ОСНОВНАЯ ФУНКЦИЯ ==========
def main():
    # Простой тест TTS до запуска GUI
    print("\n" + "="*60)
    print("🔊 ПРЕДВАРИТЕЛЬНЫЙ ТЕСТ ГОЛОСА")
    print("="*60)
    
    try:
        test_engine = pyttsx3.init()
        voices = test_engine.getProperty('voices')
        print(f"✓ pyttsx3 работает, голосов: {len(voices)}")
        
        test_engine.setProperty('rate', 180)
        test_engine.setProperty('volume', 1.0)
        
        # Произносим тестовую фразу
        print("✓ Произношу тестовую фразу...")
        test_engine.say("Система Джарвис загружена и готова к работе")
        test_engine.runAndWait()
        print("✓ Тест завершен успешно!")
        
        test_engine.stop()
    except Exception as e:
        print(f"✗ Тест не пройден: {e}")
        print("  Возможно, проблема с аудио драйверами Windows")
        print("  Попробуйте: Панель управления -> Звук -> Проверить")
    
    print("="*60 + "\n")
    
    # Продолжаем запуск GUI
    try:
        root = tk.Tk()
        app = JarvisGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"\n❌ Ошибка GUI: {e}")
        input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    # Инициализация pygame для звука
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    except:
        pass
    
    main()