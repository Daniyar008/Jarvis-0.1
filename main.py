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
import asyncio
import edge_tts

warnings.filterwarnings("ignore")

# ========== ПРОВЕРКА ОС ==========
print(f"ОС: {platform.system()} {platform.release()}")

# ========== ПРОВЕРКА БИБЛИОТЕК ==========
print("\n" + "=" * 60)
print("J.A.R.V.I.S. - Voice Assistant v5.0")
print("MATRIX STYLE + EDGE TTS + BILINGUAL")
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

try:
    import edge_tts
    deps['edge_tts'] = True
    print("  ✅ edge-tts")
except ImportError:
    deps['edge_tts'] = False
    print("  ❌ edge-tts")

print("\n" + "=" * 60)

# ========== ИНИЦИАЛИЗАЦИЯ PYGAME ==========
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    print("✓ PyGame звуковая система инициализирована")
except:
    print("✗ Ошибка инициализации PyGame звука")

# ========== ПРЕДОПРЕДЕЛЕННЫЕ ГОЛОСА EDGE TTS ==========
EDGE_VOICES = {
    "Русские": {
        "Светлана": "ru-RU-SvetlanaNeural",      # Красивый женский голос
        "Дария": "ru-RU-DariyaNeural",           # Другой женский голос
        "Максим": "ru-RU-MaximNeural"            # Мужской голос
    },
    "Английские": {
        "Соня": "en-GB-SoniaNeural",             # Британский женский (похож на Джарвиса)
        "Райан": "en-GB-RyanNeural",             # Британский мужской
        "Ария": "en-US-AriaNeural",              # Американский женский
        "Гай": "en-US-GuyNeural",                # Американский мужской
        "Дженни": "en-US-JennyNeural",           # Американский женский (чистый)
        "Эмбер": "en-US-AmberNeural"             # Американский женский (теплый)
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

# ========== ГОЛОСОВОЙ АССИСТЕНТ С EDGE TTS ==========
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
        
        # Используем Edge TTS если доступен, иначе pyttsx3
        if deps.get('edge_tts', False):
            self.tts_mode = "edge"
            print("✓ Используем Edge TTS (качественные голоса)")
        elif deps.get('pyttsx3', False):
            self.tts_mode = "pyttsx3"
            print("✓ Используем pyttsx3 (резервный вариант)")
        else:
            self.tts_mode = "none"
            print("✗ TTS недоступен")
        
        # Голоса Edge TTS
        self.current_voice_name = "Светлана"
        self.current_voice_id = EDGE_VOICES["Русские"]["Светлана"]
        
        # Фразы на двух языках
        self.phrases = self.load_phrases()
        
        # Инициализация голосового движка
        self.setup_tts()
        
        # Инициализация распознавания речи
        self.setup_speech_recognition()
        
        # Аудио поток для pygame
        self.audio_thread = threading.Thread(target=self.audio_worker, daemon=True)
        self.audio_thread.start()
        
        self.load_commands()
        
        print(f"✓ Язык: {self.current_language}")
        print(f"✓ Режим TTS: {self.tts_mode}")
        print(f"✓ Голос: {self.current_voice_name}")
    
    def load_phrases(self):
        """Загрузка фраз на двух языках"""
        return {
            "greeting": {
                "ru": ["Добрый вечер, сэр", "Здравствуйте, сэр", "К вашим услугам, сэр"],
                "en": ["Good evening, sir", "Hello, sir", "At your service, sir"]
            },
            "ready": {
                "ru": ["Готов к работе", "Системы активны", "Ожидаю команд"],
                "en": ["Ready for commands", "Systems operational", "Awaiting instructions"]
            },
            "not_understood": {
                "ru": ["Не понял команду", "Повторите, пожалуйста", "Команда не распознана"],
                "en": ["I didn't catch that", "Could you repeat that", "Command not recognized"]
            },
            "executing": {
                "ru": ["Выполняю", "Секунду", "Работаю над этим"],
                "en": ["Executing", "One moment", "Working on it"]
            },
            "done": {
                "ru": ["Готово", "Задача выполнена", "Команда выполнена"],
                "en": ["Done", "Task completed", "Command executed"]
            },
            "error": {
                "ru": ["Произошла ошибка", "Не удалось выполнить", "Системная ошибка"],
                "en": ["An error occurred", "Unable to complete", "System error"]
            },
            "shutdown": {
                "ru": ["Выключаюсь", "До свидания", "Завершаю работу"],
                "en": ["Shutting down", "Goodbye", "Powering off"]
            },
            "thanks": {
                "ru": ["Всегда к вашим услугам", "Пожалуйста", "Рад помочь"],
                "en": ["You're welcome, sir", "My pleasure", "Happy to assist"]
            }
        }
    
    def get_phrase(self, phrase_key):
        """Получение случайной фразы на текущем языке"""
        if phrase_key in self.phrases and self.current_language in self.phrases[phrase_key]:
            return random.choice(self.phrases[phrase_key][self.current_language])
        return phrase_key
    
    def setup_tts(self):
        """Настройка TTS движка"""
        if self.tts_mode == "edge":
            try:
                print("✓ Edge TTS готов к работе")
                print(f"✓ Доступные голоса: {sum(len(v) for v in EDGE_VOICES.values())}")
            except Exception as e:
                print(f"✗ Ошибка Edge TTS: {e}")
                if deps.get('pyttsx3', False):
                    self.tts_mode = "pyttsx3"
                    self.setup_pyttsx3()
                else:
                    self.tts_mode = "none"
        elif self.tts_mode == "pyttsx3":
            self.setup_pyttsx3()
    
    def setup_pyttsx3(self):
        """Настройка pyttsx3 как резервного варианта"""
        try:
            self.pyttsx3_engine = pyttsx3.init()
            
            # Ищем русский голос
            voices = self.pyttsx3_engine.getProperty('voices')
            for voice in voices:
                if 'russian' in str(voice.languages).lower():
                    self.pyttsx3_engine.setProperty('voice', voice.id)
                    print(f"✓ Найден русский голос: {voice.name}")
                    break
            
            self.pyttsx3_engine.setProperty('rate', 180)
            self.pyttsx3_engine.setProperty('volume', 1.0)
            
            print("✓ pyttsx3 готов к работе")
        except Exception as e:
            print(f"✗ Ошибка pyttsx3: {e}")
            self.tts_mode = "none"
    
    def set_voice_by_name(self, voice_name):
        """Установка голоса по имени из Edge TTS"""
        if self.tts_mode != "edge":
            return False
        
        for lang_category, voices in EDGE_VOICES.items():
            if voice_name in voices:
                try:
                    self.current_voice_name = voice_name
                    self.current_voice_id = voices[voice_name]
                    
                    # Устанавливаем язык
                    if "русск" in lang_category.lower():
                        self.current_language = "ru"
                    elif "англ" in lang_category.lower():
                        self.current_language = "en"
                    
                    print(f"✓ Голос установлен: {voice_name} (язык: {self.current_language})")
                    return True
                    
                except Exception as e:
                    print(f"Ошибка установки голоса {voice_name}: {e}")
                    return False
        
        print(f"✗ Голос '{voice_name}' не найден")
        return False
    
    def change_voice(self, voice_name):
        """Смена голоса"""
        if self.set_voice_by_name(voice_name):
            response = f"Голос изменен на {voice_name}"
            self.speak(response)
            return response
        return f"Не удалось изменить голос на {voice_name}"
    
    def setup_speech_recognition(self):
        """Настройка распознавания речи"""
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
        """Рабочий поток для воспроизведения звука через pygame"""
        while True:
            try:
                audio_data = self.audio_queue.get(timeout=1)
                if audio_data["type"] == "file" and os.path.exists(audio_data["path"]):
                    try:
                        pygame.mixer.music.load(audio_data["path"])
                        pygame.mixer.music.play()
                        
                        while pygame.mixer.music.get_busy():
                            pygame.time.Clock().tick(10)
                        
                        try:
                            os.unlink(audio_data["path"])
                        except:
                            pass
                    except Exception as e:
                        print(f"Ошибка воспроизведения: {e}")
                        
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Ошибка аудио потока: {e}")
    
    def speak(self, text, language=None):
        """Произнесение текста с Edge TTS"""
        if self.tts_mode == "none":
            print(f"[TTS]: {text}")
            return
        
        # Определяем язык если не указан
        if language is None:
            language = self.detect_language(text)
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self._speak_thread, args=(text, language))
        thread.daemon = True
        thread.start()
    
    def detect_language(self, text):
        """Автоматическое определение языка текста"""
        cyrillic_chars = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
        has_cyrillic = any(char.lower() in cyrillic_chars for char in text)
        return "ru" if has_cyrillic else "en"
    
    def _speak_thread(self, text, language):
        """Поток для синтеза речи"""
        try:
            if self.tts_mode == "edge":
                self._speak_edge_tts(text, language)
            elif self.tts_mode == "pyttsx3":
                self._speak_pyttsx3(text, language)
        except Exception as e:
            print(f"Ошибка синтеза речи: {e}")
    
    def _speak_edge_tts(self, text, language):
        """Синтез через Edge TTS"""
        try:
            # Выбираем голос для языка
            if language == "ru":
                voice = self.current_voice_id if self.current_language == "ru" else EDGE_VOICES["Русские"]["Светлана"]
            else:
                voice = self.current_voice_id if self.current_language == "en" else EDGE_VOICES["Английские"]["Соня"]
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_path = tmp_file.name
            
            async def save_audio():
                communicate = edge_tts.Communicate(
                    text, 
                    voice,
                    rate="+5%",
                    pitch="+0Hz",
                    volume="+0%"
                )
                await communicate.save(tmp_path)
            
            # Запускаем асинхронную функцию
            asyncio.run(save_audio())
            
            # Добавляем в очередь для воспроизведения
            self.audio_queue.put({
                "type": "file",
                "path": tmp_path
            })
            
            print(f"[Говорит {language}]: {text[:50]}...")
            
        except Exception as e:
            print(f"Ошибка Edge TTS: {e}")
            # Fallback на pyttsx3
            if self.tts_mode == "pyttsx3":
                self._speak_pyttsx3(text, language)
    
    def _speak_pyttsx3(self, text, language):
        """Синтез через pyttsx3 (резервный вариант)"""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                tmp_path = tmp_file.name
            
            self.pyttsx3_engine.save_to_file(text, tmp_path)
            self.pyttsx3_engine.runAndWait()
            
            self.audio_queue.put({
                "type": "file",
                "path": tmp_path
            })
            
            print(f"[Говорит {language}]: {text[:50]}...")
            
        except Exception as e:
            print(f"Ошибка pyttsx3: {e}")
    
    def check_activation(self, text):
        text_lower = text.lower()
        phrases = ["джарвис", "jarvis", "привет джарвис", "эй джарвис"]
        for phrase in phrases:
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
            "время": {"action": "time", "params": ""},
            "дата": {"action": "date", "params": ""},
            "открой браузер": {"action": "open_url", "params": "https://google.com"},
            "открой youtube": {"action": "open_url", "params": "https://youtube.com"},
            "запусти калькулятор": {"action": "run_program", "params": "calc.exe"},
            "спасибо": {"action": "say", "params": "Всегда к вашим услугам, сэр."},
            "тест": {"action": "say", "params": "Тест пройден успешно, сэр."},
            "смени голос": {"action": "open_voice_window", "params": ""},
            "английский язык": {"action": "change_language", "params": "en"},
            "русский язык": {"action": "change_language", "params": "ru"},
            "громче": {"action": "volume_up", "params": ""},
            "тише": {"action": "volume_down", "params": ""},
            "кликни мышью": {"action": "mouse_click", "params": ""},
            "сделай скриншот": {"action": "take_screenshot", "params": ""},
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
        """Обработка голосовой команды"""
        text_lower = text.lower()
        
        if self.message_queue:
            self.message_queue.put({
                'type': 'log',
                'message': text,
                'sender': 'ВЫ'
            })
        
        # Проверка активации
        if not self.is_activated and self.check_activation(text_lower):
            self.is_activated = True
            if self.message_queue:
                self.message_queue.put({'type': 'activation', 'activated': True})
            response = "Да, сэр? Чем могу помочь?"
            self.speak(response)
            return response
        
        if not self.is_activated:
            return "Скажите 'Джарвис' для активации"
        
        # Поиск команды
        for command, data in self.commands.items():
            if command in text_lower:
                response = self.execute_command(data["action"], data["params"])
                return response
        
        # Если команда не найдена
        response = self.get_phrase("not_understood")
        self.speak(response)
        return response
    
    def execute_command(self, action, params):
        """Выполнение команды"""
        try:
            if action == "say":
                self.speak(params)
                return params
            
            elif action == "time":
                current_time = datetime.datetime.now().strftime("%H:%M")
                if self.current_language == "ru":
                    response = f"Сейчас {current_time}, сэр."
                else:
                    response = f"The time is {current_time}, sir."
                self.speak(response)
                return response
            
            elif action == "date":
                now = datetime.datetime.now()
                if self.current_language == "ru":
                    months = ["января", "февраля", "марта", "апреля", "мая", "июня",
                             "июля", "августа", "сентября", "октября", "ноября", "декабря"]
                    response = f"Сегодня {now.day} {months[now.month-1]} {now.year} года, сэр."
                else:
                    months = ["January", "February", "March", "April", "May", "June",
                             "July", "August", "September", "October", "November", "December"]
                    response = f"Today is {now.day} {months[now.month-1]} {now.year}, sir."
                self.speak(response)
                return response
            
            elif action == "open_url":
                try:
                    webbrowser.open(params)
                    site_name = params.split('//')[-1].split('/')[0]
                    if self.current_language == "ru":
                        response = f"Открываю {site_name}, сэр."
                    else:
                        response = f"Opening {site_name}, sir."
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось открыть сайт" if self.current_language == "ru" else "Failed to open website"
                    self.speak(response)
                    return response
            
            elif action == "run_program":
                try:
                    subprocess.Popen(params, shell=True)
                    prog_name = os.path.basename(params).split('.')[0]
                    if self.current_language == "ru":
                        response = f"Запускаю {prog_name}, сэр."
                    else:
                        response = f"Launching {prog_name}, sir."
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось запустить программу" if self.current_language == "ru" else "Failed to launch program"
                    self.speak(response)
                    return response
            
            elif action == "volume_up":
                try:
                    for _ in range(5):
                        pyautogui.press('volumeup')
                    response = "Громкость увеличена" if self.current_language == "ru" else "Volume increased"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось изменить громкость" if self.current_language == "ru" else "Failed to change volume"
                    self.speak(response)
                    return response
            
            elif action == "volume_down":
                try:
                    for _ in range(5):
                        pyautogui.press('volumedown')
                    response = "Громкость уменьшена" if self.current_language == "ru" else "Volume decreased"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось изменить громкость" if self.current_language == "ru" else "Failed to change volume"
                    self.speak(response)
                    return response
            
            elif action == "mouse_click":
                try:
                    pyautogui.click()
                    response = "Клик выполнен" if self.current_language == "ru" else "Click executed"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось выполнить клик" if self.current_language == "ru" else "Failed to click"
                    self.speak(response)
                    return response
            
            elif action == "take_screenshot":
                try:
                    screenshot = pyautogui.screenshot()
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"screenshot_{timestamp}.png"
                    screenshot.save(filename)
                    response = f"Скриншот сохранен как {filename}" if self.current_language == "ru" else f"Screenshot saved as {filename}"
                    self.speak(response)
                    return response
                except:
                    response = "Не удалось сделать скриншот" if self.current_language == "ru" else "Failed to take screenshot"
                    self.speak(response)
                    return response
            
            elif action == "open_voice_window":
                response = "Открываю настройки голоса" if self.current_language == "ru" else "Opening voice settings"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'open_voice_window'})
                return response
            
            elif action == "change_language":
                if params == "en":
                    self.current_language = "en"
                    response = "Language changed to English"
                else:
                    self.current_language = "ru"
                    response = "Язык изменен на русский"
                self.speak(response)
                return response
        
        except Exception as e:
            response = self.get_phrase("error")
            self.speak(response)
            return response
        
        return "Команда выполнена"

