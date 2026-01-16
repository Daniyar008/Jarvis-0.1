import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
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
import pygame
import tempfile
import random
import asyncio

warnings.filterwarnings("ignore")

# ========== ПРОВЕРКА ЗАВИСИМОСТЕЙ ==========
print("\n" + "="*60)
print("J.A.R.V.I.S. - Bilingual Voice Assistant")
print("="*60)

deps = {}

try:
    import pyttsx3
    deps['pyttsx3'] = True
    print("✓ pyttsx3")
except ImportError:
    deps['pyttsx3'] = False
    print("✗ pyttsx3")

try:
    import speech_recognition as sr
    import pyaudio
    deps['speech_recognition'] = True
    deps['pyaudio'] = True
    print("✓ SpeechRecognition")
    print("✓ PyAudio")
except ImportError:
    deps['speech_recognition'] = False
    deps['pyaudio'] = False
    print("✗ SpeechRecognition/PyAudio")

try:
    import edge_tts
    deps['edge_tts'] = True
    print("✓ Edge TTS")
except ImportError:
    deps['edge_tts'] = False
    print("✗ Edge TTS")

# ========== ИНИЦИАЛИЗАЦИЯ PYGAME ==========
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
print("✓ PyGame звуковая система инициализирована")
print("="*60 + "\n")

