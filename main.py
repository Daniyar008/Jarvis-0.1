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
warnings.filterwarnings("ignore")

# ========== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ==========
PYAUDIO_AVAILABLE = False
SPEECHRECOGNITION_AVAILABLE = False
PYTTSX3_AVAILABLE = False

# ========== ПОПЫТКА ИМПОРТА PYAUDIO ==========
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
    print("PyAudio успешно импортирован")
except ImportError as e:
    print(f"PyAudio не установлен: {e}")
    PYAUDIO_AVAILABLE = False

# ========== ПОПЫТКА ИМПОРТА SPEECH_RECOGNITION ==========
try:
    import speech_recognition as sr
    SPEECHRECOGNITION_AVAILABLE = True
    print("SpeechRecognition успешно импортирован")
except ImportError as e:
    print(f"SpeechRecognition не установлен: {e}")
    SPEECHRECOGNITION_AVAILABLE = False

# ========== ПОПЫТКА ИМПОРТА PYTTSX3 ==========
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
    print("pyttsx3 успешно импортирован")
except ImportError as e:
    print(f"pyttsx3 не установлен: {e}")
    PYTTSX3_AVAILABLE = False


class VoiceAssistant:
    def __init__(self):
        self.engine = None
        self.recognizer = None
        self.microphone = None
        self.is_listening = False
        self.commands = {}
        self.current_voice = 0
        self.voices = []
        
        # Инициализация TTS (текст в речь)
        if PYTTSX3_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.setup_voices()
                print("Голосовой движок инициализирован")
            except Exception as e:
                print(f"Ошибка инициализации TTS: {e}")
        else:
            print("Предупреждение: pyttsx3 недоступен, голосовой вывод отключен")
        
        # Инициализация распознавания речи
        if SPEECHRECOGNITION_AVAILABLE and PYAUDIO_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                print("Распознавание речи инициализировано")
            except Exception as e:
                print(f"Ошибка инициализации распознавания речи: {e}")
                self.recognizer = None
                self.microphone = None
        else:
            print("Предупреждение: Распознавание речи недоступно")
            if not SPEECHRECOGNITION_AVAILABLE:
                print("  - SpeechRecognition не установлен")
            if not PYAUDIO_AVAILABLE:
                print("  - PyAudio не установлен")
        
        self.load_commands()
            
    def setup_voices(self):
        """Настройка доступных голосов"""
        if self.engine:
            try:
                voices = self.engine.getProperty('voices')
                self.voices = voices if voices else []
                if self.voices:
                    self.engine.setProperty('voice', self.voices[0].id)
                    print(f"Найдено {len(self.voices)} голосов")
            except Exception as e:
                print(f"Ошибка получения голосов: {e}")
                self.voices = []
            
    def change_voice(self, voice_id):
        """Смена голоса"""
        if self.engine and voice_id < len(self.voices):
            self.engine.setProperty('voice', self.voices[voice_id].id)
            self.current_voice = voice_id
            
    def speak(self, text):
        """Произнести текст"""
        if not self.engine:
            print(f"TTS недоступен. Текст для произношения: {text}")
            return
            
        def _speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"Ошибка синтеза речи: {e}")
            
        thread = threading.Thread(target=_speak)
        thread.daemon = True
        thread.start()
        
    def load_commands(self):
        """Загрузка команд из файла"""
        try:
            if os.path.exists('commands.json'):
                with open('commands.json', 'r', encoding='utf-8') as f:
                    self.commands = json.load(f)
                print(f"Загружено {len(self.commands)} команд из файла")
            else:
                self.create_default_commands()
        except Exception as e:
            print(f"Ошибка загрузки команд: {e}")
            self.create_default_commands()
            
    def create_default_commands(self):
        """Создание стандартных команд"""
        self.commands = {
            "привет": {"action": "say", "params": "Привет, сэр. Чем могу помочь?"},
            "как дела": {"action": "say", "params": "Всё функционирует в штатном режиме, сэр."},
            "время": {"action": "time", "params": ""},
            "дата": {"action": "date", "params": ""},
            "открой яндекс": {"action": "open_url", "params": "https://yandex.ru"},
            "открой браузер": {"action": "open_url", "params": "https://google.com"},
            "открой гитхаб": {"action": "open_url", "params": "https://github.com"},
            "запусти калькулятор": {"action": "run_program", "params": "calc.exe"},
            "запусти блокнот": {"action": "run_program", "params": "notepad.exe"},
            "запусти проводник": {"action": "run_program", "params": "explorer.exe"},
            "список команд": {"action": "say", "params": "Доступные команды: привет, как дела, время, дата, открой яндекс, открой браузер, запусти калькулятор"},
            "выключись": {"action": "say", "params": "До свидания, сэр."},
            "спасибо": {"action": "say", "params": "Всегда к вашим услугам, сэр."},
            "тест": {"action": "say", "params": "Тест пройден успешно, сэр."}
        }
        self.save_commands()
        print("Созданы команды по умолчанию")
            
    def save_commands(self):
        """Сохранение команд в файл"""
        try:
            with open('commands.json', 'w', encoding='utf-8') as f:
                json.dump(self.commands, f, ensure_ascii=False, indent=2)
            print("Команды сохранены в commands.json")
        except Exception as e:
            print(f"Ошибка сохранения команд: {e}")
            
    def add_command(self, keyword, action, params):
        """Добавление новой команды"""
        self.commands[keyword.lower()] = {"action": action, "params": params}
        self.save_commands()
        print(f"Добавлена команда: {keyword}")
        
    def remove_command(self, keyword):
        """Удаление команды"""
        if keyword.lower() in self.commands:
            del self.commands[keyword.lower()]
            self.save_commands()
            print(f"Удалена команда: {keyword}")
            return True
        return False
        
    def process_command(self, text):
        """Обработка команды"""
        text = text.lower()
        
        print(f"Обработка команды: {text}")
        
        # Поиск команды в тексте
        for command, data in self.commands.items():
            if command in text:
                print(f"Найдена команда: {command}")
                return self.execute_command(data["action"], data["params"])
                
        # Если команда не найдена
        return "Не понимаю команду, сэр. Повторите, пожалуйста."
        
    def execute_command(self, action, params):
        """Выполнение действия"""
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
                months = {
                    1: "января", 2: "февраля", 3: "марта", 4: "апреля",
                    5: "мая", 6: "июня", 7: "июля", 8: "августа",
                    9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
                }
                now = datetime.datetime.now()
                current_date = f"{now.day} {months.get(now.month)} {now.year} года"
                response = f"Сегодня {current_date}"
                self.speak(response)
                return response
                
            elif action == "open_url":
                try:
                    webbrowser.open(params)
                    response = f"Открываю {params}"
                    self.speak(response)
                    return response
                except Exception as e:
                    print(f"Ошибка открытия URL: {e}")
                    return f"Не удалось открыть {params}"
                    
            elif action == "run_program":
                try:
                    # Пробуем запустить разными способами
                    if os.path.exists(params):
                        subprocess.Popen(params, shell=True)
                    elif ' ' in params:
                        subprocess.Popen(params, shell=True)
                    else:
                        subprocess.run(params, shell=True)
                    
                    program_name = os.path.basename(params).split('.')[0]
                    response = f"Запускаю {program_name}"
                    self.speak(response)
                    return response
                except Exception as e:
                    print(f"Ошибка запуска программы: {e}")
                    return f"Не удалось запустить {params}"
                    
            elif action == "system_info":
                import platform
                system = platform.system()
                version = platform.version()
                response = f"Система: {system}, версия: {version}"
                self.speak(response)
                return response
                    
            return "Действие не распознано"
        except Exception as e:
            print(f"Ошибка выполнения команды: {e}")
            return f"Произошла ошибка: {str(e)}"
    
    def can_listen(self):
        """Проверка возможности слушать"""
        return self.recognizer is not None and self.microphone is not None and PYAUDIO_AVAILABLE


class JarvisGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S. - Ваш персональный ассистент")
        self.root.geometry("900x700")
        self.root.configure(bg='#0a0a1a')
        self.root.resizable(True, True)
        
        # Иконка приложения (если есть)
        try:
            if os.path.exists('jarvis_icon.ico'):
                self.root.iconbitmap('jarvis_icon.ico')
        except:
            pass
            
        self.assistant = VoiceAssistant()
        self.message_queue = queue.Queue()
        self.setup_ui()
        self.center_window()
        
        # Запуск проверки очереди сообщений
        self.check_queue()
        
        # Автоматическая загрузка
        self.root.after(1000, self.after_init)
        
    def after_init(self):
        """Действия после инициализации"""
        self.log_message("Система J.A.R.V.I.S. инициализирована", sender="SYSTEM")
        self.log_message(f"Загружено команд: {len(self.assistant.commands)}", sender="SYSTEM")
        
        # Проверка доступности функций
        if not PYTTSX3_AVAILABLE:
            self.log_message("ВНИМАНИЕ: pyttsx3 не установлен. Голосовой вывод отключен.", sender="SYSTEM", color='error')
            self.log_message("Установите: pip install pyttsx3", sender="SYSTEM")
            
        if not SPEECHRECOGNITION_AVAILABLE:
            self.log_message("ВНИМАНИЕ: SpeechRecognition не установлен. Распознавание речи отключено.", sender="SYSTEM", color='error')
            self.log_message("Установите: pip install SpeechRecognition", sender="SYSTEM")
            
        if not PYAUDIO_AVAILABLE:
            self.log_message("ВНИМАНИЕ: PyAudio не установлен. Голосовой ввод отключен.", sender="SYSTEM", color='error')
            self.log_message("Установите через pipwin: pip install pipwin && pipwin install pyaudio", sender="SYSTEM")
        
        self.update_status_labels()
            
    def update_status_labels(self):
        """Обновление статусных меток"""
        tts_status = "✅" if PYTTSX3_AVAILABLE else "❌"
        stt_status = "✅" if (SPEECHRECOGNITION_AVAILABLE and PYAUDIO_AVAILABLE) else "❌"
        
        if hasattr(self, 'tts_status_label'):
            self.tts_status_label.config(text=f"Голос: {tts_status}")
        if hasattr(self, 'stt_status_label'):
            self.stt_status_label.config(text=f"Микрофон: {stt_status}")
        
    def center_window(self):
        """Центрирование окна"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Создание кастомных стилей
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цветовая схема как в фильме
        bg_color = '#0a0a1a'
        fg_color = '#00ff00'
        accent_color = '#008800'
        
        style.configure('Jarvis.TFrame', background=bg_color)
        style.configure('Jarvis.TLabel', background=bg_color, foreground=fg_color, font=('Consolas', 10))
        style.configure('Jarvis.TButton', 
                       background='#003300', 
                       foreground=fg_color,
                       font=('Arial', 10, 'bold'),
                       borderwidth=1,
                       relief='raised')
        style.map('Jarvis.TButton',
                 background=[('active', '#005500'), ('pressed', '#001100')],
                 foreground=[('active', '#00ff00'), ('pressed', '#00aa00')])
        
        # Основной фрейм
        main_frame = ttk.Frame(self.root, style='Jarvis.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок с эффектом
        header_frame = ttk.Frame(main_frame, style='Jarvis.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(header_frame, text="J.A.R.V.I.S.", 
                              font=('Orbitron', 36, 'bold'), 
                              fg=fg_color, bg=bg_color)
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, 
                                 text="Just A Rather Very Intelligent System", 
                                 font=('Arial', 12, 'italic'), 
                                 fg='#00cc00', bg=bg_color)
        subtitle_label.pack()
        
        # Панель статуса
        self.status_frame = ttk.Frame(main_frame, style='Jarvis.TFrame')
        self.status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.status_label = tk.Label(self.status_frame, 
                                    text="⚡ Статус: Система загружена", 
                                    font=('Consolas', 11), 
                                    fg=fg_color, bg=bg_color)
        self.status_label.pack(side=tk.LEFT)
        
        # Статус модулей
        status_info_frame = ttk.Frame(self.status_frame, style='Jarvis.TFrame')
        status_info_frame.pack(side=tk.RIGHT)
        
        self.tts_status_label = tk.Label(status_info_frame,
                                        text="Голос: ⏳",
                                        font=('Consolas', 10),
                                        fg=fg_color, bg=bg_color)
        self.tts_status_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stt_status_label = tk.Label(status_info_frame,
                                        text="Микрофон: ⏳",
                                        font=('Consolas', 10),
                                        fg=fg_color, bg=bg_color)
        self.stt_status_label.pack(side=tk.LEFT)
        
        # Консоль для отображения сообщений
        console_frame = ttk.LabelFrame(main_frame, text=" Консоль системы ", 
                                      style='Jarvis.TFrame')
        console_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.console_text = scrolledtext.ScrolledText(console_frame, 
                                                     height=15,
                                                     bg='#001100',
                                                     fg=fg_color,
                                                     insertbackground=fg_color,
                                                     font=('Consolas', 10),
                                                     wrap=tk.WORD,
                                                     relief='sunken',
                                                     borderwidth=2)
        self.console_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Добавляем теги для цветов
        self.console_text.tag_config('system', foreground='#00ffff')
        self.console_text.tag_config('user', foreground='#ffff00')
        self.console_text.tag_config('jarvis', foreground='#00ff00')
        self.console_text.tag_config('error', foreground='#ff0000')
        self.console_text.tag_config('warning', foreground='#ffaa00')
        
        # Панель управления
        control_frame = ttk.LabelFrame(main_frame, text=" Управление ", 
                                      style='Jarvis.TFrame')
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Кнопки управления в сетке
        buttons = [
            ("▶ Запуск прослушивания", self.start_listening, 0, 0),
            ("⏹ Остановить", self.stop_listening, 0, 1),
            ("🗣️ Тест голоса", self.test_speech, 0, 2),
            ("⚙ Команды", self.open_commands_window, 1, 0),
            ("🔊 Голос", self.open_voice_window, 1, 1),
            ("❓ Помощь", self.show_help, 1, 2),
            ("🚪 Выход", self.root.quit, 2, 1)
        ]
        
        for text, command, row, col in buttons:
            btn = ttk.Button(control_frame, text=text, 
                           style='Jarvis.TButton', 
                           command=command)
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='ew')
            control_frame.grid_columnconfigure(col, weight=1)
        
        # Делаем кнопку прослушивания неактивной если микрофон недоступен
        if not self.assistant.can_listen():
            for child in control_frame.winfo_children():
                if isinstance(child, ttk.Button) and "прослушивания" in child.cget('text'):
                    child.config(state='disabled')
                    break
        
        # Панель тестирования
        test_frame = ttk.LabelFrame(main_frame, text=" Тестовая панель ", 
                                   style='Jarvis.TFrame')
        test_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(test_frame, text="Введите команду:", 
                fg=fg_color, bg=bg_color, font=('Arial', 10)).pack(side=tk.LEFT, padx=(10, 5))
        
        self.test_entry = ttk.Entry(test_frame, font=('Arial', 10), width=50)
        self.test_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.test_entry.bind('<Return>', lambda e: self.test_command())
        self.test_entry.insert(0, "привет")
        
        btn_test = ttk.Button(test_frame, text="Отправить", 
                             style='Jarvis.TButton', command=self.test_command)
        btn_test.pack(side=tk.LEFT, padx=(5, 10))
        
        # Подсказка внизу
        hint_label = tk.Label(main_frame, 
                             text="💡 Подсказка: Введите команду выше и нажмите Enter",
                             font=('Arial', 9, 'italic'),
                             fg='#888888', bg=bg_color)
        hint_label.pack()
        
    def log_message(self, message, sender="JARVIS", color='normal'):
        """Добавление сообщения в консоль"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {sender}: {message}\n"
        
        self.console_text.insert(tk.END, formatted_message)
        
        # Применяем цветовую схему
        line_start = f"end-{len(formatted_message.split(chr(10)))}c"
        line_end = "end"
        
        if sender == "SYSTEM":
            self.console_text.tag_add('system', line_start, line_end)
        elif sender == "Вы" or sender == "USER":
            self.console_text.tag_add('user', line_start, line_end)
        elif sender == "JARVIS":
            self.console_text.tag_add('jarvis', line_start, line_end)
        elif color == 'error':
            self.console_text.tag_add('error', line_start, line_end)
        elif color == 'warning':
            self.console_text.tag_add('warning', line_start, line_end)
            
        self.console_text.see(tk.END)
        
        # Ограничение размера консоли
        lines = int(self.console_text.index('end-1c').split('.')[0])
        if lines > 100:
            self.console_text.delete(1.0, f"{lines-50}.0")
            
    def check_queue(self):
        """Проверка очереди сообщений"""
        try:
            while True:
                message = self.message_queue.get_nowait()
                if message['type'] == 'log':
                    self.log_message(message['message'], 
                                   message.get('sender', 'JARVIS'),
                                   message.get('color', 'normal'))
                elif message['type'] == 'status':
                    self.status_label.config(text=f"⚡ Статус: {message['message']}")
        except queue.Empty:
            pass
            
        self.root.after(100, self.check_queue)
        
    def start_listening(self):
        """Запуск прослушивания"""
        if not self.assistant.can_listen():
            self.log_message("Голосовой ввод недоступен. Проверьте установку PyAudio и SpeechRecognition", 
                           sender="SYSTEM", color='error')
            return
            
        if not self.assistant.is_listening:
            self.assistant.is_listening = True
            self.message_queue.put({'type': 'status', 'message': 'Прослушивание...'})
            self.log_message("Активирован режим прослушивания", sender="SYSTEM")
            self.assistant.speak("Готов к работе, сэр.")
            
            # Запуск потока для прослушивания
            thread = threading.Thread(target=self.listen_loop)
            thread.daemon = True
            thread.start()
            
    def stop_listening(self):
        """Остановка прослушивания"""
        self.assistant.is_listening = False
        self.message_queue.put({'type': 'status', 'message': 'Ожидание команды'})
        self.log_message("Режим прослушивания отключен", sender="SYSTEM")
        
    def listen_loop(self):
        """Цикл прослушивания"""
        try:
            with self.assistant.microphone as source:
                self.assistant.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                while self.assistant.is_listening:
                    try:
                        self.message_queue.put({'type': 'status', 'message': 'Слушаю...'})
                        audio = self.assistant.recognizer.listen(source, timeout=3, phrase_time_limit=5)
                        
                        self.message_queue.put({'type': 'status', 'message': 'Распознаю...'})
                        text = self.assistant.recognizer.recognize_google(audio, language="ru-RU")
                        
                        self.message_queue.put({
                            'type': 'log',
                            'message': text,
                            'sender': 'Вы',
                            'color': 'normal'
                        })
                        
                        response = self.assistant.process_command(text)
                        self.message_queue.put({
                            'type': 'log',
                            'message': response,
                            'sender': 'JARVIS',
                            'color': 'normal'
                        })
                        
                        self.message_queue.put({'type': 'status', 'message': 'Прослушивание...'})
                        
                    except sr.WaitTimeoutError:
                        continue
                    except sr.UnknownValueError:
                        self.message_queue.put({'type': 'status', 'message': 'Не распознано'})
                        time.sleep(0.5)
                    except sr.RequestError as e:
                        self.message_queue.put({
                            'type': 'log',
                            'message': f"Ошибка сети: {str(e)}",
                            'sender': 'SYSTEM',
                            'color': 'error'
                        })
                    except Exception as e:
                        self.message_queue.put({
                            'type': 'log',
                            'message': f"Ошибка: {str(e)}",
                            'sender': 'SYSTEM',
                            'color': 'error'
                        })
        except Exception as e:
            self.message_queue.put({
                'type': 'log',
                'message': f"Ошибка микрофона: {str(e)}",
                'sender': 'SYSTEM',
                'color': 'error'
            })
            self.assistant.is_listening = False
            self.message_queue.put({'type': 'status', 'message': 'Ошибка микрофона'})
                    
    def test_command(self):
        """Тестирование команды"""
        command = self.test_entry.get()
        if command:
            self.test_entry.delete(0, tk.END)
            self.log_message(command, sender="Вы")
            response = self.assistant.process_command(command)
            self.log_message(response, sender="JARVIS")
            
    def test_speech(self):
        """Тест голоса"""
        if self.assistant.engine:
            self.assistant.speak("Тестирование голосового модуля. Система функционирует нормально.")
            self.log_message("Тест голоса выполнен", sender="SYSTEM")
        else:
            self.log_message("Голосовой движок недоступен", sender="SYSTEM", color='error')
        
    def open_commands_window(self):
        """Открытие окна управления командами"""
        CommandsWindow(self)
        
    def open_voice_window(self):
        """Открытие окна настройки голоса"""
        if self.assistant.engine:
            VoiceWindow(self)
        else:
            self.log_message("Голосовой движок недоступен", sender="SYSTEM", color='error')
            messagebox.showerror("Ошибка", "Голосовой движок недоступен. Установите pyttsx3.")
        
    def show_help(self):
        """Показать справку"""
        help_text = """
        J.A.R.V.I.S. - Голосовой ассистент
        
        Основные функции:
        1. Голосовое управление (требуется микрофон и PyAudio)
        2. Текстовые команды
        3. Настройка пользовательских команд
        4. Смена голоса
        
        Базовые команды:
        - "Привет" - Приветствие
        - "Время" - Текущее время
        - "Дата" - Текущая дата
        - "Открой Яндекс" - Открыть Яндекс
        - "Запусти калькулятор" - Запустить калькулятор
        - "Список команд" - Показать доступные команды
        
        Установка недостающих компонентов:
        1. pip install pyttsx3
        2. pip install SpeechRecognition
        3. pip install pipwin
        4. pipwin install pyaudio
        
        Для добавления своих команд используйте меню "Команды".
        """
        messagebox.showinfo("Справка", help_text)
        
    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


class CommandsWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent.root)
        self.window.title("Управление командами")
        self.window.geometry("800x600")
        self.window.configure(bg='#0a0a1a')
        self.window.resizable(True, True)
        
        self.setup_ui()
        self.load_commands_list()
        
    def setup_ui(self):
        """Настройка UI окна команд"""
        main_frame = ttk.Frame(self.window, style='Jarvis.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="⚙ Управление командами", 
                              font=('Arial', 16, 'bold'), 
                              fg='#00ff00', bg='#0a0a1a')
        title_label.pack(pady=(0, 20))
        
        # Список команд
        list_frame = ttk.LabelFrame(main_frame, text=" Доступные команды ", 
                                   style='Jarvis.TFrame')
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.commands_listbox = tk.Listbox(list_frame, 
                                          bg='#001100',
                                          fg='#00ff00',
                                          font=('Consolas', 10),
                                          selectbackground='#005500',
                                          height=15)
        self.commands_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        scrollbar = tk.Scrollbar(list_frame, command=self.commands_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.commands_listbox.config(yscrollcommand=scrollbar.set)
        
        # Панель добавления команды
        add_frame = ttk.LabelFrame(main_frame, text=" Добавить новую команду ", 
                                  style='Jarvis.TFrame')
        add_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Сетка для полей ввода
        tk.Label(add_frame, text="Ключевое слово:", 
                fg='#00ff00', bg='#0a0a1a').grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.keyword_entry = ttk.Entry(add_frame, width=30, font=('Arial', 10))
        self.keyword_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        
        tk.Label(add_frame, text="Действие:", 
                fg='#00ff00', bg='#0a0a1a').grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        
        # Выпадающий список действий с примерами
        self.action_var = tk.StringVar()
        self.action_combo = ttk.Combobox(add_frame, 
                                        textvariable=self.action_var,
                                        values=[
                                            'say - Произнести текст',
                                            'open_url - Открыть сайт',
                                            'run_program - Запустить программу',
                                            'time - Сказать время',
                                            'date - Сказать дату'
                                        ],
                                        width=28,
                                        font=('Arial', 10))
        self.action_combo.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        self.action_combo.set('say - Произнести текст')
        self.action_combo.bind('<<ComboboxSelected>>', self.on_action_select)
        
        tk.Label(add_frame, text="Параметры:", 
                fg='#00ff00', bg='#0a0a1a').grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        self.params_entry = ttk.Entry(add_frame, width=30, font=('Arial', 10))
        self.params_entry.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        
        # Примеры
        tk.Label(add_frame, text="Примеры:", 
                fg='#888888', bg='#0a0a1a').grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        examples_label = tk.Label(add_frame, 
                                 text="say: Привет\nopen_url: https://yandex.ru\nrun_program: notepad.exe",
                                 fg='#888888', 
                                 bg='#0a0a1a',
                                 justify=tk.LEFT)
        examples_label.grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Кнопки
        btn_frame = ttk.Frame(main_frame, style='Jarvis.TFrame')
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="➕ Добавить команду", 
                  style='Jarvis.TButton', 
                  command=self.add_command).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="➖ Удалить выбранную", 
                  style='Jarvis.TButton', 
                  command=self.remove_selected_command).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="🔄 Обновить список", 
                  style='Jarvis.TButton', 
                  command=self.load_commands_list).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="🚪 Закрыть", 
                  style='Jarvis.TButton', 
                  command=self.window.destroy).pack(side=tk.RIGHT)
        
    def on_action_select(self, event):
        """Обработка выбора действия"""
        action = self.action_combo.get()
        if 'say' in action:
            self.params_entry.delete(0, tk.END)
            self.params_entry.insert(0, "Текст для произношения")
        elif 'open_url' in action:
            self.params_entry.delete(0, tk.END)
            self.params_entry.insert(0, "https://")
        elif 'run_program' in action:
            self.params_entry.delete(0, tk.END)
            self.params_entry.insert(0, "Имя программы или путь")
            
    def load_commands_list(self):
        """Загрузка списка команд"""
        self.commands_listbox.delete(0, tk.END)
        for keyword, data in self.parent.assistant.commands.items():
            display_text = f"{keyword} → {data['action']}: {data['params'][:50]}"
            self.commands_listbox.insert(tk.END, display_text)
            
    def add_command(self):
        """Добавление новой команды"""
        keyword = self.keyword_entry.get().strip()
        action_full = self.action_combo.get().strip()
        params = self.params_entry.get().strip()
        
        # Извлекаем действие из строки
        action = action_full.split(' - ')[0].strip()
        
        if keyword and action and params:
            self.parent.assistant.add_command(keyword, action, params)
            self.load_commands_list()
            self.keyword_entry.delete(0, tk.END)
            self.params_entry.delete(0, tk.END)
            messagebox.showinfo("Успех", f"Команда '{keyword}' добавлена!")
            self.parent.log_message(f"Добавлена команда: {keyword}", sender="SYSTEM")
        else:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            
    def remove_selected_command(self):
        """Удаление выбранной команды"""
        selection = self.commands_listbox.curselection()
        if selection:
            item = self.commands_listbox.get(selection[0])
            keyword = item.split(' → ')[0]
            
            if messagebox.askyesno("Подтверждение", f"Удалить команду '{keyword}'?"):
                if self.parent.assistant.remove_command(keyword):
                    self.load_commands_list()
                    messagebox.showinfo("Успех", "Команда удалена!")
                    self.parent.log_message(f"Удалена команда: {keyword}", sender="SYSTEM")
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить команду!")
        else:
            messagebox.showwarning("Ошибка", "Выберите команду для удаления!")


class VoiceWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent.root)
        self.window.title("Настройки голоса")
        self.window.geometry("500x400")
        self.window.configure(bg='#0a0a1a')
        
        self.setup_ui()
        
    def setup_ui(self):
        """Настройка UI окна голоса"""
        main_frame = ttk.Frame(self.window, style='Jarvis.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text="🔊 Настройки голоса", 
                              font=('Arial', 16, 'bold'), 
                              fg='#00ff00', bg='#0a0a1a')
        title_label.pack(pady=(0, 20))
        
        # Выбор голоса
        voice_frame = ttk.LabelFrame(main_frame, text=" Доступные голоса ", 
                                    style='Jarvis.TFrame')
        voice_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.voice_var = tk.IntVar(value=self.parent.assistant.current_voice)
        
        if not self.parent.assistant.voices:
            tk.Label(voice_frame, text="Голоса не найдены", 
                    fg='#ff0000', bg='#0a0a1a').pack(pady=10)
        else:
            for i, voice in enumerate(self.parent.assistant.voices):
                name = voice.name.split('\\')[-1]
                rb = tk.Radiobutton(voice_frame, 
                                   text=f"{i}: {name}",
                                   variable=self.voice_var,
                                   value=i,
                                   command=self.change_voice,
                                   bg='#0a0a1a',
                                   fg='#00ff00',
                                   selectcolor='#001100',
                                   activebackground='#0a0a1a',
                                   activeforeground='#00ff00')
                rb.pack(anchor=tk.W, padx=10, pady=2)
                
        # Настройка скорости
        speed_frame = ttk.LabelFrame(main_frame, text=" Параметры речи ", 
                                    style='Jarvis.TFrame')
        speed_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(speed_frame, text="Скорость речи:", 
                fg='#00ff00', bg='#0a0a1a').pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        self.speed_scale = tk.Scale(speed_frame, 
                                   from_=100, to=300,
                                   orient=tk.HORIZONTAL,
                                   length=400,
                                   bg='#0a0a1a',
                                   fg='#00ff00',
                                   troughcolor='#001100',
                                   highlightbackground='#0a0a1a',
                                   sliderrelief='raised')
        
        if self.parent.assistant.engine:
            current_rate = self.parent.assistant.engine.getProperty('rate')
            if current_rate:
                self.speed_scale.set(int(current_rate))
            else:
                self.speed_scale.set(200)
        else:
            self.speed_scale.set(200)
            self.speed_scale.config(state='disabled')
            
        self.speed_scale.pack(padx=10, pady=(0, 10))
        self.speed_scale.bind('<ButtonRelease-1>', self.change_speed)
        
        # Кнопка теста
        btn_frame = ttk.Frame(main_frame, style='Jarvis.TFrame')
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="🗣️ Тест голоса", 
                  style='Jarvis.TButton', 
                  command=self.test_voice).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="💾 Применить", 
                  style='Jarvis.TButton', 
                  command=self.apply_settings).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="🚪 Закрыть", 
                  style='Jarvis.TButton', 
                  command=self.window.destroy).pack(side=tk.RIGHT)
                  
    def change_voice(self):
        """Изменение голоса"""
        voice_id = self.voice_var.get()
        self.parent.assistant.change_voice(voice_id)
        
    def change_speed(self, event):
        """Изменение скорости речи"""
        speed = self.speed_scale.get()
        if self.parent.assistant.engine:
            self.parent.assistant.engine.setProperty('rate', speed)
        
    def test_voice(self):
        """Тестирование голоса"""
        if self.parent.assistant.engine:
            self.parent.assistant.speak("Тестирование голосового модуля. Система функционирует нормально.")
        else:
            messagebox.showerror("Ошибка", "Голосовой движок недоступен")
        
    def apply_settings(self):
        """Применить настройки"""
        self.change_voice()
        self.parent.log_message("Настройки голоса применены", sender="SYSTEM")
        messagebox.showinfo("Успех", "Настройки применены!")