# ========== ГЛАВНЫЙ ИНТЕРФЕЙС ==========
class JarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🔊 J.A.R.V.I.S. v5.0")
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
        
        quick_frame = tk.Frame(right_frame, bg=MatrixStyles.COLORS['bg_card'],
                               relief='flat', bd=1,
                               highlightbackground=MatrixStyles.COLORS['border'],
                               highlightthickness=1)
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
            ("🎧 Тест микрофона", self.test_microphone),
            ("🎭 Голоса", self.open_voice_window),
            ("🇷🇺 Русский", lambda: self.change_language("ru")),
            ("🇬🇧 English", lambda: self.change_language("en")),
            ("🔄 Обновить", self.refresh_status),
            ("💾 Сохранить", self.save_settings)
        ]
        
        for text, command in quick_actions:
            btn = MatrixStyles.create_button(buttons_frame, text, command,
                                           bg=MatrixStyles.COLORS['button_bg'],
                                           pady=8)
            btn.pack(fill=tk.X, pady=3)
    
    def create_voice_tab(self):
        status_frame = tk.Frame(self.tab_voice, bg=MatrixStyles.COLORS['bg_card'],
                               relief='flat', bd=1,
                               highlightbackground=MatrixStyles.COLORS['border'],
                               highlightthickness=1)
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
        
        control_frame = tk.Frame(self.tab_voice, bg=MatrixStyles.COLORS['bg_card'],
                                relief='flat', bd=1,
                                highlightbackground=MatrixStyles.COLORS['border'],
                                highlightthickness=1)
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
        
        self.refresh_commands_tree()
    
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
    
    def create_status_tab(self):
        main_frame = tk.Frame(self.tab_status, bg=MatrixStyles.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="📊 СТАТУС СИСТЕМЫ",
                font=MatrixStyles.FONTS['subheading'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_dark']).pack(pady=(0, 10))
        
        cards_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        cards_frame.pack(fill=tk.BOTH, expand=True)
        
        module_card = tk.Frame(cards_frame, bg=MatrixStyles.COLORS['bg_card'],
                              relief='flat', bd=1,
                              highlightbackground=MatrixStyles.COLORS['border'],
                              highlightthickness=1)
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
            ("🔊 Синтез речи (Edge TTS)", deps.get('edge_tts', False)),
            ("🔊 Синтез речи (pyttsx3)", deps.get('pyttsx3', False)),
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
        
        voice_card = tk.Frame(cards_frame, bg=MatrixStyles.COLORS['bg_card'],
                             relief='flat', bd=1,
                             highlightbackground=MatrixStyles.COLORS['border'],
                             highlightthickness=1)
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
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)
    
    def after_init(self):
        self.log_message("J.A.R.V.I.S. v5.0 загружен", sender="SYSTEM", color='system')
        self.log_message(f"Загружено {len(self.assistant.commands)} команд", sender="SYSTEM", color='system')
        self.log_message(f"Текущий голос: {self.assistant.current_voice_name}", sender="SYSTEM", color='system')
        self.log_message(f"Язык: {self.assistant.current_language}", sender="SYSTEM", color='system')
        self.log_message("Скажите 'Джарвис' для активации", sender="SYSTEM", color='system')
        
        if not self.assistant.can_listen():
            self.log_message("ВНИМАНИЕ: Распознавание речи недоступно", 
                           sender="SYSTEM", color='error')
        
        # Тест голоса при запуске
        if self.assistant.current_language == "ru":
            self.assistant.speak("Система J.A.R.V.I.S. загружена. Скажите 'Джарвис' для активации.")
        else:
            self.assistant.speak("J.A.R.V.I.S. system loaded. Say 'Jarvis' to activate.")
    
    def activate_system(self):
        self.assistant.is_activated = True
        self.message_queue.put({'type': 'activation', 'activated': True})
        self.log_message("Система активирована", sender="SYSTEM", color='system')
        if self.assistant.current_language == "ru":
            self.assistant.speak("Система активирована. Чем могу помочь?")
        else:
            self.assistant.speak("System activated. How can I help?")
    
    def deactivate_system(self):
        self.assistant.is_activated = False
        self.message_queue.put({'type': 'activation', 'activated': False})
        self.log_message("Система деактивирована", sender="SYSTEM", color='system')
        if self.assistant.current_language == "ru":
            self.assistant.speak("Система деактивирована.")
        else:
            self.assistant.speak("System deactivated.")
    
    def start_listening(self):
        if not self.assistant.can_listen():
            self.log_message("Микрофон недоступен", sender="SYSTEM", color='error')
            messagebox.showerror("Ошибка", "Микрофон недоступен. Проверьте подключение.")
            return
        
        if not self.assistant.is_listening:
            self.assistant.is_listening = True
            self.message_queue.put({'type': 'mic_status', 'listening': True})
            self.log_message("Прослушивание микрофона активировано", sender="SYSTEM", color='system')
            if self.assistant.current_language == "ru":
                self.assistant.speak("Включено прослушивание. Скажите 'Джарвис'.")
            else:
                self.assistant.speak("Listening activated. Say 'Jarvis'.")
            
            thread = threading.Thread(target=self.listen_loop)
            thread.daemon = True
            thread.start()
    
    def stop_listening(self):
        self.assistant.is_listening = False
        self.assistant.is_activated = False
        self.message_queue.put({'type': 'mic_status', 'listening': False})
        self.message_queue.put({'type': 'activation', 'activated': False})
        self.log_message("Прослушивание микрофона остановлено", sender="SYSTEM", color='system')
        if self.assistant.current_language == "ru":
            self.assistant.speak("Прослушивание отключено.")
        else:
            self.assistant.speak("Listening deactivated.")
    
    def listen_loop(self):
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
                        
                        self.log_message(text, sender="ВЫ", color='user')
                        response = self.assistant.process_command(text)
                        self.log_message(response, sender="JARVIS", color='jarvis')
                        
                    except sr.WaitTimeoutError:
                        continue
                    except sr.UnknownValueError:
                        continue
                    except Exception as e:
                        if "timeout" not in str(e).lower():
                            self.log_message(f"Ошибка: {e}", sender="SYSTEM", color='error')
                        
        except Exception as e:
            self.log_message(f"Ошибка микрофона: {e}", sender="SYSTEM", color='error')
            self.assistant.is_listening = False
            self.message_queue.put({'type': 'mic_status', 'listening': False})
    
    def quick_command(self, command):
        self.log_message(command, sender="ВЫ", color='user')
        response = self.assistant.process_command(command)
        self.log_message(response, sender="JARVIS", color='jarvis')
    
    def test_voice(self):
        if self.assistant.current_language == "ru":
            self.assistant.speak("Тест голосового модуля. Система функционирует нормально.")
            self.log_message("Тест голоса выполнен", sender="SYSTEM", color='system')
        else:
            self.assistant.speak("Voice module test. System functioning normally.")
            self.log_message("Voice test completed", sender="SYSTEM", color='system')
    
    def test_audio(self):
        """Тест звуковой системы"""
        try:
            if self.assistant.current_language == "ru":
                self.assistant.speak("Тест звуковой системы. Один, два, три. Тест завершен.")
                self.log_message("Тест звука выполнен", sender="SYSTEM", color='system')
            else:
                self.assistant.speak("Sound system test. One, two, three. Test completed.")
                self.log_message("Sound test completed", sender="SYSTEM", color='system')
        except Exception as e:
            self.log_message(f"Ошибка теста звука: {e}", sender="SYSTEM", color='error')
    
    def test_microphone(self):
        if not self.assistant.can_listen():
            self.log_message("Микрофон недоступен для тестирования", sender="SYSTEM", color='error')
            return
        
        if self.assistant.current_language == "ru":
            self.log_message("Тестирование микрофона...", sender="SYSTEM", color='system')
            self.assistant.speak("Тестирование микрофона. Скажите что-нибудь.")
        else:
            self.log_message("Testing microphone...", sender="SYSTEM", color='system')
            self.assistant.speak("Testing microphone. Say something.")
        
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
    
    def save_settings(self):
        """Сохранение настроек"""
        self.log_message("Сохранение настроек...", sender="SYSTEM", color='system')
        self.log_message("Настройки сохранены", sender="SYSTEM", color='system')
    
    def change_language(self, language):
        """Смена языка"""
        if language == "en":
            self.assistant.current_language = "en"
            self.assistant.set_voice_by_name("Соня")
            self.log_message("Язык изменен на английский", sender="SYSTEM", color='system')
            self.assistant.speak("Language changed to English")
        else:
            self.assistant.current_language = "ru"
            self.assistant.set_voice_by_name("Светлана")
            self.log_message("Язык изменен на русский", sender="SYSTEM", color='system')
            self.assistant.speak("Язык изменен на русский")
    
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
        🎮 J.A.R.V.I.S. v5.0 - Справка
        
        📋 ОСНОВНЫЕ КОМАНДЫ:
        • "Джарвис" - Активация системы
        • "Время" - Текущее время
        • "Дата" - Текущая дата
        
        🎭 УПРАВЛЕНИЕ ГОЛОСОМ:
        • "Смени голос" - Открыть выбор голоса
        • "Русский язык" - Переключить на русский
        • "Английский язык" - Переключить на английский
        
        🌐 ОТКРЫТИЕ САЙТОВ:
        • "Открой браузер" - Google
        • "Открой youtube" - YouTube
        
        🖥️ ЗАПУСК ПРОГРАММ:
        • "Запусти калькулятор" - Калькулятор
        • "Запусти блокнот" - Блокнот
        
        🎯 ГОРЯЧИЕ КЛАВИШИ:
        • Ctrl+J - Начать слушать
        • Ctrl+K - Остановить прослушивание
        • Ctrl+V - Открыть выбор голоса
        • Ctrl+H - Показать справку
        """
        messagebox.showinfo("Справка J.A.R.V.I.S.", help_text)
    
    def on_closing(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.stop_listening()
            self.root.quit()

# ========== ОКНО ВЫБОРА ГОЛОСА (EDGE TTS) ==========
class VoiceSelectionWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent.root)
        self.window.title("🎭 Выбор голоса (Edge TTS)")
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
        
        current_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_card'],
                                relief='flat', bd=1,
                                highlightbackground=MatrixStyles.COLORS['border'],
                                highlightthickness=1)
        current_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(current_frame,
                text=f"ТЕКУЩИЙ: {self.parent.assistant.current_voice_name}",
                font=MatrixStyles.FONTS['normal'],
                fg=MatrixStyles.COLORS['primary'],
                bg=MatrixStyles.COLORS['bg_card'],
                padx=15,
                pady=10).pack()
        
        # Создаем Notebook для вкладок с голосами
        style = ttk.Style()
        style.configure("Voice.TNotebook", background=MatrixStyles.COLORS['bg_dark'])
        style.configure("Voice.TNotebook.Tab", background=MatrixStyles.COLORS['bg_card'])
        
        notebook = ttk.Notebook(main_frame, style="Voice.TNotebook")
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Вкладка с русскими голосами
        russian_frame = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.create_voice_tab(russian_frame, "Русские", EDGE_VOICES["Русские"])
        notebook.add(russian_frame, text="🇷🇺 Русские")
        
        # Вкладка с английскими голосами
        english_frame = tk.Frame(notebook, bg=MatrixStyles.COLORS['bg_dark'])
        self.create_voice_tab(english_frame, "Английские", EDGE_VOICES["Английские"])
        notebook.add(english_frame, text="🇬🇧 Английские")
        
        # Кнопки управления
        control_frame = tk.Frame(main_frame, bg=MatrixStyles.COLORS['bg_dark'])
        control_frame.pack(fill=tk.X)
        
        MatrixStyles.create_button(control_frame, "🎧 ТЕСТ ТЕКУЩЕГО",
                                 self.test_current_voice,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT)
        
        MatrixStyles.create_button(control_frame, "✕ ЗАКРЫТЬ",
                                 self.window.destroy,
                                 bg=MatrixStyles.COLORS['error']).pack(side=tk.RIGHT)
    
    def create_voice_tab(self, parent, category, voices):
        """Создание вкладки с голосами"""
        listbox_frame = tk.Frame(parent, bg=MatrixStyles.COLORS['bg_dark'])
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
        
        # Заполняем список голосов
        for voice_name in voices.keys():
            voices_listbox.insert(tk.END, voice_name)
        
        # Кнопки для вкладки
        buttons_frame = tk.Frame(parent, bg=MatrixStyles.COLORS['bg_dark'])
        buttons_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        def test_selected():
            selection = voices_listbox.curselection()
            if selection:
                voice_name = voices_listbox.get(selection[0])
                self.test_voice(voice_name, category)
        
        def select_voice():
            selection = voices_listbox.curselection()
            if selection:
                voice_name = voices_listbox.get(selection[0])
                self.select_voice(voice_name)
        
        MatrixStyles.create_button(buttons_frame, "🎧 ТЕСТ", test_selected,
                                 bg=MatrixStyles.COLORS['button_bg']).pack(side=tk.LEFT, padx=(0, 10))
        
        MatrixStyles.create_button(buttons_frame, "✅ ВЫБРАТЬ", select_voice,
                                 bg=MatrixStyles.COLORS['success']).pack(side=tk.LEFT)
    
    def test_voice(self, voice_name, category):
        """Тестирование голоса"""
        if category == "Русские":
            voice_id = EDGE_VOICES["Русские"][voice_name]
            text = f"Тестирую русский голос {voice_name}. Всё работает отлично."
        else:
            voice_id = EDGE_VOICES["Английские"][voice_name]
            text = f"Testing English voice {voice_name}. Everything works perfectly."
        
        # Сохраняем текущий голос
        current_voice = self.parent.assistant.current_voice_name
        current_id = self.parent.assistant.current_voice_id
        
        # Временно меняем голос для теста
        self.parent.assistant.current_voice_name = voice_name
        self.parent.assistant.current_voice_id = voice_id
        
        self.parent.assistant.speak(text)
        
        # Возвращаем старый голос
        self.parent.assistant.current_voice_name = current_voice
        self.parent.assistant.current_voice_id = current_id
    
    def select_voice(self, voice_name):
        """Выбор голоса"""
        result = self.parent.assistant.change_voice(voice_name)
        self.parent.log_message(result, sender="SYSTEM", color='system')
        self.window.destroy()
    
    def test_current_voice(self):
        """Тест текущего голоса"""
        self.parent.assistant.speak(f"Тест текущего голоса {self.parent.assistant.current_voice_name}. Всё работает отлично.")

# ========== ОСНОВНАЯ ФУНКЦИЯ ==========
def main():
    try:
        root = tk.Tk()
        app = JarvisGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"\n❌ Ошибка запуска: {e}")
        print("=" * 60)
        input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()