# ========== ГОЛОСОВОЙ АССИСТЕНТ ==========
class VoiceAssistant:
    def __init__(self, message_queue=None):
        self.is_listening = False
        self.commands = {}
        self.audio_queue = queue.Queue()
        self.message_queue = message_queue if message_queue else queue.Queue()
        self.current_language = "ru"  # ru или en
        self.tts_mode = "edge" if deps.get('edge_tts', False) else "pyttsx3" if deps.get('pyttsx3', False) else "none"
        
        # Голоса для Edge TTS
        self.voices = {
            "ru": "ru-RU-SvetlanaNeural",  # Русский женский голос
            "en": "en-GB-SoniaNeural"      # Английский голос Джарвиса
        }
        
        # Словарь фраз на двух языках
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
        print(f"✓ Голос: {self.voices[self.current_language]}")
    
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
            print("✓ Используем Edge TTS (поддерживает русский и английский)")
        elif self.tts_mode == "pyttsx3":
            print("✓ Используем pyttsx3 (русская поддержка ограничена)")
            try:
                self.pyttsx3_engine = pyttsx3.init()
                
                # Настройка для поддержки русского (если доступно)
                voices = self.pyttsx3_engine.getProperty('voices')
                
                if self.current_language == "ru":
                    # Ищем русский голос
                    for voice in voices:
                        if "russian" in str(voice.name).lower() or "русский" in str(voice.name).lower():
                            self.pyttsx3_engine.setProperty('voice', voice.id)
                            print(f"✓ Найден русский голос: {voice.name}")
                            break
                    else:
                        print("✗ Русский голос не найден, используем английский")
                else:
                    # Ищем английский голос
                    for voice in voices:
                        if "english" in str(voice.name).lower():
                            self.pyttsx3_engine.setProperty('voice', voice.id)
                            break
                
                self.pyttsx3_engine.setProperty('rate', 180)
                self.pyttsx3_engine.setProperty('volume', 1.0)
                
            except Exception as e:
                print(f"✗ Ошибка pyttsx3: {e}")
                self.tts_mode = "none"
        else:
            print("✗ TTS движки недоступны")
    
    def set_language(self, language):
        """Смена языка"""
        if language in ["ru", "en"]:
            self.current_language = language
            
            if self.message_queue:
                self.message_queue.put({
                    'type': 'log',
                    'message': f"Язык изменен на {language}",
                    'sender': 'SYSTEM'
                })
            
            # Перезагружаем команды для нового языка
            self.load_commands()
            
            # Обновляем TTS движок если нужно
            if self.tts_mode == "pyttsx3" and deps.get('pyttsx3', False):
                voices = self.pyttsx3_engine.getProperty('voices')
                if language == "ru":
                    for voice in voices:
                        if "russian" in str(voice.name).lower():
                            self.pyttsx3_engine.setProperty('voice', voice.id)
                            break
                else:
                    for voice in voices:
                        if "english" in str(voice.name).lower():
                            self.pyttsx3_engine.setProperty('voice', voice.id)
                            break
    
    def setup_speech_recognition(self):
        """Настройка распознавания речи с поддержкой двух языков"""
        if deps.get('speech_recognition', False) and deps.get('pyaudio', False):
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=2)
                print("✓ Распознавание речи готово (поддерживает русский и английский)")
            except Exception as e:
                print(f"✗ Ошибка микрофона: {e}")
                self.recognizer = None
                self.microphone = None
        else:
            print("✗ Распознавание речи недоступно")
            self.recognizer = None
            self.microphone = None
    
    def detect_language(self, text):
        """Автоматическое определение языка текста"""
        # Простая проверка по наличию кириллицы
        cyrillic_chars = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
        has_cyrillic = any(char.lower() in cyrillic_chars for char in text)
        
        return "ru" if has_cyrillic else "en"
    
    def audio_worker(self):
        """Рабочий поток для воспроизведения аудио через pygame"""
        while True:
            try:
                audio_data = self.audio_queue.get(timeout=1)
                
                if audio_data["type"] == "file" and os.path.exists(audio_data["path"]):
                    try:
                        # Загружаем и воспроизводим через pygame
                        pygame.mixer.music.load(audio_data["path"])
                        pygame.mixer.music.play()
                        
                        # Ждем завершения воспроизведения
                        while pygame.mixer.music.get_busy():
                            pygame.time.Clock().tick(10)
                        
                        # Удаляем временный файл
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
        """Произнести текст на указанном языке"""
        if self.tts_mode == "none":
            print(f"[TTS]: {text}")
            return
        
        # Определяем язык если не указан
        if language is None:
            language = self.detect_language(text)
        
        # Используем отдельный поток для синтеза речи
        thread = threading.Thread(target=self._speak_thread, args=(text, language))
        thread.daemon = True
        thread.start()
    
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
            voice = self.voices.get(language, "ru-RU-SvetlanaNeural" if language == "ru" else "en-GB-SoniaNeural")
            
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
            # Fallback на pyttsx3 если доступен
            if deps.get('pyttsx3', False):
                self._speak_pyttsx3(text, language)
    
    def _speak_pyttsx3(self, text, language):
        """Синтез через pyttsx3"""
        try:
            # Временно меняем язык для pyttsx3
            old_language = self.current_language
            if language != self.current_language:
                self.set_language(language)
            
            # Сохраняем в файл для воспроизведения через pygame
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                tmp_path = tmp_file.name
            
            self.pyttsx3_engine.save_to_file(text, tmp_path)
            self.pyttsx3_engine.runAndWait()
            
            # Добавляем в очередь
            self.audio_queue.put({
                "type": "file",
                "path": tmp_path
            })
            
            print(f"[Говорит {language}]: {text[:50]}...")
            
            # Возвращаем язык обратно если нужно
            if language != old_language:
                self.set_language(old_language)
                
        except Exception as e:
            print(f"Ошибка pyttsx3: {e}")
    
    def load_commands(self):
        """Загрузка команд для текущего языка"""
        lang_file = f'commands_{self.current_language}.json'
        
        try:
            if os.path.exists(lang_file):
                with open(lang_file, 'r', encoding='utf-8') as f:
                    self.commands = json.load(f)
                print(f"✓ Загружено {len(self.commands)} команд для языка {self.current_language}")
            elif os.path.exists('commands.json'):
                with open('commands.json', 'r', encoding='utf-8') as f:
                    self.commands = json.load(f)
                print(f"✓ Загружено {len(self.commands)} команд из общего файла")
            else:
                self.create_default_commands()
        except Exception as e:
            print(f"Ошибка загрузки команд: {e}")
            self.create_default_commands()
    
    def create_default_commands(self):
        """Создание команд по умолчанию для обоих языков"""
        if self.current_language == "ru":
            self.commands = {
                "джарвис": {"action": "say", "params": "Да, сэр? Слушаю вас."},
                "привет": {"action": "say", "params": "Добрый вечер, сэр. Джарвис к вашим услугам."},
                "время": {"action": "time", "params": ""},
                "дата": {"action": "date", "params": ""},
                "системный статус": {"action": "say", "params": "Все системы работают в штатном режиме."},
                "открой youtube": {"action": "open_url", "params": "https://youtube.com"},
                "открой яндекс": {"action": "open_url", "params": "https://yandex.ru"},
                "запусти калькулятор": {"action": "run_program", "params": "calc.exe"},
                "запусти блокнот": {"action": "run_program", "params": "notepad.exe"},
                "открой проводник": {"action": "run_program", "params": "explorer.exe"},
                "выключись": {"action": "say", "params": "Выключаю системы. До свидания, сэр."},
                "спасибо": {"action": "say", "params": "Всегда к вашим услугам, сэр."},
                "тест систем": {"action": "say", "params": "Запускаю диагностику. Все системы в норме."},
                "скажи шутку": {"action": "say", "params": "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 = Dec 25."},
                "погода": {"action": "open_url", "params": "https://yandex.ru/pogoda"},
                "список команд": {"action": "list_commands", "params": ""},
                "смени язык": {"action": "change_language", "params": "en"},
                "change language": {"action": "change_language", "params": "en"}
            }
        else:  # english
            self.commands = {
                "jarvis": {"action": "say", "params": "Yes, sir? I'm listening."},
                "hello": {"action": "say", "params": "Good evening, sir. J.A.R.V.I.S. at your service."},
                "time": {"action": "time", "params": ""},
                "date": {"action": "date", "params": ""},
                "system status": {"action": "say", "params": "All systems operational. Running at optimal parameters."},
                "open youtube": {"action": "open_url", "params": "https://youtube.com"},
                "open browser": {"action": "open_url", "params": "https://google.com"},
                "launch calculator": {"action": "run_program", "params": "calc.exe"},
                "open notepad": {"action": "run_program", "params": "notepad.exe"},
                "open explorer": {"action": "run_program", "params": "explorer.exe"},
                "shutdown": {"action": "say", "params": "Shutting down systems. Goodbye, sir."},
                "thank you": {"action": "say", "params": "You're welcome, sir. Always at your service."},
                "system test": {"action": "say", "params": "Running diagnostic protocols. All systems nominal."},
                "tell a joke": {"action": "say", "params": "Why do Java developers wear glasses? Because they can't C#."},
                "weather": {"action": "open_url", "params": "https://weather.com"},
                "list commands": {"action": "list_commands", "params": ""},
                "смени язык": {"action": "change_language", "params": "ru"},
                "change language": {"action": "change_language", "params": "ru"}
            }
        
        self.save_commands()
    
    def save_commands(self):
        """Сохранение команд для текущего языка"""
        lang_file = f'commands_{self.current_language}.json'
        try:
            with open(lang_file, 'w', encoding='utf-8') as f:
                json.dump(self.commands, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения команд: {e}")
    
    def process_command(self, text):
        """Обработка команды с автоопределением языка"""
        text_lower = text.lower()
        
        if self.message_queue:
            self.message_queue.put({
                'type': 'log',
                'message': text,
                'sender': 'ВЫ'
            })
        
        # Автоопределение языка команды
        command_language = self.detect_language(text)
        
        # Поиск команды
        for command, data in self.commands.items():
            cmd_lower = command.lower()
            
            if cmd_lower in text_lower:
                response = self.execute_command(data["action"], data["params"], command_language)
                return response
        
        # Если команда не найдена
        response = self.get_phrase("not_understood")
        self.speak(response, language=command_language)
        return response
    
    def execute_command(self, action, params, language=None):
        """Выполнение действия с учетом языка"""
        if language is None:
            language = self.current_language
        
        try:
            if action == "say":
                self.speak(params, language)
                return params
                
            elif action == "time":
                current_time = datetime.datetime.now().strftime("%H:%M")
                if language == "ru":
                    response = f"Сейчас {current_time}, сэр."
                else:
                    response = f"The time is {current_time}, sir."
                self.speak(response, language)
                return response
                
            elif action == "date":
                now = datetime.datetime.now()
                if language == "ru":
                    months = ["января", "февраля", "марта", "апреля", "мая", "июня",
                             "июля", "августа", "сентября", "октября", "ноября", "декабря"]
                    response = f"Сегодня {now.day} {months[now.month-1]} {now.year} года, сэр."
                else:
                    months = ["January", "February", "March", "April", "May", "June",
                             "July", "August", "September", "October", "November", "December"]
                    response = f"Today is {now.day} {months[now.month-1]} {now.year}, sir."
                self.speak(response, language)
                return response
                
            elif action == "open_url":
                try:
                    webbrowser.open(params)
                    site_name = params.split('//')[-1].split('/')[0]
                    if language == "ru":
                        response = f"Открываю {site_name}, сэр."
                    else:
                        response = f"Opening {site_name}, sir."
                    self.speak(response, language)
                    return response
                except Exception as e:
                    response = "Не удалось открыть сайт" if language == "ru" else "Failed to open website"
                    self.speak(response, language)
                    return response
                
            elif action == "run_program":
                try:
                    subprocess.Popen(params, shell=True)
                    prog_name = os.path.basename(params).split('.')[0]
                    if language == "ru":
                        response = f"Запускаю {prog_name}, сэр."
                    else:
                        response = f"Launching {prog_name}, sir."
                    self.speak(response, language)
                    return response
                except Exception as e:
                    response = "Не удалось запустить программу" if language == "ru" else "Failed to launch program"
                    self.speak(response, language)
                    return response
            
            elif action == "list_commands":
                commands_list = "\n".join([f"• {cmd}" for cmd in self.commands.keys()])
                response = f"Доступные команды:\n{commands_list}" if language == "ru" else f"Available commands:\n{commands_list}"
                print(response)
                msg = "Команды в консоли" if language == "ru" else "Commands in console"
                self.speak(msg, language)
                return response
            
            elif action == "change_language":
                new_lang = params  # ru или en
                if new_lang in ["ru", "en"]:
                    old_lang = self.current_language
                    self.set_language(new_lang)
                    
                    if new_lang == "ru":
                        response = "Язык изменен на русский, сэр."
                    else:
                        response = "Language changed to English, sir."
                    
                    self.speak(response, language=new_lang)
                    return response
                
        except Exception as e:
            error_msg = self.get_phrase("error")
            self.speak(error_msg, language)
            return error_msg
        
        done_msg = self.get_phrase("done")
        self.speak(done_msg, language)
        return done_msg

# ========== ПРОСТОЙ GUI ==========
class SimpleJarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S. - Bilingual")
        self.root.geometry("800x600")
        self.root.configure(bg='black')
        
        # Инициализируем очередь сообщений
        self.message_queue = queue.Queue()
        
        # Создаем ассистента
        try:
            self.assistant = VoiceAssistant(self.message_queue)
            print("✓ Ассистент создан успешно")
        except Exception as e:
            print(f"✗ Ошибка создания ассистента: {e}")
            messagebox.showerror("Ошибка", f"Не удалось создать ассистента: {e}")
            self.assistant = None
        
        self.setup_ui()
        
        # Запускаем проверку очереди сообщений
        self.check_queue()
        
        # Приветствие через 1 секунду
        self.root.after(1000, self.greeting)
    
    def setup_ui(self):
        # Заголовок
        title_label = tk.Label(self.root, text="J.A.R.V.I.S. - Bilingual", 
                              font=("Arial", 24, "bold"),
                              fg="#00FF00", bg="black")
        title_label.pack(pady=20)
        
        # Язык и статус
        status_frame = tk.Frame(self.root, bg="black")
        status_frame.pack()
        
        self.lang_label = tk.Label(status_frame, 
                                   text=f"🌍 Язык: {self.assistant.current_language.upper() if self.assistant else 'RU'}",
                                   font=("Arial", 12),
                                   fg="#00FF00", bg="black")
        self.lang_label.pack(side=tk.LEFT, padx=10)
        
        self.status_label = tk.Label(status_frame, text="Статус: Готов", 
                                    font=("Arial", 12),
                                    fg="#00FF00", bg="black")
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Консоль
        console_frame = tk.Frame(self.root, bg="black")
        console_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.console_text = scrolledtext.ScrolledText(console_frame,
                                                     height=20,
                                                     bg="#001100",
                                                     fg="#00FF00",
                                                     font=("Consolas", 10),
                                                     insertbackground="#00FF00")
        self.console_text.pack(fill=tk.BOTH, expand=True)
        
        # Панель управления
        control_frame = tk.Frame(self.root, bg="black")
        control_frame.pack(pady=10)
        
        # Кнопки голосового управления
        voice_frame = tk.Frame(control_frame, bg="black")
        voice_frame.pack(pady=5)
        
        self.start_btn = tk.Button(voice_frame, text="🎤 Начать слушать", 
                                 command=self.start_listening,
                                 bg="#003300", fg="white",
                                 font=("Arial", 12),
                                 padx=20, pady=10,
                                 state='normal' if self.assistant and self.assistant.recognizer else 'disabled')
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(voice_frame, text="⏹ Остановить", 
                                command=self.stop_listening,
                                bg="#330000", fg="white",
                                font=("Arial", 12),
                                padx=20, pady=10)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Кнопки тестирования
        test_frame = tk.Frame(control_frame, bg="black")
        test_frame.pack(pady=5)
        
        self.test_voice_btn = tk.Button(test_frame, text="🗣️ Тест голоса", 
                                      command=self.test_voice,
                                      bg="#000033", fg="white",
                                      font=("Arial", 12),
                                      padx=20, pady=10)
        self.test_voice_btn.pack(side=tk.LEFT, padx=5)
        
        self.test_mic_btn = tk.Button(test_frame, text="🎧 Тест микрофона", 
                                    command=self.test_microphone,
                                    bg="#003333", fg="white",
                                    font=("Arial", 12),
                                    padx=20, pady=10)
        self.test_mic_btn.pack(side=tk.LEFT, padx=5)
        
        # Кнопки смены языка
        lang_frame = tk.Frame(control_frame, bg="black")
        lang_frame.pack(pady=5)
        
        tk.Button(lang_frame, text="🇷🇺 Русский",
                  command=lambda: self.change_language("ru"),
                  bg="#003366", fg="white",
                  font=("Arial", 12),
                  padx=20, pady=10).pack(side=tk.LEFT, padx=5)
        
        tk.Button(lang_frame, text="🇬🇧 English",
                  command=lambda: self.change_language("en"),
                  bg="#660033", fg="white",
                  font=("Arial", 12),
                  padx=20, pady=10).pack(side=tk.LEFT, padx=5)
        
        # Поле для тестовых команд
        command_frame = tk.Frame(self.root, bg="black")
        command_frame.pack(pady=10)
        
        tk.Label(command_frame, text="Тест команды:", 
                fg="white", bg="black").pack(side=tk.LEFT)
        
        self.command_entry = tk.Entry(command_frame, width=40,
                                     bg="#002200", fg="#00FF00",
                                     font=("Consolas", 10))
        self.command_entry.pack(side=tk.LEFT, padx=5)
        self.command_entry.insert(0, "джарвис")
        self.command_entry.bind('<Return>', lambda e: self.test_command())
        
        tk.Button(command_frame, text="▶ Исполнить",
                 command=self.test_command,
                 bg="#003300", fg="white").pack(side=tk.LEFT)
    
    def greeting(self):
        """Приветствие при запуске"""
        if self.assistant:
            if self.assistant.current_language == "ru":
                self.assistant.speak("Система Джарвис загружена и готова к работе")
                self.log_message("Система готова к работе", "SYSTEM")
            else:
                self.assistant.speak("Jarvis system loaded and ready for commands")
                self.log_message("System ready for commands", "SYSTEM")
    
    def log_message(self, message, sender="JARVIS"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {sender}: {message}\n"
        
        self.console_text.insert(tk.END, formatted)
        self.console_text.see(tk.END)
        
        # Ограничиваем количество строк
        lines = int(self.console_text.index('end-1c').split('.')[0])
        if lines > 200:
            self.console_text.delete(1.0, f"{lines-100}.0")
    
    def check_queue(self):
        """Проверка очереди сообщений"""
        try:
            while True:
                message = self.message_queue.get_nowait()
                if message['type'] == 'log':
                    self.log_message(message['message'], message.get('sender', 'JARVIS'))
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)
    
    def change_language(self, language):
        """Смена языка"""
        if self.assistant:
            self.assistant.set_language(language)
            self.lang_label.config(text=f"🌍 Язык: {language.upper()}")
            
            if language == "ru":
                self.status_label.config(text="Статус: Готов")
                self.start_btn.config(text="🎤 Начать слушать")
                self.stop_btn.config(text="⏹ Остановить")
                self.test_voice_btn.config(text="🗣️ Тест голоса")
                self.test_mic_btn.config(text="🎧 Тест микрофона")
            else:
                self.status_label.config(text="Status: Ready")
                self.start_btn.config(text="🎤 Start Listening")
                self.stop_btn.config(text="⏹ Stop")
                self.test_voice_btn.config(text="🗣️ Test Voice")
                self.test_mic_btn.config(text="🎧 Test Microphone")
    
    def start_listening(self):
        if not self.assistant:
            self.log_message("Ассистент не инициализирован", "SYSTEM")
            return
        
        if not self.assistant.recognizer:
            self.log_message("Микрофон недоступен", "SYSTEM")
            messagebox.showerror("Ошибка", "Микрофон недоступен")
            return
        
        if not self.assistant.is_listening:
            self.assistant.is_listening = True
            self.status_label.config(text="Слушает..." if self.assistant.current_language == "ru" else "Listening...")
            self.log_message("Прослушивание активировано", "SYSTEM")
            
            if self.assistant.current_language == "ru":
                self.assistant.speak("Включено прослушивание. Скажите 'Джарвис'.")
            else:
                self.assistant.speak("Listening activated. Say 'Jarvis'.")
            
            thread = threading.Thread(target=self.listen_loop)
            thread.daemon = True
            thread.start()
    
    def stop_listening(self):
        if self.assistant:
            self.assistant.is_listening = False
            self.status_label.config(text="Остановлен" if self.assistant.current_language == "ru" else "Stopped")
            self.log_message("Прослушивание остановлено", "SYSTEM")
            
            if self.assistant.current_language == "ru":
                self.assistant.speak("Прослушивание отключено.")
            else:
                self.assistant.speak("Listening deactivated.")
    
    def listen_loop(self):
        """Цикл прослушивания"""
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
                        
                        response = self.assistant.process_command(text)
                        
                    except Exception as e:
                        if "timeout" not in str(e).lower():
                            pass
                        
        except Exception as e:
            self.log_message(f"Ошибка микрофона: {e}", "SYSTEM")
            if self.assistant:
                self.assistant.is_listening = False
            self.status_label.config(text="Ошибка" if self.assistant.current_language == "ru" else "Error")
    
    def test_command(self):
        """Тест команды из поля ввода"""
        if not self.assistant:
            self.log_message("Ассистент не инициализирован", "SYSTEM")
            return
            
        command = self.command_entry.get()
        if command:
            self.log_message(command, "ВЫ (тест)")
            response = self.assistant.process_command(command)
            if response:
                self.log_message(response, "JARVIS")
    
    def test_voice(self):
        """Тест голоса"""
        if self.assistant:
            if self.assistant.current_language == "ru":
                self.assistant.speak("Тест голосовой системы. Раз, два, три. Тест завершен.")
                self.log_message("Тест голоса выполнен", "SYSTEM")
            else:
                self.assistant.speak("Voice system test. One, two, three. Test completed.")
                self.log_message("Voice test completed", "SYSTEM")
    
    def test_microphone(self):
        """Тест микрофона"""
        if not self.assistant or not self.assistant.recognizer:
            self.log_message("Микрофон недоступен", "SYSTEM")
            return
        
        self.log_message("Тестирование микрофона...", "SYSTEM")
        
        if self.assistant.current_language == "ru":
            self.assistant.speak("Тестирование микрофона. Скажите что-нибудь.")
        else:
            self.assistant.speak("Testing microphone. Say something.")
        
        def test_record():
            try:
                with self.assistant.microphone as source:
                    audio = self.assistant.recognizer.listen(source, timeout=3, phrase_time_limit=3)
                    text = self.assistant.recognizer.recognize_google(audio, language="ru-RU")
                    self.log_message(f"Распознано: {text}", "SYSTEM")
                    
                    if self.assistant.current_language == "ru":
                        self.assistant.speak(f"Распознано: {text}. Микрофон работает нормально.")
                    else:
                        self.assistant.speak(f"Recognized: {text}. Microphone working properly.")
            except Exception as e:
                self.log_message(f"Ошибка теста: {e}", "SYSTEM")
                if self.assistant.current_language == "ru":
                    self.assistant.speak("Не удалось записать звук. Проверьте микрофон.")
                else:
                    self.assistant.speak("Failed to record sound. Check microphone.")
        
        threading.Thread(target=test_record, daemon=True).start()

# ========== ЗАПУСК ПРИЛОЖЕНИЯ ==========
def main():
    try:
        root = tk.Tk()
        app = SimpleJarvisGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"\n❌ Ошибка запуска: {e}")
        print("\nУбедитесь что установлены все зависимости:")
        print("pip install pyttsx3 SpeechRecognition pygame pyaudio edge-tts")
        input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()