def main():
    """Основная функция"""
    print("=" * 50)
    print("Запуск J.A.R.V.I.S. - Голосовой ассистент")
    print("=" * 50)
    
    print("\nПроверка зависимостей:")
    print(f"  - PyAudio: {'✓ Доступен' if PYAUDIO_AVAILABLE else '✗ Недоступен'}")
    print(f"  - SpeechRecognition: {'✓ Доступен' if SPEECHRECOGNITION_AVAILABLE else '✗ Недоступен'}")
    print(f"  - pyttsx3: {'✓ Доступен' if PYTTSX3_AVAILABLE else '✗ Недоступен'}")
    
    if not PYTTSX3_AVAILABLE:
        print("\n⚠️  ВНИМАНИЕ: pyttsx3 не установлен!")
        print("   Установите: pip install pyttsx3")
    
    if not PYAUDIO_AVAILABLE:
        print("\n⚠️  ВНИМАНИЕ: PyAudio не установлен!")
        print("   Установите через pipwin:")
        print("   1. pip install pipwin")
        print("   2. pipwin install pyaudio")
    
    print("\n" + "=" * 50)
    print("Запуск графического интерфейса...")
    
    try:
        app = JarvisGUI()
        app.run()
    except Exception as e:
        print(f"\n❌ Ошибка запуска приложения: {e}")
        print("\nПопробуйте установить зависимости:")
        print("pip install pyttsx3 SpeechRecognition pillow")
        input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    main()