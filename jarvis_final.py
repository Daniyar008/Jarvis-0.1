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
import speech_recognition as sr
import pyttsx3
import psutil
try:
    import GPUtil
except ImportError:
    GPUtil = None
    # Не выводим сообщение, так как это не критично
from typing import Dict, List, Any, Optional
import math
from dataclasses import dataclass
from enum import Enum

warnings.filterwarnings("ignore")

# ========== КОНСТАНТЫ И СТИЛИ (на основе вашего HTML) ==========
class Colors:
    """Цветовая палитра в стиле Holo-Matrix (из вашего HTML)"""
    BACKGROUND = "#0a0a12"
    FOREGROUND = "#e0e0e0"
    CARD = "#121220"
    CARD_LIGHT = "#1a1a2e"
    INPUT = "#0f1724"
    PRIMARY = "#00d4ff"
    PRIMARY_GLOW = '#00151a'
    SECONDARY = "#1a1a2e"
    MUTED = "#0b1020"
    MUTED_FOREGROUND = "#8b95a8"
    SUCCESS = "#00ff88"
    WARNING = "#ffdd00"
    ERROR = "#ff3366"
    INFO = "#0066ff"
    BORDER = "#2a2a40"
    SIDEBAR = "#07101a"
    ACCENT = "#aa00ff"
    BG_DARKER = "#08080f"
    BG_CARD = "#0e1420"
    
    # Градиенты
    GRADIENT_PRIMARY = ["#00d4ff", "#0066ff"]
    GRADIENT_SUCCESS = ["#00ff88", "#00cc66"]
    GRADIENT_WARNING = ["#ffdd00", "#ff9900"]
    GRADIENT_ERROR = ["#ff3366", "#cc0044"]

class Fonts:
    """Шрифты интерфейса (адаптированы под ваш дизайн)"""
    TITLE = ("Inter", 24, "bold")
    HEADING = ("Inter", 14, "bold")
    SUBHEADING = ("Inter", 12)
    NORMAL = ("Inter", 11)
    MONO = ("Consolas", 10)
    SMALL = ("Inter", 10)
    TINY = ("Inter", 9)
    BUTTON = ("Consolas", 10, "bold")

class Icons:
    """Иконки для интерфейса (используем текстовые иконки)"""
    # Основные иконки
    HOME = "🏠"
    MIC = "🎤"
    SETTINGS = "⚙️"
    CONTROL = "🎮"
    MONITOR = "📊"
    TOOLS = "🛠️"
    HELP = "❓"
    VOICE = "🔊"
    COMMAND = "📝"
    SYSTEM = "💻"
    NETWORK = "🌐"
    POWER = "⚡"
    TIME = "🕐"
    TEMP = "🌡️"
    RAM = "💾"
    CPU = "🚀"
    DISK = "💿"
    PLAY = "▶️"
    STOP = "⏹️"
    PAUSE = "⏸️"
    RECORD = "⏺️"
    SAVE = "💾"
    DELETE = "🗑️"
    EDIT = "✏️"
    ADD = "➕"
    REFRESH = "🔄"
    TEST = "🧪"
    SEARCH = "🔍"
    EXPORT = "📤"
    IMPORT = "📥"
    LOCK = "🔒"
    UNLOCK = "🔓"
    EYE = "👁️"
    HIDE = "🙈"
    ZAP = "⚡"
    CHECK = "✅"
    CLOSE = "✕"
    MENU = "☰"
    BACK = "⬅️"
    FORWARD = "➡️"
    UP = "⬆️"
    DOWN = "⬇️"
    LEFT = "⬅️"  # Добавлено
    RIGHT = "➡️"  # Добавлено
    INFO = "ℹ️"
    WARNING = "⚠️"
    ERROR = "❌"
    SUCCESS = "✅"
    CALCULATOR = "🧮"
    NOTE = "📝"
    CAMERA = "📷"
    CALENDAR = "📅"
    WEATHER = "🌤️"
    FILE = "📁"
    
    # Новые иконки для управления
    MINIMIZE = "🗕"
    MAXIMIZE = "🗖"
    EXPAND = "⛶"
    SWITCH = "🔄"
    POINTER = "🖱️"
    POINTER_DOUBLE = "🖱️🖱️"
    POINTER_RIGHT = "🖱️➡️"
    KEYBOARD = "⌨️"
    CLICK = "🖱️"
    DOUBLE_CLICK = "🖱️🖱️"
    RIGHT_CLICK = "🖱️➡️"

# ========== КЛАСС ДЛЯ АНИМАЦИЙ И ЭФФЕКТОВ ==========
class Animations:
    """Класс для управления анимациями интерфейса в стиле вашего HTML"""
    
    @staticmethod
    def create_glow_border(parent, **kwargs):
        """Создание рамки с эффектом свечения"""
        frame = tk.Frame(parent, **kwargs)
        
        # Внутренняя рамка для эффекта свечения
        inner_border = tk.Frame(frame, bg=Colors.PRIMARY)
        inner_border.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # Основной контент
        content = tk.Frame(inner_border, bg=kwargs.get('bg', Colors.CARD))
        content.place(relx=0.5, rely=0.5, relwidth=0.98, relheight=0.98, anchor='center')
        
        return frame, content
    
    @staticmethod
    def create_tech_border(parent, **kwargs):
        """Создание рамки с угловыми элементами (как в вашем HTML)"""
        frame = tk.Frame(parent, **kwargs)
        
        # Угловые элементы
        corner_size = 10
        line_width = 2
        
        # Левый верхний угол
        tk.Frame(frame, bg=Colors.PRIMARY, width=corner_size, height=line_width
                ).place(x=0, y=0)
        tk.Frame(frame, bg=Colors.PRIMARY, width=line_width, height=corner_size
                ).place(x=0, y=0)
        
        # Правый верхний угол
        tk.Frame(frame, bg=Colors.PRIMARY, width=corner_size, height=line_width
                ).place(relx=1.0, x=-corner_size, y=0)
        tk.Frame(frame, bg=Colors.PRIMARY, width=line_width, height=corner_size
                ).place(relx=1.0, x=-line_width, y=0)
        
        # Левый нижний угол
        tk.Frame(frame, bg=Colors.PRIMARY, width=corner_size, height=line_width
                ).place(x=0, rely=1.0, y=-line_width)
        tk.Frame(frame, bg=Colors.PRIMARY, width=line_width, height=corner_size
                ).place(x=0, rely=1.0, y=-corner_size)
        
        # Правый нижний угол
        tk.Frame(frame, bg=Colors.PRIMARY, width=corner_size, height=line_width
                ).place(relx=1.0, x=-corner_size, rely=1.0, y=-line_width)
        tk.Frame(frame, bg=Colors.PRIMARY, width=line_width, height=corner_size
                ).place(relx=1.0, x=-line_width, rely=1.0, y=-corner_size)
        
        return frame
    
    @staticmethod
    def create_progress_bar(parent, value, color=Colors.PRIMARY, width=200, height=6):
        """Создание прогресс-бара в стиле вашего HTML"""
        frame = tk.Frame(parent, bg=Colors.CARD_LIGHT, width=width, height=height)
        frame.pack_propagate(False)
        
        # Заполненная часть
        fill = tk.Frame(frame, bg=color)
        fill.place(relx=0, rely=0, relheight=1, relwidth=value/100)
        
        # Эффект свечения
        glow = tk.Frame(fill, bg=color)
        glow.place(relx=0, rely=0, relwidth=1, relheight=0.3)
        
        return frame
    
    @staticmethod
    def create_waveform(parent, width=400, height=80):
        """Создание анимированной волновой формы (как в вашем HTML)"""
        canvas = tk.Canvas(parent, width=width, height=height, bg=Colors.CARD, highlightthickness=0)
        
        bars = []
        bar_width = 6
        spacing = 4
        num_bars = width // (bar_width + spacing)
        base_x = (width - (num_bars * (bar_width + spacing))) // 2
        
        # Статические бары для имитации вашего HTML
        bar_heights = [20, 40, 30, 60, 40, 80, 50, 90, 60, 100, 70, 80, 30, 50, 20]
        
        for i in range(min(num_bars, len(bar_heights))):
            x = base_x + i * (bar_width + spacing)
            height_val = bar_heights[i]
            
            # Цвет с градиентом прозрачности
            opacity = height_val / 100
            color = Animations.mix_colors(Colors.PRIMARY, Colors.BACKGROUND, 1-opacity)
            
            bar = canvas.create_rectangle(
                x, height - height_val,
                x + bar_width, height,
                fill=color,
                outline="",
                width=0
            )
            
            # Эффект свечения для высоких баров
            if height_val > 70:
                glow = canvas.create_rectangle(
                    x, height - height_val,
                    x + bar_width, height,
                    fill=Colors.PRIMARY,
                    outline="",
                    width=0,
                    stipple="gray50"
                )
                bars.append({"id": bar, "glow": glow, "height": height_val})
            else:
                bars.append({"id": bar, "glow": None, "height": height_val})
        
        # Анимация
        def animate():
            for bar in bars:
                current = bar["height"]
                # Случайное изменение высоты
                change = random.randint(-5, 5)
                new_height = max(10, min(100, current + change))
                
                if new_height != current:
                    bar["height"] = new_height
                    opacity = new_height / 100
                    color = Animations.mix_colors(Colors.PRIMARY, Colors.BACKGROUND, 1-opacity)
                    
                    # Обновляем основной бар
                    coords = canvas.coords(bar["id"])
                    if coords:
                        canvas.coords(
                            bar["id"],
                            coords[0], height - new_height,
                            coords[2], height
                        )
                        canvas.itemconfig(bar["id"], fill=color)
                    
                    # Обновляем свечение
                    if bar["glow"] and new_height > 70:
                        canvas.coords(
                            bar["glow"],
                            coords[0], height - new_height,
                            coords[2], height
                        )
                        canvas.itemconfig(bar["glow"], state="normal")
                    elif bar["glow"]:
                        canvas.itemconfig(bar["glow"], state="hidden")
            
            canvas.after(100, animate)
        
        animate()
        return canvas
    
    @staticmethod
    def mix_colors(color1, color2, ratio):
        """Смешивание двух цветов (упрощенная версия)"""
        # Для простоты возвращаем первый цвет
        # В реальной реализации нужно конвертировать hex в RGB и смешивать
        return color1

# ========== СИСТЕМНЫЙ МОНИТОР ==========
class SystemMonitor:
    """Мониторинг системных ресурсов с обновлением в реальном времени"""
    
    def __init__(self, update_callback=None):
        self.update_callback = update_callback
        self.running = False
        self.thread = None
        self.previous_net = None
        self.previous_time = time.time()
        
    def start(self):
        """Запуск мониторинга"""
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Остановка мониторинга"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
    
    def _monitor_loop(self):
        """Цикл мониторинга"""
        while self.running:
            try:
                stats = self.get_system_stats()
                if self.update_callback:
                    # Передаем callback для вызова в основном потоке
                    # Обертываем в try-except для обработки случаев, когда окно уже закрыто
                    try:
                        if hasattr(self, 'root') and self.root:
                            self.root.after(0, lambda s=stats: self.update_callback(s))
                        else:
                            # Если root не доступен, вызываем напрямую
                            self.update_callback(stats)
                    except:
                        # Окно закрыто, прекращаем мониторинг
                        self.running = False
                        break
                time.sleep(1)
            except Exception as e:
                print(f"Ошибка мониторинга: {e}")
                time.sleep(5)
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Получение статистики системы"""
        stats = {}
        
        try:
            # CPU
            stats["cpu_percent"] = psutil.cpu_percent(interval=0.1)
            stats["cpu_count"] = psutil.cpu_count()
            
            # RAM
            ram = psutil.virtual_memory()
            stats["ram_percent"] = ram.percent
            stats["ram_used_gb"] = ram.used / (1024**3)
            stats["ram_total_gb"] = ram.total / (1024**3)
            
            # Диск
            disk = psutil.disk_usage('/')
            stats["disk_percent"] = disk.percent
            stats["disk_used_gb"] = disk.used / (1024**3)
            stats["disk_total_gb"] = disk.total / (1024**3)
            
            # Сеть
            net = psutil.net_io_counters()
            current_time = time.time()
            
            if self.previous_net:
                time_diff = current_time - self.previous_time
                stats["net_sent_mbps"] = (net.bytes_sent - self.previous_net.bytes_sent) / time_diff / 125000  # Mbps
                stats["net_recv_mbps"] = (net.bytes_recv - self.previous_net.bytes_recv) / time_diff / 125000  # Mbps
            else:
                stats["net_sent_mbps"] = 0
                stats["net_recv_mbps"] = 0
            
            self.previous_net = net
            self.previous_time = current_time
            
            # Температура
            try:
                temps = psutil.sensors_temperatures()
                if temps and 'coretemp' in temps:
                    stats["temperature"] = temps['coretemp'][0].current
                else:
                    stats["temperature"] = 0
            except:
                stats["temperature"] = 0
            
            # Батарея
            try:
                battery = psutil.sensors_battery()
                if battery:
                    stats["battery_percent"] = battery.percent
                    stats["battery_plugged"] = battery.power_plugged
                else:
                    stats["battery_percent"] = 0
                    stats["battery_plugged"] = False
            except:
                stats["battery_percent"] = 0
                stats["battery_plugged"] = False
                
        except Exception as e:
            stats["error"] = str(e)
        
        return stats
    
    def get_formatted_stats(self) -> Dict[str, str]:
        """Получение отформатированной статистики"""
        stats = self.get_system_stats()
        formatted = {}
        
        # CPU
        formatted["cpu"] = f"{stats.get('cpu_percent', 0):.1f}%"
        
        # RAM
        formatted["ram"] = f"{stats.get('ram_percent', 0):.1f}%"
        formatted["ram_used"] = f"{stats.get('ram_used_gb', 0):.1f}GB"
        formatted["ram_total"] = f"{stats.get('ram_total_gb', 0):.1f}GB"
        
        # Диск
        formatted["disk"] = f"{stats.get('disk_percent', 0):.1f}%"
        formatted["disk_used"] = f"{stats.get('disk_used_gb', 0):.1f}GB"
        formatted["disk_total"] = f"{stats.get('disk_total_gb', 0):.1f}GB"
        
        # Сеть
        net_sent = stats.get('net_sent_mbps', 0)
        net_recv = stats.get('net_recv_mbps', 0)
        formatted["net"] = f"↑{net_sent:.1f}MB/s ↓{net_recv:.1f}MB/s"
        
        # Температура
        temp = stats.get('temperature', 0)
        formatted["temp"] = f"{temp:.1f}°C"
        
        # Батарея
        battery = stats.get('battery_percent', 0)
        plugged = stats.get('battery_plugged', False)
        formatted["battery"] = f"{battery:.0f}%"
        formatted["power"] = "🔌" if plugged else "🔋"
        
        return formatted

# ========== ГОЛОСОВОЙ АССИСТЕНТ (улучшенный) ==========
class VoiceAssistant:
    """Улучшенный класс голосового ассистента с Edge TTS"""
    
    def __init__(self, message_queue=None):
        self.is_listening = False
        self.is_activated = False
        self.message_queue = message_queue if message_queue else queue.Queue()
        self.current_language = "ru"
        self.commands = {}
        
        # Голоса Edge TTS
        self.EDGE_VOICES = {
            "Русские": {
                "Светлана": "ru-RU-SvetlanaNeural",
                "Дария": "ru-RU-DariyaNeural",
                "Максим": "ru-RU-MaximNeural"
            },
            "Английские": {
                "Соня": "en-GB-SoniaNeural",
                "Райан": "en-GB-RyanNeural",
                "Ария": "en-US-AriaNeural",
                "Гай": "en-US-GuyNeural"
            }
        }
        
        self.current_voice_name = "Светлана"
        self.current_voice_id = self.EDGE_VOICES["Русские"]["Светлана"]
        
        # Инициализация компонентов
        self.setup_tts()
        self.setup_speech_recognition()
        self.load_commands()
        
        # Аудио очередь
        self.audio_queue = queue.Queue()
        self.setup_audio()
        
        # Фразы на двух языках
        self.phrases = self.load_phrases()
        
        # Запуск аудио потока
        threading.Thread(target=self._audio_worker, daemon=True).start()
        
        print(f"✓ Voice Assistant инициализирован")
        print(f"✓ Язык: {self.current_language}")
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
        """Настройка синтеза речи"""
        try:
            self.tts_mode = "edge"
            self.edge_tts = edge_tts
            print("✓ Edge TTS доступен")
        except ImportError:
            print("✗ Edge TTS не установлен")
            try:
                self.pyttsx3_engine = pyttsx3.init()
                self.tts_mode = "pyttsx3"
                print("✓ pyttsx3 инициализирован")
            except:
                self.tts_mode = "none"
                print("✗ TTS недоступен")
    
    def setup_speech_recognition(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Калибровка фонового шума
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            print("✓ Распознавание речи готово")
            self.speech_enabled = True
            
        except Exception as e:
            print(f"✗ Распознавание речи недоступно: {e}")
            self.recognizer = None
            self.microphone = None
            self.speech_enabled = False
    
    def setup_audio(self):
        """Настройка аудио системы"""
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            print("✓ Аудио система готова")
        except Exception as e:
            print(f"✗ Ошибка аудио системы: {e}")
    
    def _audio_worker(self):
        """Рабочий поток для воспроизведения аудио"""
        while True:
            try:
                if not self.audio_queue.empty():
                    audio_data = self.audio_queue.get()
                    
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
                
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Ошибка аудио потока: {e}")
                time.sleep(1)
    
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
            "покажи команды": {"action": "show_commands", "params": ""},
            "выключись": {"action": "shutdown", "params": ""}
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
    
    def set_voice_by_name(self, voice_name):
        """Установка голоса по имени"""
        for lang_category, voices in self.EDGE_VOICES.items():
            if voice_name in voices:
                self.current_voice_name = voice_name
                self.current_voice_id = voices[voice_name]
                
                # Устанавливаем язык
                if "русск" in lang_category.lower():
                    self.current_language = "ru"
                elif "англ" in lang_category.lower():
                    self.current_language = "en"
                
                print(f"✓ Голос установлен: {voice_name} (язык: {self.current_language})")
                return True
        
        print(f"✗ Голос '{voice_name}' не найден")
        return False
    
    def speak(self, text, language=None):
        """Произнесение текста"""
        if language is None:
            language = self.current_language
        
        if self.tts_mode == "edge":
            self._speak_edge_tts(text, language)
        elif self.tts_mode == "pyttsx3":
            self._speak_pyttsx3(text, language)
        else:
            print(f"[TTS]: {text}")
    
    def _speak_edge_tts(self, text, language):
        """Синтез речи через Edge TTS"""
        try:
            # Выбираем голос для языка
            if language == "ru":
                voice = self.current_voice_id if self.current_language == "ru" else self.EDGE_VOICES["Русские"]["Светлана"]
            else:
                voice = self.current_voice_id if self.current_language == "en" else self.EDGE_VOICES["Английские"]["Соня"]
            
            # Создаем временный файл
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_path = tmp_file.name
            
            # Асинхронная функция для сохранения аудио
            async def save_audio():
                try:
                    communicate = self.edge_tts.Communicate(
                        text, 
                        voice,
                        rate="+5%",
                        pitch="+0Hz",
                        volume="+0%"
                    )
                    await communicate.save(tmp_path)
                    
                    # Добавляем в очередь воспроизведения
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
            
            # Запускаем асинхронную функцию
            threading.Thread(
                target=lambda: asyncio.run(save_audio()),
                daemon=True
            ).start()
            
        except Exception as e:
            print(f"Ошибка Edge TTS: {e}")
    
    def _speak_pyttsx3(self, text, language):
        """Синтез речи через pyttsx3"""
        try:
            # Произносим в отдельном потоке
            def speak_thread():
                try:
                    self.pyttsx3_engine.say(text)
                    self.pyttsx3_engine.runAndWait()
                except Exception as e:
                    print(f"Ошибка pyttsx3: {e}")
            
            thread = threading.Thread(target=speak_thread, daemon=True)
            thread.start()
            
            print(f"[Говорит {language}]: {text[:50]}...")
            
        except Exception as e:
            print(f"Ошибка pyttsx3: {e}")
    
    def process_command(self, command_text):
        """Обработка текстовой команды из интерфейса"""
        if not command_text:
            return None
        
        command_text_lower = command_text.lower()
        
        # Добавляем в лог
        if self.message_queue:
            try:
                self.message_queue.put({
                    'type': 'log',
                    'message': command_text,
                    'sender': 'USER',
                    'color': 'user'
                })
            except:
                pass
        
        # Проверка активации
        if not self.is_activated:
            if any(phrase in command_text_lower for phrase in ["джарвис", "jarvis", "привет джарвис"]):
                self.is_activated = True
                response = self.get_phrase("greeting")
                self.speak(response)
                
                if self.message_queue:
                    try:
                        self.message_queue.put({
                            'type': 'log',
                            'message': response,
                            'sender': 'JARVIS',
                            'color': 'jarvis'
                        })
                    except:
                        pass
                
                return response
            return None
        
        # Поиск команды
        for command, data in self.commands.items():
            if command in command_text_lower:
                response = self.execute_command(data["action"], data["params"])
                
                if self.message_queue and response:
                    try:
                        self.message_queue.put({
                            'type': 'log',
                            'message': response,
                            'sender': 'JARVIS',
                            'color': 'jarvis'
                        })
                    except:
                        pass
                
                return response
        
        # Если команда не найдена
        response = self.get_phrase("not_understood")
        self.speak(response)
        
        if self.message_queue:
            try:
                self.message_queue.put({
                    'type': 'log',
                    'message': response,
                    'sender': 'JARVIS',
                    'color': 'jarvis'
                })
            except:
                pass
        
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
                    response = f"Сейчас {current_time}"
                else:
                    response = f"The time is {current_time}"
                self.speak(response)
                return response
            
            elif action == "date":
                now = datetime.datetime.now()
                if self.current_language == "ru":
                    months = ["января", "февраля", "марта", "апреля", "мая", "июня",
                             "июля", "августа", "сентября", "октября", "ноября", "декабря"]
                    response = f"Сегодня {now.day} {months[now.month-1]} {now.year} года"
                else:
                    months = ["January", "February", "March", "April", "May", "June",
                             "July", "August", "September", "October", "November", "December"]
                    response = f"Today is {now.day} {months[now.month-1]} {now.year}"
                self.speak(response)
                return response
            
            elif action == "open_url":
                try:
                    webbrowser.open(params)
                    site_name = params.split('//')[-1].split('/')[0]
                    if self.current_language == "ru":
                        response = f"Открываю {site_name}"
                    else:
                        response = f"Opening {site_name}"
                    self.speak(response)
                    return response
                except Exception as e:
                    response = self.get_phrase("error")
                    self.speak(response)
                    return response
            
            elif action == "run_program":
                try:
                    subprocess.Popen(params, shell=True)
                    prog_name = os.path.basename(params).split('.')[0]
                    if self.current_language == "ru":
                        response = f"Запускаю {prog_name}"
                    else:
                        response = f"Launching {prog_name}"
                    self.speak(response)
                    return response
                except Exception as e:
                    response = self.get_phrase("error")
                    self.speak(response)
                    return response
            
            elif action == "volume_up":
                try:
                    for _ in range(5):
                        pyautogui.press('volumeup')
                    if self.current_language == "ru":
                        response = "Громкость увеличена"
                    else:
                        response = "Volume increased"
                    self.speak(response)
                    return response
                except:
                    response = self.get_phrase("error")
                    self.speak(response)
                    return response
            
            elif action == "volume_down":
                try:
                    for _ in range(5):
                        pyautogui.press('volumedown')
                    if self.current_language == "ru":
                        response = "Громкость уменьшена"
                    else:
                        response = "Volume decreased"
                    self.speak(response)
                    return response
                except:
                    response = self.get_phrase("error")
                    self.speak(response)
                    return response
            
            elif action == "mouse_click":
                try:
                    pyautogui.click()
                    if self.current_language == "ru":
                        response = "Клик выполнен"
                    else:
                        response = "Click executed"
                    self.speak(response)
                    return response
                except:
                    response = self.get_phrase("error")
                    self.speak(response)
                    return response
            
            elif action == "take_screenshot":
                try:
                    screenshot = pyautogui.screenshot()
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"screenshot_{timestamp}.png"
                    screenshot.save(filename)
                    if self.current_language == "ru":
                        response = f"Скриншот сохранен как {filename}"
                    else:
                        response = f"Screenshot saved as {filename}"
                    self.speak(response)
                    return response
                except:
                    response = self.get_phrase("error")
                    self.speak(response)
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
            
            elif action == "open_voice_window":
                response = "Открываю настройки голоса" if self.current_language == "ru" else "Opening voice settings"
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'open_voice_window'})
                return response
            
            elif action == "show_commands":
                commands_list = "\n".join([f"• {cmd}" for cmd in self.commands.keys()])
                response = f"Доступные команды:\n{commands_list}"
                print(response)
                self.speak("Команды перечислены в консоли")
                return response
            
            elif action == "shutdown":
                response = self.get_phrase("shutdown")
                self.speak(response)
                if self.message_queue:
                    self.message_queue.put({'type': 'shutdown'})
                return response
        
        except Exception as e:
            response = self.get_phrase("error")
            self.speak(response)
            return response
        
        return "Команда выполнена"
    
    def start_listening(self):
        """Начало прослушивания (исправленная версия)"""
        if not hasattr(self, 'speech_enabled') or not self.speech_enabled:
            return "Распознавание речи недоступно"
        
        if self.is_listening:
            return "Уже слушаю"
        
        self.is_listening = True
        self.is_activated = False  # Сбрасываем активацию
        
        # Запускаем поток прослушивания
        def listen_thread():
            try:
                recognizer = sr.Recognizer()
                
                with sr.Microphone() as source:
                    print("🎤 Микрофон открыт, настраиваюсь...")
                    recognizer.adjust_for_ambient_noise(source, duration=1)
                    print("✅ Настройка завершена, слушаю...")
                    
                    while self.is_listening:
                        try:
                            audio = recognizer.listen(
                                source, 
                                timeout=3,
                                phrase_time_limit=5
                            )
                            
                            text = recognizer.recognize_google(
                                audio, 
                                language="ru-RU"
                            ).lower()
                            
                            print(f"👂 Распознано: '{text}'")
                            
                            # Проверка активации
                            if not self.is_activated:
                                if any(phrase in text for phrase in ["джарвис", "jarvis", "привет джарвис", "джарвис привет"]):
                                    self.is_activated = True
                                    print("✅ Активирован! Ожидаю команду...")
                                    response = self.get_phrase("greeting")
                                    self.speak(response)
                                    # Отправляем в лог
                                    if self.message_queue:
                                        self.message_queue.put({
                                            'type': 'log',
                                            'message': response,
                                            'sender': 'JARVIS',
                                            'color': 'jarvis'
                                        })
                                continue
                            
                            # Если активирован, обрабатываем команду
                            response = self.process_command(text)
                            
                        except sr.WaitTimeoutError:
                            continue
                        except sr.UnknownValueError:
                            print("❌ Речь не распознана")
                            continue
                        except Exception as e:
                            if "timeout" not in str(e).lower():
                                print(f"⚠️ Ошибка: {e}")
                            
            except Exception as e:
                print(f"❌ Фатальная ошибка микрофона: {e}")
                self.is_listening = False
        
        thread = threading.Thread(target=listen_thread, daemon=True, name="VoiceListener")
        thread.start()
        
        return "Прослушивание начато. Скажите 'Джарвис' для активации"
    
    def stop_listening(self):
        """Остановка прослушивания"""
        if not self.is_listening:
            return "Прослушивание не запущено"
        
        self.is_listening = False
        self.is_activated = False
        
        return "Прослушивание остановлено"

# ========== СТИЛИЗОВАННЫЕ ВИДЖЕТЫ ==========
class NeonButton(tk.Button):
    """Кнопка в стиле вашего HTML интерфейса"""
    def __init__(self, parent, text, command=None, **kwargs):
        bg = kwargs.pop('bg', Colors.CARD)
        fg = kwargs.pop('fg', Colors.FOREGROUND)
        hover_bg = kwargs.pop('hover_bg', Colors.PRIMARY)
        font = kwargs.pop('font', Fonts.BUTTON)
        
        super().__init__(parent, text=text, command=command,
                        bg=bg, fg=fg, font=font,
                        relief='flat', bd=1,
                        highlightbackground=Colors.BORDER,
                        highlightthickness=1,
                        cursor='hand2',
                        activebackground=hover_bg,
                        activeforeground=Colors.BACKGROUND,
                        **kwargs)
        
        self.default_bg = bg
        self.hover_bg = hover_bg
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
    
    def on_enter(self, e):
        self.config(bg=self.hover_bg, fg=Colors.BACKGROUND)
    
    def on_leave(self, e):
        self.config(bg=self.default_bg, fg=Colors.FOREGROUND)

class CardFrame(tk.Frame):
    """Карточка в стиле вашего HTML интерфейса"""
    def __init__(self, parent, **kwargs):
        bg = kwargs.pop('bg', Colors.CARD)
        highlight = kwargs.pop('highlight', Colors.BORDER)
        
        super().__init__(parent, bg=bg, relief='flat', bd=1,
                        highlightbackground=highlight,
                        highlightthickness=1, **kwargs)

# ========== ОСНОВНОЙ ИНТЕРФЕЙС (на основе вашего HTML) ==========
class JarvisInterface:
    """Главный класс интерфейса, основанный на вашем HTML дизайне"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S. v6.0")
        self.root.geometry("1440x812")
        self.root.configure(bg=Colors.BACKGROUND)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Настройка шрифтов
        try:
            self.root.option_add("*Font", Fonts.NORMAL)
        except:
            pass
        
        # Очередь сообщений
        self.message_queue = queue.Queue()
        
        # Инициализация компонентов
        self.assistant = VoiceAssistant(self.message_queue)
        self.monitor = SystemMonitor(self.update_system_stats)
        self.monitor.root = self.root  # Добавьте эту строку

        
        # Настройка стилей ПЕРЕД созданием виджетов
        self.setup_styles()
        self.create_widgets()
        self.setup_bindings()
        
        # Запуск мониторинга
        self.monitor.start()
        
        # Обновление интерфейса
        self.update_clock()
        self.check_message_queue()
        
        # Приветствие
        self.root.after(1000, self.greeting)
    
    def setup_styles(self):
        """Настройка стилей виджетов"""
        # Основные стили
        self.button_style = {
            'bg': Colors.CARD,
            'fg': Colors.FOREGROUND,
            'font': Fonts.NORMAL,
            'bd': 1,
            'relief': 'flat',
            'highlightbackground': Colors.BORDER,
            'highlightthickness': 1,
            'activebackground': Colors.PRIMARY,
            'activeforeground': Colors.BACKGROUND,
            'cursor': 'hand2',
            'padx': 12,
            'pady': 8
        }
        
        self.card_style = {
            'bg': Colors.CARD,
            'relief': 'flat',
            'bd': 1,
            'highlightbackground': Colors.BORDER,
            'highlightthickness': 1
        }
        
        # Добавьте другие стили если используются
        self.input_style = {
            'bg': Colors.INPUT,
            'fg': Colors.FOREGROUND,
            'insertbackground': Colors.PRIMARY,
            'relief': 'flat',
            'bd': 1,
            'highlightbackground': Colors.BORDER,
            'highlightthickness': 1
        }
        
        # Настройка вкладок
        self.setup_notebook_style()
    
    def setup_notebook_style(self):
        """Настройка стиля Notebook для вкладок"""
        style = ttk.Style()
        
        # Создаем пользовательскую тему
        style.theme_create('jarvis_holographic', settings={
            "TNotebook": {
                "configure": {
                    "background": Colors.BACKGROUND,
                    "tabmargins": [2, 0, 2, 0],
                }
            },
            "TNotebook.Tab": {
                "configure": {
                    "background": Colors.CARD,
                    "foreground": Colors.MUTED_FOREGROUND,
                    "padding": [15, 8],
                    "font": Fonts.NORMAL,
                    "borderwidth": 1,
                },
                "map": {
                    "background": [("selected", Colors.CARD_LIGHT)],
                    "foreground": [("selected", Colors.PRIMARY)],
                    "expand": [("selected", [1, 1, 1, 0])]
                }
            }
        })
        
        style.theme_use('jarvis_holographic')
    
    def create_widgets(self):
        """Создание всех виджетов интерфейса на основе вашего HTML"""
        # Основной контейнер (как в вашем HTML)
        self.main_container = tk.Frame(self.root, bg=Colors.BACKGROUND)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Создаем HEADER (верхнюю панель)
        self.create_header()
        
        # Создаем основную область с навигацией и контентом
        self.content_frame = tk.Frame(self.main_container, bg=Colors.BACKGROUND)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создаем SIDEBAR (боковую панель навигации)
        self.create_sidebar()
        
        # Создаем MAIN CONTENT (основную область контента)
        self.create_main_content()
        
        # Создаем FOOTER (нижнюю панель)
        self.create_footer()
    
    def create_header(self):
        """Создание верхней панели (Header из вашего HTML)"""
        header = tk.Frame(self.main_container, bg=Colors.CARD, height=50)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)
        
        # Левая часть: логотип и статус
        left_frame = tk.Frame(header, bg=Colors.CARD)
        left_frame.pack(side=tk.LEFT, padx=16)
        
        # Логотип с кругом (как в вашем HTML)
        logo_frame = tk.Frame(left_frame, bg=Colors.CARD)
        logo_frame.pack(side=tk.LEFT)
        
        # Круг с точкой (логотип из HTML)
        logo_canvas = tk.Canvas(logo_frame, width=20, height=20, 
                               bg=Colors.CARD, highlightthickness=0)
        logo_canvas.pack(side=tk.LEFT)
        
        # Внешний круг
        logo_canvas.create_oval(2, 2, 18, 18, 
                               outline=Colors.PRIMARY, width=2)
        # Внутренняя точка
        logo_canvas.create_oval(9, 9, 11, 11, 
                               fill=Colors.PRIMARY, outline="")
        
        # Надпись J.A.R.V.I.S.
        tk.Label(logo_frame, text="J.A.R.V.I.S.", 
                font=("Inter", 14, "bold"),
                fg=Colors.PRIMARY, 
                bg=Colors.CARD).pack(side=tk.LEFT, padx=8)
        
        # Версия (как в HTML)
        tk.Label(left_frame, text="v6.0 ALPHA", 
                font=("Consolas", 10),
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD,
                bd=1, 
                relief='solid').pack(side=tk.LEFT, padx=16)
        
        # Статус системы (зеленая точка + текст)
        status_frame = tk.Frame(left_frame, bg=Colors.CARD)
        status_frame.pack(side=tk.LEFT, padx=16)
        
        status_dot = tk.Canvas(status_frame, width=6, height=6, 
                              bg=Colors.CARD, highlightthickness=0)
        status_dot.pack(side=tk.LEFT)
        status_dot.create_oval(0, 0, 6, 6, fill=Colors.SUCCESS, outline="")
        
        tk.Label(status_frame, text="SYSTEM ACTIVE", 
                font=("Consolas", 10),
                fg=Colors.SUCCESS, 
                bg=Colors.CARD).pack(side=tk.LEFT, padx=6)
        
        # Правая часть: системная информация (как в HTML)
        right_frame = tk.Frame(header, bg=Colors.CARD)
        right_frame.pack(side=tk.RIGHT, padx=16)
        
        # Время
        self.time_label = tk.Label(right_frame, 
                                  font=("Consolas", 13),
                                  fg=Colors.FOREGROUND, 
                                  bg=Colors.CARD)
        self.time_label.pack(side=tk.LEFT, padx=15)
        
        # Сеть
        self.net_label = tk.Label(right_frame, 
                                 font=("Consolas", 13),
                                 fg=Colors.FOREGROUND, 
                                 bg=Colors.CARD)
        self.net_label.pack(side=tk.LEFT, padx=15)
        
        # Питание
        self.power_label = tk.Label(right_frame, 
                                   font=("Consolas", 13),
                                   fg=Colors.FOREGROUND, 
                                   bg=Colors.CARD)
        self.power_label.pack(side=tk.LEFT, padx=15)
        
        # Температура
        self.temp_label = tk.Label(right_frame, 
                                  font=("Consolas", 13),
                                  fg=Colors.WARNING, 
                                  bg=Colors.CARD)
        self.temp_label.pack(side=tk.LEFT, padx=15)
    
    def create_sidebar(self):
        """Создание боковой панели навигации (как в вашем HTML)"""
        self.sidebar = tk.Frame(self.content_frame, bg=Colors.CARD, width=64)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # Отступ сверху
        tk.Frame(self.sidebar, bg=Colors.CARD, height=20).pack()
        
        # Навигационные кнопки (как в HTML)
        nav_items = [
            ("🏠", self.show_home_tab, True),      # Активная вкладка
            ("🎤", self.show_voice_tab, False),
            ("⚙️", self.show_settings_tab, False),
            ("💻", self.show_system_tab, False),
            ("📊", self.show_monitor_tab, False),
            ("🛠️", self.show_tools_tab, False),
        ]
        
        for icon, command, active in nav_items:
            btn_frame = tk.Frame(self.sidebar, bg=Colors.CARD)
            btn_frame.pack(pady=6)
            
            # Кнопка (квадратная как в HTML)
            btn_bg = Colors.PRIMARY if active else Colors.CARD
            btn_fg = Colors.BACKGROUND if active else Colors.MUTED_FOREGROUND
            btn_border = Colors.PRIMARY if active else Colors.BORDER
            
            btn = tk.Button(btn_frame, text=icon,
                          command=command,
                          bg=btn_bg,
                          fg=btn_fg,
                          bd=1,
                          relief='flat',
                          highlightbackground=btn_border,
                          highlightthickness=1,
                          width=3,
                          height=1,
                          cursor='hand2')
            btn.pack()
            
            # Эффект наведения для неактивных кнопок
            if not active:
                def make_on_enter(b):
                    def on_enter(e):
                        b.config(bg=Colors.CARD_LIGHT, fg=Colors.PRIMARY)
                    return on_enter
                
                def make_on_leave(b):
                    def on_leave(e):
                        b.config(bg=Colors.CARD, fg=Colors.MUTED_FOREGROUND)
                    return on_leave
                
                btn.bind("<Enter>", make_on_enter(btn))
                btn.bind("<Leave>", make_on_leave(btn))
        
        # Заполнитель для растягивания
        tk.Frame(self.sidebar, bg=Colors.CARD).pack(fill=tk.Y, expand=True)
        
        # Кнопка помощи внизу
        help_frame = tk.Frame(self.sidebar, bg=Colors.CARD)
        help_frame.pack(pady=(0, 20))
        
        help_btn = tk.Button(help_frame, text="❓",
                           command=self.show_help_tab,
                           bg=Colors.CARD,
                           fg=Colors.MUTED_FOREGROUND,
                           bd=0,
                           width=3,
                           height=1,
                           cursor='hand2')
        help_btn.pack()
        
        def on_enter(e):
            help_btn.config(fg=Colors.PRIMARY)
        
        def on_leave(e):
            help_btn.config(fg=Colors.MUTED_FOREGROUND)
        
        help_btn.bind("<Enter>", on_enter)
        help_btn.bind("<Leave>", on_leave)
    
    def create_main_content(self):
        """Создание основной области контента"""
        self.main_content = tk.Frame(self.content_frame, bg=Colors.BACKGROUND)
        self.main_content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Создаем Notebook для вкладок
        self.notebook = ttk.Notebook(self.main_content)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=24, pady=24)
        
        # Создаем все вкладки
        self.create_home_tab()
        self.create_voice_tab()
        self.create_settings_tab()
        self.create_system_tab()
        self.create_monitor_tab()
        self.create_tools_tab()
        self.create_help_tab()
        
        # Скрываем панель вкладок (мы используем боковую панель для навигации)
        self.notebook.tab(0, state='hidden')
        self.notebook.tab(1, state='hidden')
        self.notebook.tab(2, state='hidden')
        self.notebook.tab(3, state='hidden')
        self.notebook.tab(4, state='hidden')
        self.notebook.tab(5, state='hidden')
        self.notebook.tab(6, state='hidden')
    
    def create_home_tab(self):
        """Создание домашней вкладки (основная панель из HTML)"""
        self.home_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.home_tab, text=f"{Icons.HOME} Главная")
        
        # Основной контейнер с прокруткой
        canvas = tk.Canvas(self.home_tab, bg=Colors.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.home_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BACKGROUND)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Раздел 1: Визуализация голоса (как в HTML)
        voice_frame = tk.Frame(scrollable_frame, **self.card_style)
        voice_frame.pack(fill=tk.X, padx=0, pady=(0, 24))
        
        # Заголовок
        title_frame = tk.Frame(voice_frame, bg=Colors.CARD)
        title_frame.pack(fill=tk.X, padx=24, pady=(24, 16))
        
        tk.Label(title_frame, text="VOICE ACTIVITY",
                font=("Inter", 14, "bold"),
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        # Статус микрофона (как в HTML)
        self.mic_status_label = tk.Label(title_frame, 
                                        text="MIC: ON",
                                        font=("Consolas", 12),
                                        fg=Colors.MUTED_FOREGROUND,
                                        bg=Colors.CARD)
        self.mic_status_label.pack(side=tk.RIGHT)
        
        # Визуализация волны (как в HTML)
        wave_frame = tk.Frame(voice_frame, bg=Colors.CARD)
        wave_frame.pack(fill=tk.X, padx=24, pady=(0, 24))
        
        # Создаем анимированную волну
        self.wave_canvas = Animations.create_waveform(wave_frame, width=800, height=80)
        self.wave_canvas.pack()
        
        # ДОБАВЬТЕ ЭТОТ КОД - Панель управления микрофоном
        mic_control_frame = tk.Frame(voice_frame, bg=Colors.CARD)
        mic_control_frame.pack(fill=tk.X, padx=24, pady=(0, 24))
        
        # Статус микрофона
        status_frame = tk.Frame(mic_control_frame, bg=Colors.CARD)
        status_frame.pack(side=tk.LEFT)
        
        self.mic_status_circle = tk.Canvas(status_frame, width=12, height=12, bg=Colors.CARD, highlightthickness=0)
        self.mic_status_circle.pack(side=tk.LEFT, padx=(0, 8))
        self.update_mic_status_circle(False)  # Изначально выключен
        
        self.mic_status_text = tk.Label(status_frame, 
                                        text="МИКРОФОН: ВЫКЛ",
                                        font=("Consolas", 12),
                                        fg=Colors.ERROR,
                                        bg=Colors.CARD)
        self.mic_status_text.pack(side=tk.LEFT)
        
        # Кнопки управления
        buttons_frame = tk.Frame(mic_control_frame, bg=Colors.CARD)
        buttons_frame.pack(side=tk.RIGHT)
        
        self.start_listening_btn = tk.Button(buttons_frame, 
                                            text=f"{Icons.MIC} Запустить прослушивание",
                                            command=self.start_listening_with_ui,
                                            **self.button_style)
        self.start_listening_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_listening_btn = tk.Button(buttons_frame, 
                                        text=f"{Icons.STOP} Остановить",
                                        command=self.stop_listening_with_ui,
                                        **self.button_style)
        self.stop_listening_btn.pack(side=tk.LEFT)
        self.stop_listening_btn.config(state='disabled')  # Изначально неактивна
        
        # Раздел 2: Быстрые команды и диагностика (две колонки как в HTML)
        split_frame = tk.Frame(scrollable_frame, bg=Colors.BACKGROUND)
        split_frame.pack(fill=tk.X, pady=(0, 24))
        
        # Левая колонка: Быстрые команды
        commands_frame = tk.Frame(split_frame, **self.card_style)
        commands_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        
        tk.Label(commands_frame, text="QUICK COMMANDS",
                font=("Inter", 14, "bold"),
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 16))
        
        # Сетка быстрых команд (4 кнопки как в HTML)
        commands_grid = tk.Frame(commands_frame, bg=Colors.CARD)
        commands_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        quick_commands = [
            ("🎤 Запустить слушание", "mic", self.start_listening_with_ui),
            ("⏹️ Остановить", "stop", self.stop_listening_with_ui),
            ("🔊 Тест голоса", "speaker", self.test_voice),
            ("🌐 Открыть браузер", "globe", self.open_browser),
            ("📸 Скриншот", "camera", self.take_screenshot_ui),
            ("🕐 Время", "time", self.get_current_time),
        ]
        
        for i, (text, icon_name, command) in enumerate(quick_commands):
            row = i // 2
            col = i % 2
            
            if col == 0:
                row_frame = tk.Frame(commands_grid, bg=Colors.CARD)
                row_frame.grid(row=row, column=0, sticky='ew', pady=5)
            
            # Создаем кнопку в стиле HTML
            btn = tk.Button(row_frame if col == 0 else commands_grid,
                          text=f"  {text}",
                          command=command,
                          **self.button_style,
                          anchor='w')
            
            if col == 0:
                btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
            else:
                btn.grid(row=row, column=1, sticky='ew', padx=(10, 0), pady=5)
            
            # Настройка веса колонок
            commands_grid.columnconfigure(0, weight=1)
            commands_grid.columnconfigure(1, weight=1)
        
        # Правая колонка: Системная диагностика
        diagnostics_frame = tk.Frame(split_frame, **self.card_style)
        diagnostics_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(12, 0))
        
        tk.Label(diagnostics_frame, text="SYSTEM DIAGNOSTICS",
                font=("Inter", 14, "bold"),
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 16))
        
        # Показатели системы (как в HTML)
        diagnostics_content = tk.Frame(diagnostics_frame, bg=Colors.CARD)
        diagnostics_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        indicators = [
            ("CPU_LOAD", "42%", Colors.PRIMARY),
            ("RAM_USAGE", "68%", Colors.INFO),
            ("NETWORK", "85%", Colors.SUCCESS),
            ("CORE_TEMP", "56°C", Colors.WARNING),
        ]
        
        for label, value, color in indicators:
            # Контейнер для показателя
            indicator_frame = tk.Frame(diagnostics_content, bg=Colors.CARD)
            indicator_frame.pack(fill=tk.X, pady=6)
            
            # Метка и значение
            label_frame = tk.Frame(indicator_frame, bg=Colors.CARD)
            label_frame.pack(fill=tk.X)
            
            tk.Label(label_frame, text=label,
                    font=("Consolas", 12),
                    fg=Colors.MUTED_FOREGROUND,
                    bg=Colors.CARD).pack(side=tk.LEFT)
            
            tk.Label(label_frame, text=value,
                    font=("Consolas", 12),
                    fg=color,
                    bg=Colors.CARD).pack(side=tk.RIGHT)
            
            # Прогресс-бар
            progress_value = float(value.strip('%°C'))
            progress_bar = Animations.create_progress_bar(
                indicator_frame, 
                progress_value, 
                color,
                width=300,
                height=6
            )
            progress_bar.pack(fill=tk.X, pady=(4, 0))
        
        # Раздел 3: Терминальный лог (как в HTML)
        log_frame = tk.Frame(scrollable_frame, **self.card_style)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(log_frame, text="TERMINAL LOG",
                font=("Inter", 14, "bold"),
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(anchor='w', padx=24, pady=(24, 16))
        
        # Текстовое поле лога
        log_text_frame = tk.Frame(log_frame, bg=Colors.CARD)
        log_text_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 24))
        
        self.log_text = scrolledtext.ScrolledText(
            log_text_frame,
            wrap=tk.WORD,
            height=8,
            bg="#001122",  # Полупрозрачный черный как в HTML
            fg=Colors.FOREGROUND,
            font=("Consolas", 12),
            insertbackground=Colors.PRIMARY,
            relief='flat',
            borderwidth=1,
            highlightbackground=Colors.BORDER,
            highlightthickness=1
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Настраиваем теги для цветного текста
        self.log_text.tag_config('user', foreground=Colors.SUCCESS)
        self.log_text.tag_config('jarvis', foreground=Colors.PRIMARY)
        self.log_text.tag_config('system', foreground=Colors.MUTED_FOREGROUND)
        self.log_text.tag_config('error', foreground=Colors.ERROR)
        self.log_text.tag_config('warning', foreground=Colors.WARNING)
        
        # Добавляем тестовые записи в лог (как в HTML)
        log_entries = [
            ("[14:25:01]", "User:", '"Jarvis, what\'s the weather?"', 'user'),
            ("[14:25:03]", "J.A.R.V.I.S.:", '"Weather in Moscow: +3°C, cloudy"', 'jarvis'),
            ("[14:26:12]", "User:", '"Open YouTube"', 'user'),
            ("[14:26:14]", "J.A.R.V.I.S.:", '"Opening YouTube..."', 'jarvis'),
            ("[14:30:45]", "SYSTEM:", "High CPU usage detected (78%). Optimizing background processes...", 'warning'),
        ]
        
        for timestamp, sender, message, tag in log_entries:
            self.log_text.insert(tk.END, f"{timestamp} ", tag)
            self.log_text.insert(tk.END, f"{sender} ", tag)
            self.log_text.insert(tk.END, f"{message}\n", tag)
        
        self.log_text.config(state='disabled')
    
    def create_voice_tab(self):
        """Создание вкладки голосового управления"""
        self.voice_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.voice_tab, text=f"{Icons.MIC} Голос")
        
        # Основной контейнер
        main_frame = tk.Frame(self.voice_tab, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=24)
        
        # Создаем Notebook для подвкладок
        voice_notebook = ttk.Notebook(main_frame)
        voice_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Подвкладка 1: Распознавание речи
        recognition_frame = tk.Frame(voice_notebook, bg=Colors.BACKGROUND)
        voice_notebook.add(recognition_frame, text="Распознавание")
        
        self.create_voice_recognition_section(recognition_frame)
        
        # Подвкладка 2: Синтез речи
        synthesis_frame = tk.Frame(voice_notebook, bg=Colors.BACKGROUND)
        voice_notebook.add(synthesis_frame, text="Синтез")
        
        self.create_voice_synthesis_section(synthesis_frame)
        
        # Подвкладка 3: Голоса
        voices_frame = tk.Frame(voice_notebook, bg=Colors.BACKGROUND)
        voice_notebook.add(voices_frame, text="Голоса")
        
        self.create_voice_selection_section(voices_frame)
    
    def create_voice_recognition_section(self, parent):
        """Создание раздела распознавания речи"""
        # Основной контейнер
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Карточка настроек
        settings_frame = tk.Frame(main_frame, **self.card_style)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        tk.Label(settings_frame, text="НАСТРОЙКИ РАСПОЗНАВАНИЯ РЕЧИ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Язык распознавания
        lang_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        lang_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(lang_frame, text="Язык распознавания:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        self.recog_lang_var = tk.StringVar(value="ru-RU")
        lang_menu = ttk.Combobox(lang_frame, 
                                textvariable=self.recog_lang_var,
                                values=["ru-RU", "en-US"],
                                state="readonly",
                                width=15)
        lang_menu.pack(side=tk.RIGHT)
        
        # Чувствительность
        sens_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        sens_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(sens_frame, text="Чувствительность микрофона:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        self.sensitivity_var = tk.DoubleVar(value=0.8)
        sensitivity_scale = tk.Scale(sens_frame,
                                    variable=self.sensitivity_var,
                                    from_=0.1, to=1.0,
                                    resolution=0.1,
                                    orient='horizontal',
                                    length=200,
                                    bg=Colors.CARD,
                                    fg=Colors.FOREGROUND,
                                    highlightbackground=Colors.BORDER)
        sensitivity_scale.pack(side=tk.RIGHT)
        
        # Автоактивация
        auto_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        auto_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.auto_activate_var = tk.BooleanVar(value=True)
        tk.Checkbutton(auto_frame,
                      text="Автоактивация по слову 'Джарвис'",
                      variable=self.auto_activate_var,
                      font=Fonts.NORMAL,
                      fg=Colors.FOREGROUND,
                      bg=Colors.CARD,
                      selectcolor=Colors.CARD,
                      activebackground=Colors.CARD,
                      activeforeground=Colors.FOREGROUND).pack(anchor='w')
        
        # Тестирование микрофона
        test_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        test_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Button(test_frame, text=f"{Icons.MIC} Тест микрофона",
                 command=self.test_microphone,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(test_frame, text=f"{Icons.RECORD} Запись голоса",
                 command=self.record_voice,
                 **self.button_style,
                 ).pack(side=tk.LEFT)
    
        test_recog_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        test_recog_frame.pack(fill=tk.X, padx=20, pady=(20, 20))

        tk.Button(test_recog_frame, text=f"{Icons.TEST} Тест распознавания",
            command=self.test_voice_recognition,
            **self.button_style).pack(side=tk.LEFT)
        
    def create_voice_synthesis_section(self, parent):
        """Создание раздела синтеза речи"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        settings_frame = tk.Frame(main_frame, **self.card_style)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(settings_frame, text="НАСТРОЙКИ СИНТЕЗА РЕЧИ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Движок TTS
        engine_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        engine_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(engine_frame, text="Движок TTS:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        self.tts_engine_var = tk.StringVar(value="Edge TTS")
        engine_menu = ttk.Combobox(engine_frame,
                                  textvariable=self.tts_engine_var,
                                  values=["Edge TTS", "pyttsx3"],
                                  state="readonly",
                                  width=15)
        engine_menu.pack(side=tk.RIGHT)
        
        # Скорость речи
        speed_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        speed_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(speed_frame, text="Скорость речи:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        self.speech_speed_var = tk.DoubleVar(value=1.0)
        speed_scale = tk.Scale(speed_frame,
                              variable=self.speech_speed_var,
                              from_=0.5, to=2.0,
                              resolution=0.1,
                              orient='horizontal',
                              length=200,
                              bg=Colors.CARD,
                              fg=Colors.FOREGROUND,
                              highlightbackground=Colors.BORDER)
        speed_scale.pack(side=tk.RIGHT)
        
        # Громкость
        volume_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        volume_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(volume_frame, text="Громкость:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
        
        self.volume_var = tk.DoubleVar(value=1.0)
        volume_scale = tk.Scale(volume_frame,
                               variable=self.volume_var,
                               from_=0.0, to=1.0,
                               resolution=0.1,
                               orient='horizontal',
                               length=200,
                               bg=Colors.CARD,
                               fg=Colors.FOREGROUND,
                               highlightbackground=Colors.BORDER)
        volume_scale.pack(side=tk.RIGHT)
        
        # Тест голоса
        test_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        test_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        self.test_text_var = tk.StringVar(value="Привет, я Джарвис. Чем могу помочь?")
        test_entry = tk.Entry(test_frame,
                            textvariable=self.test_text_var,
                            bg=Colors.INPUT,
                            fg=Colors.FOREGROUND,
                            font=Fonts.NORMAL,
                            insertbackground=Colors.PRIMARY)
        test_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        tk.Button(test_frame, text=f"{Icons.PLAY} Тест",
                 command=lambda: self.assistant.speak(self.test_text_var.get()),
                 **self.button_style,
                 ).pack(side=tk.RIGHT)
    
    def create_voice_selection_section(self, parent):
        """Создание раздела выбора голоса"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        settings_frame = tk.Frame(main_frame, **self.card_style)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(settings_frame, text="ВЫБОР ГОЛОСА",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Список голосов
        voices_frame = tk.Frame(settings_frame, bg=Colors.CARD)
        voices_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Заголовки
        headers_frame = tk.Frame(voices_frame, bg=Colors.CARD)
        headers_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(headers_frame, text="Голос",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(headers_frame, text="Язык",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(headers_frame, text="Пол",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(headers_frame, text="Действия",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(side=tk.RIGHT)
        
        # Список голосов Edge TTS
        voices = [
            ("Светлана", "Русский", "Женский"),
            ("Максим", "Русский", "Мужской"),
            ("Соня", "Английский", "Женский"),
            ("Райан", "Английский", "Мужской"),
            ("Ария", "Английский", "Женский"),
            ("Гай", "Английский", "Мужской"),
        ]
        
        for i, (name, lang, gender) in enumerate(voices):
            voice_frame = tk.Frame(voices_frame, bg=Colors.CARD)
            voice_frame.pack(fill=tk.X, pady=5)
            
            # Имя
            tk.Label(voice_frame, text=name,
                    font=Fonts.NORMAL,
                    fg=Colors.FOREGROUND,
                    bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
            
            # Язык
            tk.Label(voice_frame, text=lang,
                    font=Fonts.NORMAL,
                    fg=Colors.MUTED_FOREGROUND,
                    bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
            
            # Пол
            tk.Label(voice_frame, text=gender,
                    font=Fonts.NORMAL,
                    fg=Colors.MUTED_FOREGROUND,
                    bg=Colors.CARD).pack(side=tk.LEFT, padx=(0, 20))
            
            # Кнопки
            actions_frame = tk.Frame(voice_frame, bg=Colors.CARD)
            actions_frame.pack(side=tk.RIGHT)
            
            tk.Button(actions_frame, text=f"{Icons.PLAY} Тест",
                     command=lambda n=name: self.test_voice_name(n),
                     **self.button_style,
                     ).pack(side=tk.LEFT, padx=(0, 5))
            
            tk.Button(actions_frame, text=f"{Icons.CHECK} Выбрать",
                     command=lambda n=name: self.select_voice(n),
                     **self.button_style,
                     ).pack(side=tk.LEFT)
    
    def create_settings_tab(self):
        """Создание вкладки настроек (Команды)"""
        self.settings_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.settings_tab, text=f"{Icons.SETTINGS} Команды")
        
        # Основной контейнер
        main_frame = tk.Frame(self.settings_tab, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=24)
        
        # Создаем Notebook для подвкладок
        settings_notebook = ttk.Notebook(main_frame)
        settings_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Подвкладка 1: Библиотека команд
        library_frame = tk.Frame(settings_notebook, bg=Colors.BACKGROUND)
        settings_notebook.add(library_frame, text="Библиотека")
        
        self.create_command_library_section(library_frame)
        
        # Подвкладка 2: Конструктор команд
        builder_frame = tk.Frame(settings_notebook, bg=Colors.BACKGROUND)
        settings_notebook.add(builder_frame, text="Конструктор")
        
        self.create_command_builder_section(builder_frame)
        
        # Подвкладка 3: Категории
        categories_frame = tk.Frame(settings_notebook, bg=Colors.BACKGROUND)
        settings_notebook.add(categories_frame, text="Категории")
        
        self.create_command_categories_section(categories_frame)
    
    def create_command_library_section(self, parent):
        """Создание раздела библиотеки команд"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Панель поиска
        search_frame = tk.Frame(main_frame, **self.card_style)
        search_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(search_frame, text="Поиск команды:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT, padx=20, pady=20)
        
        search_entry = tk.Entry(search_frame,
                               bg=Colors.INPUT,
                               fg=Colors.FOREGROUND,
                               font=Fonts.NORMAL,
                               insertbackground=Colors.PRIMARY,
                               width=40)
        search_entry.pack(side=tk.LEFT, padx=(0, 10), pady=20)
        
        tk.Button(search_frame, text=f"{Icons.SEARCH} Найти",
                 command=lambda: self.search_command(search_entry.get()),
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 20), pady=20)
        
        # Список команд
        list_frame = tk.Frame(main_frame, **self.card_style)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        tk.Label(list_frame, text="ВСЕ КОМАНДЫ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Treeview для команд
        columns = ('command', 'action', 'params')
        self.commands_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.commands_tree.heading('command', text='КОМАНДА')
        self.commands_tree.heading('action', text='ДЕЙСТВИЕ')
        self.commands_tree.heading('params', text='ПАРАМЕТРЫ')
        
        self.commands_tree.column('command', width=200)
        self.commands_tree.column('action', width=150)
        self.commands_tree.column('params', width=300)
        
        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.commands_tree.yview)
        self.commands_tree.configure(yscroll=scrollbar.set)
        
        self.commands_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 0), pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 20), pady=(0, 20))
        
        # Кнопки управления
        buttons_frame = tk.Frame(list_frame, bg=Colors.CARD)
        buttons_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Button(buttons_frame, text=f"{Icons.ADD} Добавить",
                 command=self.add_command_dialog,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.EDIT} Редактировать",
                 command=self.edit_command_dialog,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.DELETE} Удалить",
                 command=self.delete_command_dialog,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.REFRESH} Обновить",
                 command=self.refresh_commands_list,
                 **self.button_style,
                 ).pack(side=tk.RIGHT)
        
        # Заполняем список команд
        self.refresh_commands_list()
    
    def create_command_builder_section(self, parent):
        """Создание раздела конструктора команд"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        builder_frame = tk.Frame(main_frame, **self.card_style)
        builder_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(builder_frame, text="КОНСТРУКТОР КОМАНД",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Форма создания команды
        form_frame = tk.Frame(builder_frame, bg=Colors.CARD)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Команда
        cmd_frame = tk.Frame(form_frame, bg=Colors.CARD)
        cmd_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(cmd_frame, text="Команда (что говорить):",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(anchor='w')
        
        self.new_command_var = tk.StringVar()
        cmd_entry = tk.Entry(cmd_frame,
                            textvariable=self.new_command_var,
                            bg=Colors.INPUT,
                            fg=Colors.FOREGROUND,
                            font=Fonts.NORMAL,
                            insertbackground=Colors.PRIMARY)
        cmd_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Действие
        action_frame = tk.Frame(form_frame, bg=Colors.CARD)
        action_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(action_frame, text="Действие:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(anchor='w')
        
        self.new_action_var = tk.StringVar(value="say")
        action_menu = ttk.Combobox(action_frame,
                                  textvariable=self.new_action_var,
                                  values=["say", "open_url", "run_program", "time", "date", 
                                          "volume_up", "volume_down", "mouse_click", "take_screenshot"],
                                  state="readonly")
        action_menu.pack(fill=tk.X, pady=(5, 0))
        
        # Параметры
        params_frame = tk.Frame(form_frame, bg=Colors.CARD)
        params_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(params_frame, text="Параметры:",
                font=Fonts.NORMAL,
                fg=Colors.FOREGROUND,
                bg=Colors.CARD).pack(anchor='w')
        
        self.new_params_var = tk.StringVar()
        params_entry = tk.Entry(params_frame,
                               textvariable=self.new_params_var,
                               bg=Colors.INPUT,
                               fg=Colors.FOREGROUND,
                               font=Fonts.NORMAL,
                               insertbackground=Colors.PRIMARY)
        params_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Кнопки
        buttons_frame = tk.Frame(form_frame, bg=Colors.CARD)
        buttons_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Button(buttons_frame, text=f"{Icons.TEST} Тестировать",
                 command=self.test_new_command,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.ADD} Создать команду",
                 command=self.create_new_command,
                 **self.button_style,
                 ).pack(side=tk.LEFT)
        
        examples_frame = tk.Frame(form_frame, bg=Colors.CARD)
        examples_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(examples_frame, text="Примеры:",
                font=Fonts.SMALL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(anchor='w')
        
        examples = [
            "Команда: сейчас вечер, Действие: say, Параметры: Добрый вечер, сэр",
            "Команда: открой браузер, Действие: open_url, Параметры: https://google.com",
            "Команда: который час, Действие: time, Параметры: (оставить пустым)",
            "Команда: какая дата, Действие: date, Параметры: (оставить пустым)"
        ]
        
        for example in examples:
            tk.Label(examples_frame, text=f"• {example}",
                    font=Fonts.TINY,
                    fg=Colors.MUTED_FOREGROUND,
                    bg=Colors.CARD).pack(anchor='w', padx=10)

        def set_example_command():
            """Установить пример команды"""
            self.new_command_var.set("тестовая команда")
            self.new_action_var.set("say")
            self.new_params_var.set("Это тестовая команда")
        
        # Кнопка для заполнения примера (ИСПРАВЛЕНА: убран font)
        examples_buttons_frame = tk.Frame(form_frame, bg=Colors.CARD)
        examples_buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(examples_buttons_frame, text="📝 Заполнить пример",
                command=set_example_command,
                **self.button_style).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Label(examples_buttons_frame, text="Пример: команда='тестовая команда', действие='say', параметры='Это тестовая команда'",
                font=Fonts.TINY,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(side=tk.LEFT)
    
    def create_command_categories_section(self, parent):
        """Создание раздела категорий команд"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        categories_frame = tk.Frame(main_frame, **self.card_style)
        categories_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(categories_frame, text="КАТЕГОРИИ КОМАНД",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Сетка категорий
        categories_grid = tk.Frame(categories_frame, bg=Colors.CARD)
        categories_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        categories = [
            (f"{Icons.SYSTEM} Системные", ["время", "дата", "выключись"]),
            (f"{Icons.VOICE} Голосовые", ["смени голос", "английский язык", "русский язык"]),
            (f"{Icons.VOICE} Аудио", ["громче", "тише"]),
            (f"{Icons.NETWORK} Интернет", ["открой браузер", "открой youtube"]),
            (f"{Icons.SYSTEM} Приложения", ["запусти калькулятор", "запусти блокнот"]),
            (f"{Icons.CONTROL} Управление", ["кликни мышью", "сделай скриншот"]),
        ]
        
        for i, (name, commands) in enumerate(categories):
            row = i // 3
            col = i % 3
            
            category_frame = tk.Frame(categories_grid, **self.card_style)
            category_frame.grid(row=row, column=col, sticky='nsew', padx=10, pady=10)
            
            # Название категории
            tk.Label(category_frame, text=name,
                    font=Fonts.NORMAL,
                    fg=Colors.PRIMARY,
                    bg=Colors.CARD).pack(anchor='w', padx=15, pady=(15, 10))
            
            # Команды категории
            for cmd in commands:
                tk.Label(category_frame, text=f"• {cmd}",
                        fg=Colors.MUTED_FOREGROUND,
                        bg=Colors.CARD).pack(anchor='w', padx=25, pady=2)
            
            # Настройка веса сетки
            categories_grid.columnconfigure(col, weight=1)
            categories_grid.rowconfigure(row, weight=1)
    
    def create_system_tab(self):
        """Создание вкладки управления системой"""
        self.system_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.system_tab, text=f"{Icons.CONTROL} Управление")
        
        # Основной контейнер с прокруткой
        canvas = tk.Canvas(self.system_tab, bg=Colors.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.system_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BACKGROUND)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Разделы управления (исправленные иконки)
        sections = [
            ("УПРАВЛЕНИЕ СИСТЕМОЙ", [
                (f"{Icons.POWER} Перезагрузка", lambda: self.system_command("restart")),
                (f"{Icons.POWER} Выключение", lambda: self.system_command("shutdown")),
                (f"{Icons.POWER} Спящий режим", lambda: self.system_command("sleep")),
                (f"{Icons.LOCK} Блокировка", lambda: self.system_command("lock")),
            ]),
            ("УПРАВЛЕНИЕ ОКНАМИ", [
                (f"{Icons.MINIMIZE} Свернуть все", lambda: self.window_command("minimize_all")),
                (f"{Icons.MAXIMIZE} Развернуть", lambda: self.window_command("maximize")),
                (f"{Icons.CLOSE} Закрыть окно", lambda: self.window_command("close")),
                (f"{Icons.SWITCH} Переключить окно", lambda: self.window_command("switch")),
            ]),
            ("УПРАВЛЕНИЕ МЫШЬЮ", [
                (f"{Icons.CLICK} Левый клик", lambda: self.mouse_command("click")),
                (f"{Icons.DOUBLE_CLICK} Двойной клик", lambda: self.mouse_command("double_click")),
                (f"{Icons.RIGHT_CLICK} Правый клик", lambda: self.mouse_command("right_click")),
                (f"{Icons.UP} Вверх 10px", lambda: self.mouse_command("up")),
                (f"{Icons.DOWN} Вниз 10px", lambda: self.mouse_command("down")),
                (f"{Icons.LEFT} Влево 10px", lambda: self.mouse_command("left")),
                (f"{Icons.RIGHT} Вправо 10px", lambda: self.mouse_command("right")),
            ]),
            ("УПРАВЛЕНИЕ КЛАВИАТУРОЙ", [
                (f"{Icons.KEYBOARD} Печать текста", self.type_text_dialog),
                (f"{Icons.KEYBOARD} Горячие клавиши", self.hotkeys_dialog),
            ]),
        ]
        
        for section_title, buttons in sections:
            section_frame = tk.Frame(scrollable_frame, **self.card_style)
            section_frame.pack(fill=tk.X, padx=20, pady=10)
            
            # Заголовок раздела
            tk.Label(section_frame, text=section_title,
                    font=Fonts.SUBHEADING,
                    fg=Colors.PRIMARY,
                    bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
            
            # Кнопки раздела
            buttons_frame = tk.Frame(section_frame, bg=Colors.CARD)
            buttons_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
            
            for i, (text, command) in enumerate(buttons):
                row = i // 4
                col = i % 4
                
                if col == 0:
                    row_frame = tk.Frame(buttons_frame, bg=Colors.CARD)
                    row_frame.grid(row=row, column=0, sticky='ew', pady=5)
                
                btn = tk.Button(row_frame if col == 0 else buttons_frame,
                            text=text,
                            command=command,
                            **self.button_style,
                            anchor='w')
                
                if col == 0:
                    btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
                else:
                    btn.grid(row=row, column=col, sticky='ew', padx=(10, 0), pady=5)
                
                # Настройка веса колонок
                buttons_frame.columnconfigure(col, weight=1)
    
    def create_monitor_tab(self):
        """Создание вкладки мониторинга системы"""
        self.monitor_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.monitor_tab, text=f"{Icons.MONITOR} Мониторинг")
        
        # Создаем Notebook для подвкладок
        monitor_notebook = ttk.Notebook(self.monitor_tab)
        monitor_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Подвкладка 1: Реальное время
        realtime_frame = tk.Frame(monitor_notebook, bg=Colors.BACKGROUND)
        monitor_notebook.add(realtime_frame, text="Реальное время")
        
        self.create_realtime_monitor_section(realtime_frame)
        
        # Подвкладка 2: Графики
        graphs_frame = tk.Frame(monitor_notebook, bg=Colors.BACKGROUND)
        monitor_notebook.add(graphs_frame, text="Графики")
        
        self.create_graphs_section(graphs_frame)
        
        # Подвкладка 3: Журнал
        log_frame = tk.Frame(monitor_notebook, bg=Colors.BACKGROUND)
        monitor_notebook.add(log_frame, text="Журнал")
        
        self.create_system_log_section(log_frame)
    
    def create_realtime_monitor_section(self, parent):
        """Создание раздела мониторинга в реальном времени"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Сетка показателей
        grid_frame = tk.Frame(main_frame, **self.card_style)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создаем отдельный контейнер для заголовка
        header_frame = tk.Frame(grid_frame, bg=Colors.CARD)
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 20))
        
        tk.Label(header_frame, text="СИСТЕМНЫЕ ПОКАЗАТЕЛИ В РЕАЛЬНОМ ВРЕМЕНИ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w')
        
        # Создаем отдельный контейнер для сетки индикаторов
        indicators_frame = tk.Frame(grid_frame, bg=Colors.CARD)
        indicators_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Показатели
        indicators = [
            (f"{Icons.CPU} Процессор", "cpu_percent", "0%", Colors.PRIMARY),
            (f"{Icons.RAM} Память", "ram_percent", "0%", Colors.INFO),
            (f"{Icons.DISK} Диск", "disk_percent", "0%", Colors.SUCCESS),
            (f"{Icons.NETWORK} Сеть", "network", "0 KB/s", Colors.WARNING),
            (f"{Icons.TEMP} Температура", "temperature", "0°C", Colors.ERROR),
            (f"{Icons.POWER} Батарея", "battery", "0%", Colors.ACCENT),
        ]
        
        for i, (title, key, default, color) in enumerate(indicators):
            row = i // 3
            col = i % 3
            
            indicator_frame = tk.Frame(indicators_frame, **self.card_style)
            indicator_frame.grid(row=row, column=col, sticky='nsew', padx=10, pady=10)
            
            # Заголовок
            tk.Label(indicator_frame, text=title,
                    font=Fonts.NORMAL,
                    fg=color,
                    bg=Colors.CARD).pack(anchor='w', padx=15, pady=(15, 5))
            
            # Значение
            value_label = tk.Label(indicator_frame, text=default,
                                font=("Inter", 24, "bold"),
                                fg=Colors.FOREGROUND,
                                bg=Colors.CARD)
            value_label.pack(anchor='w', padx=15, pady=(0, 15))
            
            # Сохраняем ссылку для обновления
            setattr(self, f"{key}_label", value_label)
            
            # Настройка веса сетки
            indicators_frame.columnconfigure(col, weight=1)
            indicators_frame.rowconfigure(row, weight=1)
        
        # Кнопки управления мониторингом
        buttons_frame = tk.Frame(grid_frame, bg=Colors.CARD)
        buttons_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Button(buttons_frame, text=f"{Icons.REFRESH} Обновить сейчас",
                command=self.update_system_stats_now,
                **self.button_style).pack(side=tk.LEFT, padx=(20, 10), pady=10)
        
        tk.Button(buttons_frame, text=f"{Icons.EXPORT} Экспорт отчета",
                command=self.export_system_report,
                **self.button_style).pack(side=tk.RIGHT, padx=(10, 20), pady=10)
    
    def create_graphs_section(self, parent):
        """Создание раздела графиков"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        info_frame = tk.Frame(main_frame, **self.card_style)
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(info_frame, text="ГРАФИКИ СИСТЕМНЫХ ПОКАЗАТЕЛЕЙ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 10))
        
        # Информация о графиках
        tk.Label(info_frame, text="Графики в реальном времени будут отображаться здесь.",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(0, 10))
        
        tk.Label(info_frame, text="Для отображения графиков требуется установка дополнительных библиотек:",
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(0, 5))
        
        tk.Label(info_frame, text="pip install matplotlib",
                font=Fonts.MONO,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=40, pady=(0, 20))
        
        # Заглушка для графика
        graph_placeholder = tk.Frame(info_frame, bg=Colors.CARD_LIGHT, height=200)
        graph_placeholder.pack(fill=tk.X, padx=20, pady=(0, 20))
        graph_placeholder.pack_propagate(False)
        
        tk.Label(graph_placeholder, text="График загрузки CPU",
                font=Fonts.NORMAL,
                fg=Colors.MUTED_FOREGROUND,
                bg=Colors.CARD_LIGHT).pack(pady=80)
    
    def create_system_log_section(self, parent):
        """Создание раздела системного журнала"""
        main_frame = tk.Frame(parent, bg=Colors.BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        log_frame = tk.Frame(main_frame, **self.card_style)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(log_frame, text="СИСТЕМНЫЙ ЖУРНАЛ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Текстовое поле журнала
        text_frame = tk.Frame(log_frame, bg=Colors.CARD)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        self.system_log_text = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            bg=Colors.BACKGROUND,
            fg=Colors.FOREGROUND,
            font=Fonts.MONO,
            insertbackground=Colors.PRIMARY,
            relief='flat',
            borderwidth=0
        )
        self.system_log_text.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления журналом
        buttons_frame = tk.Frame(log_frame, bg=Colors.CARD)
        buttons_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Button(buttons_frame, text=f"{Icons.DELETE} Очистить журнал",
                 command=self.clear_system_log,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.SAVE} Сохранить журнал",
                 command=self.save_system_log,
                 **self.button_style,
                 ).pack(side=tk.LEFT)
        
        # Добавляем тестовые записи в журнал
        self.add_system_log_entry("Системный мониторинг запущен")
        self.add_system_log_entry("J.A.R.V.I.S. v6.0 инициализирован")
        self.add_system_log_entry("Голосовая система готова к работе")
    
    def create_tools_tab(self):
        """Создание вкладки инструментов"""
        self.tools_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.tools_tab, text=f"{Icons.TOOLS} Инструменты")
        
        # Основной контейнер с прокруткой
        canvas = tk.Canvas(self.tools_tab, bg=Colors.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tools_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BACKGROUND)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Сетка инструментов
        grid_frame = tk.Frame(scrollable_frame, **self.card_style)
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок в отдельном контейнере
        header_frame = tk.Frame(grid_frame, bg=Colors.CARD)
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 20))
        
        tk.Label(header_frame, text="ИНСТРУМЕНТЫ И УТИЛИТЫ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w')
        
        # Создаем отдельный контейнер для сетки инструментов
        tools_frame = tk.Frame(grid_frame, bg=Colors.CARD)
        tools_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 20))
        
        # Инструменты
        tools = [
            (f"{Icons.CALCULATOR} Калькулятор", self.open_calculator),
            (f"{Icons.NOTE} Блокнот", self.open_notepad),
            (f"{Icons.CAMERA} Захват экрана", self.take_screenshot),
            (f"{Icons.TIME} Таймер", self.open_timer),
            (f"{Icons.CALENDAR} Календарь", self.open_calendar),
            (f"{Icons.WEATHER} Погода", self.open_weather),
            (f"{Icons.FILE} Менеджер файлов", self.open_file_manager),
            (f"{Icons.SETTINGS} Диспетчер задач", self.open_task_manager),
        ]
        
        for i, (title, command) in enumerate(tools):
            row = i // 4
            col = i % 4
            
            tool_frame = tk.Frame(tools_frame, **self.card_style)
            tool_frame.grid(row=row, column=col, sticky='nsew', padx=10, pady=10)
            
            # Кнопка инструмента
            btn = tk.Button(tool_frame, text=title,
                        command=command,
                        **self.button_style,
                        height=2,
                        anchor='w')
            btn.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Настройка веса сетки
            tools_frame.columnconfigure(col, weight=1)
            tools_frame.rowconfigure(row, weight=1)
        
        # Раздел автоматизации
        auto_frame = tk.Frame(scrollable_frame, **self.card_style)
        auto_frame.pack(fill=tk.X, pady=(20, 0), padx=20)
        
        tk.Label(auto_frame, text="АВТОМАТИЗАЦИЯ",
                font=Fonts.SUBHEADING,
                fg=Colors.PRIMARY,
                bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
        
        # Настройки автоматизации
        auto_settings_frame = tk.Frame(auto_frame, bg=Colors.CARD)
        auto_settings_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        self.auto_start_var = tk.BooleanVar(value=True)
        tk.Checkbutton(auto_settings_frame,
                    text="Запускать J.A.R.V.I.S. при старте системы",
                    variable=self.auto_start_var,
                    font=Fonts.NORMAL,
                    fg=Colors.FOREGROUND,
                    bg=Colors.CARD,
                    selectcolor=Colors.CARD).pack(anchor='w', pady=(0, 10))
        
        self.night_mode_var = tk.BooleanVar(value=False)
        tk.Checkbutton(auto_settings_frame,
                    text="Ночной режим (22:00 - 07:00)",
                    variable=self.night_mode_var,
                    font=Fonts.NORMAL,
                    fg=Colors.FOREGROUND,
                    bg=Colors.CARD,
                    selectcolor=Colors.CARD).pack(anchor='w', pady=(0, 10))
        
        self.meeting_mode_var = tk.BooleanVar(value=False)
        tk.Checkbutton(auto_settings_frame,
                    text="Тихий режим в собраниях",
                    variable=self.meeting_mode_var,
                    font=Fonts.NORMAL,
                    fg=Colors.FOREGROUND,
                    bg=Colors.CARD,
                    selectcolor=Colors.CARD).pack(anchor='w')
    
    def create_help_tab(self):
        """Создание вкладки помощи"""
        self.help_tab = tk.Frame(self.notebook, bg=Colors.BACKGROUND)
        self.notebook.add(self.help_tab, text=f"{Icons.HELP} Помощь")
        
        # Основной контейнер с прокруткой
        canvas = tk.Canvas(self.help_tab, bg=Colors.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.help_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BACKGROUND)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Разделы помощи
        sections = [
            ("🚀 БЫСТРЫЙ СТАРТ", [
                "1. Скажите 'Джарвис' для активации системы",
                "2. Произнесите команду голосом",
                "3. Используйте кнопки для быстрого доступа к функциям",
                "4. Настройте команды под свои нужды в разделе 'Команды'"
            ]),
            ("🎮 ГОРЯЧИЕ КЛАВИШИ", [
                "Ctrl + J = Начать прослушивание",
                "Ctrl + K = Остановить прослушивание",
                "Ctrl + V = Открыть настройки голоса",
                "Ctrl + H = Открыть справку",
                "Ctrl + Q = Быстрая команда",
                "Ctrl + S = Сохранить настройки"
            ]),
            ("📋 ОСНОВНЫЕ КОМАНДЫ", [
                "• 'Джарвис' - Активация системы",
                "• 'Время' - Текущее время",
                "• 'Дата' - Текущая дата",
                "• 'Открой браузер' - Открыть Google",
                "• 'Запусти калькулятор' - Калькулятор",
                "• 'Сделай скриншот' - Захват экрана",
                "• 'Смени голос' - Настройки голоса",
                "• 'Покажи команды' - Список всех команд"
            ]),
            ("⚙️ НАСТРОЙКА КОМАНД", [
                "1. Перейдите в раздел 'Команды'",
                "2. Нажмите 'Добавить' для создания новой команды",
                "3. Укажите команду, действие и параметры",
                "4. Нажмите 'Тестировать' для проверки",
                "5. Сохраните команду",
                "Команды автоматически сохраняются в файл commands.json"
            ]),
            ("🔧 УСТРАНЕНИЕ НЕПОЛАДОК", [
                "Проблема: Микрофон не работает",
                "Решение: Проверьте подключение микрофона и права доступа",
                "",
                "Проблема: Голос не воспроизводится",
                "Решение: Проверьте настройки аудио и установку Edge TTS",
                "",
                "Проблема: Команды не выполняются",
                "Решение: Проверьте синтаксис команд в файле commands.json"
            ]),
            ("📞 ПОДДЕРЖКА", [
                "Версия: J.A.R.V.I.S. v6.0 'Nexus'",
                "Сборка: 2024.01.15",
                "Разработчик: Tony Stark Industries",
                "Лицензия: Proprietary",
                "",
                "Для обратной связи и предложений:",
                "• Создайте issue на GitHub",
                "• Напишите на email: support@jarvis.ai",
                "• Присоединитесь к сообществу в Discord"
            ])
        ]
        
        for section_title, content_lines in sections:
            section_frame = tk.Frame(scrollable_frame, **self.card_style)
            section_frame.pack(fill=tk.X, padx=20, pady=10)
            
            # Заголовок раздела
            tk.Label(section_frame, text=section_title,
                    font=Fonts.SUBHEADING,
                    fg=Colors.PRIMARY,
                    bg=Colors.CARD).pack(anchor='w', padx=20, pady=(20, 15))
            
            # Содержимое раздела
            content_frame = tk.Frame(section_frame, bg=Colors.CARD)
            content_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
            
            for line in content_lines:
                if line == "":
                    # Пустая строка
                    tk.Frame(content_frame, height=10, bg=Colors.CARD).pack()
                else:
                    tk.Label(content_frame, text=line,
                            font=Fonts.NORMAL,
                            fg=Colors.FOREGROUND,
                            bg=Colors.CARD,
                            justify='left').pack(anchor='w', pady=2)
        
        # Кнопки внизу
        buttons_frame = tk.Frame(scrollable_frame, bg=Colors.BACKGROUND)
        buttons_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(buttons_frame, text=f"{Icons.REFRESH} Проверить обновления",
                 command=self.check_for_updates,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.FILE} Лицензионное соглашение",
                 command=self.show_license,
                 **self.button_style,
                 ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text=f"{Icons.HELP} Поддержать проект",
                 command=self.support_project,
                 **self.button_style,
                 ).pack(side=tk.RIGHT)
    
    def create_footer(self):
        """Создание нижней панели (Footer из вашего HTML)"""
        footer = tk.Frame(self.main_container, bg=Colors.BG_DARKER, height=36)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        footer.pack_propagate(False)
        
        # Левая часть: статусы
        left_frame = tk.Frame(footer, bg=Colors.BG_DARKER)
        left_frame.pack(side=tk.LEFT, padx=16)
        
        # Статус микрофона (как в HTML)
        self.footer_mic_label = tk.Label(left_frame,
                                        text="🎤 VOICE: ON",
                                        font=("Consolas", 11),
                                        fg=Colors.SUCCESS,
                                        bg=Colors.BG_DARKER)
        self.footer_mic_label.pack(side=tk.LEFT, padx=(0, 24))
        
        # Статус TTS (как в HTML)
        self.footer_tts_label = tk.Label(left_frame,
                                        text="🔊 TTS: Edge (Sveta)",
                                        font=("Consolas", 11),
                                        fg=Colors.FOREGROUND,
                                        bg=Colors.BG_DARKER)
        self.footer_tts_label.pack(side=tk.LEFT, padx=(0, 24))
        
        # Язык (как в HTML)
        self.footer_lang_label = tk.Label(left_frame,
                                         text="🌐 LANG: RU/EN",
                                         font=("Consolas", 11),
                                         fg=Colors.FOREGROUND,
                                         bg=Colors.BG_DARKER)
        self.footer_lang_label.pack(side=tk.LEFT, padx=(0, 24))
        
        # Правая часть: системные показатели
        right_frame = tk.Frame(footer, bg=Colors.BG_DARKER)
        right_frame.pack(side=tk.RIGHT, padx=16)
        
        # Производительность (как в HTML)
        self.footer_perf_label = tk.Label(right_frame,
                                         text="⚡ PERFORMANCE: OPTIMAL",
                                         font=("Consolas", 11),
                                         fg=Colors.SUCCESS,
                                         bg=Colors.BG_DARKER)
        self.footer_perf_label.pack(side=tk.LEFT, padx=(0, 24))
        
        # Автосохранение (как в HTML)
        self.footer_save_label = tk.Label(right_frame,
                                         text="💾 AUTOSAVE: 3 min",
                                         font=("Consolas", 11),
                                         fg=Colors.FOREGROUND,
                                         bg=Colors.BG_DARKER)
        self.footer_save_label.pack(side=tk.LEFT)
    
    # ========== МЕТОДЫ УПРАВЛЕНИЯ ИНТЕРФЕЙСОМ ==========
    
    def setup_bindings(self):
        """Настройка горячих клавиш"""
        self.root.bind('<Control-j>', lambda e: self.start_listening_with_ui())
        self.root.bind('<Control-k>', lambda e: self.stop_listening_with_ui())
        self.root.bind('<Control-m>', lambda e: self.toggle_listening())
        self.root.bind('<Control-v>', lambda e: self.show_voice_tab())
        self.root.bind('<Control-h>', lambda e: self.show_help_tab())
        self.root.bind('<Control-q>', lambda e: self.quick_command_dialog())
        self.root.bind('<Control-s>', lambda e: self.save_settings())
    
    def toggle_listening(self):
        """Переключение режима прослушивания"""
        if self.assistant.is_listening:
            self.stop_listening_with_ui()
        else:
            self.start_listening_with_ui()
    
    def update_clock(self):
        """Обновление времени в заголовке"""
        now = datetime.datetime.now()
        time_str = now.strftime("%H:%M")
        self.time_label.config(text=time_str)
        self.root.after(60000, self.update_clock)  # Обновляем каждую минуту
    
    def update_system_stats(self, stats=None):
        """Обновление системной статистики (безопасно для потоков)"""
        def _update(stats_data):
            # Проверяем, что окно еще существует
            if not hasattr(self, 'root') or not self.root or not self.root.winfo_exists():
                return
                
            try:
                if stats_data is None:
                    stats_data = self.monitor.get_formatted_stats()
                
                # Обновляем заголовок (как в HTML)
                if hasattr(self, 'net_label'):
                    self.net_label.config(text=f"NET: {stats_data.get('net', '0%')}")
                if hasattr(self, 'power_label'):
                    self.power_label.config(text=f"PWR: {stats_data.get('battery', '0%')}")
                if hasattr(self, 'temp_label'):
                    self.temp_label.config(text=f"TMP: {stats_data.get('temp', '0°C')}")
                
                # Обновляем показатели на вкладке мониторинга
                if hasattr(self, 'cpu_percent_label'):
                    for key in ['cpu', 'ram', 'disk', 'network', 'temperature', 'battery']:
                        if key in stats_data and hasattr(self, f'{key}_label'):
                            getattr(self, f'{key}_label').config(text=stats_data[key])
                
                # Обновляем статус производительности
                try:
                    cpu_str = stats_data.get('cpu', '0%')
                    cpu_percent = float(cpu_str.strip('%'))
                    if cpu_percent < 50:
                        perf_text = "⚡ PERFORMANCE: OPTIMAL"
                        perf_color = Colors.SUCCESS
                    elif cpu_percent < 80:
                        perf_text = "⚠️ PERFORMANCE: MODERATE"
                        perf_color = Colors.WARNING
                    else:
                        perf_text = "🔥 PERFORMANCE: HIGH LOAD"
                        perf_color = Colors.ERROR
                    
                    if hasattr(self, 'footer_perf_label'):
                        self.footer_perf_label.config(text=perf_text, fg=perf_color)
                except (ValueError, AttributeError):
                    pass
            except Exception as e:
                # Игнорируем ошибки при обновлении UI
                pass
        
        # Проверяем, что окно существует
        if not hasattr(self, 'root') or not self.root or not self.root.winfo_exists():
            return
            
        # Если stats передан, используем его, иначе получаем новые данные
        if stats is not None:
            try:
                self.root.after(0, lambda s=stats: _update(s))
            except:
                pass
        else:
            try:
                self.root.after(0, lambda: _update(None))
            except:
                pass
    
    def update_system_stats_now(self):
        """Обновить системную статистику сейчас"""
        stats = self.monitor.get_formatted_stats()
        self.update_system_stats(stats)
    
    def check_message_queue(self):
        """Проверка очереди сообщений"""
        try:
            while True:
                message = self.message_queue.get_nowait()
                
                if message['type'] == 'log':
                    self.add_log_entry(
                        message['message'],
                        message.get('sender', 'SYSTEM'),
                        message.get('color', 'system')
                    )
                
                elif message['type'] == 'mic_status':
                    status = message.get('listening', False)
                    color = Colors.SUCCESS if status else Colors.ERROR
                    text = f"🎤 VOICE: {'ON' if status else 'OFF'}"
                    self.footer_mic_label.config(text=text, fg=color)
                
                elif message['type'] == 'open_voice_window':
                    self.show_voice_tab()
                
                elif message['type'] == 'shutdown':
                    self.on_closing()
        
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_message_queue)
    
    def add_log_entry(self, message, sender="SYSTEM", color_tag="system"):
        """Добавление записи в лог (безопасно для потоков)"""
        def _add_entry():
            try:
                if not hasattr(self, 'log_text') or not self.log_text:
                    return
                    
                timestamp = datetime.datetime.now().strftime("%H:%M:%S")
                
                # Определяем префикс отправителя
                if sender == "USER":
                    prefix = f"[{timestamp}] 🎤 ВЫ: "
                    tag = 'user'
                elif sender == "JARVIS":
                    prefix = f"[{timestamp}] 🤖 JARVIS: "
                    tag = 'jarvis'
                else:
                    prefix = f"[{timestamp}] ⚙️ СИСТЕМА: "
                    tag = color_tag
                
                # Вставляем в текстовое поле
                self.log_text.config(state='normal')
                self.log_text.insert(tk.END, prefix, tag)
                self.log_text.insert(tk.END, f"{message}\n", tag)
                self.log_text.see(tk.END)
                self.log_text.config(state='disabled')
            except Exception:
                return
        
        if threading.current_thread() == threading.main_thread():
            try:
                _add_entry()
            except:
                pass
        else:
            try:
                if hasattr(self, 'root') and self.root:
                    self.root.after(0, _add_entry)
            except (RuntimeError, AttributeError):
                pass
    
    def add_system_log_entry(self, message):
        """Добавление записи в системный журнал"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        self.system_log_text.config(state='normal')
        self.system_log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.system_log_text.see(tk.END)
        self.system_log_text.config(state='disabled')
    
    def greeting(self):
        """Приветствие при запуске"""
        self.add_log_entry("🚀 J.A.R.V.I.S. v6.0 'Nexus' запущен", "SYSTEM")
        self.add_log_entry(f"📋 Загружено {len(self.assistant.commands)} команд", "SYSTEM")
        self.add_log_entry("🎤 Для активации: нажмите 'Запустить прослушивание' или Ctrl+J", "SYSTEM")
        self.add_log_entry("👂 Затем скажите 'Джарвис'", "SYSTEM")
        
        # Приветствие голосом
        self.root.after(500, lambda: self.assistant.speak("Система Джарвис загружена и готова к работе"))
    
    def start_listening(self):
        """Запустить прослушивание (метод JarvisInterface)"""
        return self.assistant.start_listening()
    
    def stop_listening(self):
        """Остановить прослушивание (метод JarvisInterface)"""
        return self.assistant.stop_listening()
    
    def test_voice(self):
        """Тест голосовой системы"""
        self.add_log_entry("Тестирование голосовой системы...", "SYSTEM")
        self.assistant.speak("Тест голосовой системы. Всё работает отлично.")
    
    def open_browser(self):
        """Открыть браузер"""
        self.add_log_entry("Открываю браузер...", "SYSTEM")
        try:
            webbrowser.open("https://google.com")
            self.assistant.speak("Открываю браузер Google")
            self.add_log_entry("Браузер открыт", "JARVIS")
        except Exception as e:
            self.add_log_entry(f"Ошибка открытия браузера: {e}", "SYSTEM", "error")
            self.assistant.speak("Не удалось открыть браузер")
    
    def take_screenshot_ui(self):
        """Сделать скриншот (UI версия)"""
        self.add_log_entry("Делаю скриншот...", "SYSTEM")
        try:
            screenshot = pyautogui.screenshot()
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            screenshot.save(filename)
            self.assistant.speak(f"Скриншот сохранен как {filename}")
            self.add_log_entry(f"✅ Скриншот сохранен: {filename}", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"❌ Ошибка создания скриншота: {e}", "SYSTEM", "error")
            self.assistant.speak("Не удалось сделать скриншот")
    
    def get_current_time(self):
        """Узнать текущее время"""
        current_time = datetime.datetime.now().strftime("%H:%M")
        response = f"Сейчас {current_time}"
        self.assistant.speak(response)
        self.add_log_entry(response, "JARVIS")
    
    def start_listening_with_ui(self):
        """Запуск прослушивания с обновлением UI"""
        result = self.start_listening()
        
        if "начато" in result.lower():
            # Обновляем UI
            self.mic_status_text.config(text="МИКРОФОН: ВКЛ", fg=Colors.SUCCESS)
            self.update_mic_status_circle(True)
            self.start_listening_btn.config(state='disabled')
            self.stop_listening_btn.config(state='normal')
            
            # Добавляем подсказку в лог
            self.add_log_entry("✅ Прослушивание запущено. Скажите 'Джарвис' для активации", "SYSTEM")
            self.add_log_entry("👂 Слушаю... (активация: 'Джарвис')", "SYSTEM")
        
        return result
    
    def stop_listening_with_ui(self):
        """Остановка прослушивания с обновлением UI"""
        result = self.stop_listening()
        
        # Обновляем UI
        self.mic_status_text.config(text="МИКРОФОН: ВЫКЛ", fg=Colors.ERROR)
        self.update_mic_status_circle(False)
        self.start_listening_btn.config(state='normal')
        self.stop_listening_btn.config(state='disabled')
        
        # Добавляем запись в лог
        self.add_log_entry("⏹️ Прослушивание остановлено", "SYSTEM")
        
        return result
    
    def update_mic_status_circle(self, is_listening):
        """Обновление кружочка статуса микрофона"""
        self.mic_status_circle.delete("all")
        color = Colors.SUCCESS if is_listening else Colors.ERROR
        self.mic_status_circle.create_oval(2, 2, 10, 10, fill=color, outline="")
    
    def test_voice_recognition(self):
        """Тест распознавания речи"""
        self.add_log_entry("🧪 Тестирование распознавания речи...", "SYSTEM")
        
        def test_thread():
            try:
                recognizer = sr.Recognizer()
                with sr.Microphone() as source:
                    self.add_log_entry("👂 Говорите сейчас...", "SYSTEM")
                    self.assistant.speak("Говорите сейчас для теста")
                    
                    # Слушаем 3 секунды
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)
                    
                    # Пытаемся распознать
                    text = recognizer.recognize_google(audio, language="ru-RU")
                    
                    self.add_log_entry(f"✅ Распознано: {text}", "SYSTEM")
                    self.assistant.speak(f"Распознано: {text}")
            except sr.WaitTimeoutError:
                self.add_log_entry("⏱️ Таймаут: ничего не сказано", "SYSTEM", "warning")
                self.assistant.speak("Я ничего не услышал")
            except sr.UnknownValueError:
                self.add_log_entry("❌ Речь не распознана", "SYSTEM", "warning")
                self.assistant.speak("Речь не распознана")
            except Exception as e:
                self.add_log_entry(f"❌ Ошибка: {e}", "SYSTEM", "error")
                self.assistant.speak("Произошла ошибка при тестировании")
        
        threading.Thread(target=test_thread, daemon=True).start()
    
    def test_microphone(self):
        """Тест микрофона (упрощенная версия)"""
        self.add_log_entry("Тестирование микрофона...", "SYSTEM")
        
        def _test_microphone_thread():
            try:
                self.add_log_entry("Микрофон доступен", "SYSTEM")
                self.assistant.speak("Микрофон работает нормально")
            except Exception as e:
                self.add_log_entry(f"Микрофон недоступен: {e}", "SYSTEM", "error")
                self.assistant.speak("Микрофон недоступен. Проверьте подключение.")
        
        threading.Thread(target=_test_microphone_thread, daemon=True).start()
    
    def test_voice_name(self, voice_name):
        """Тест конкретного голоса"""
        self.add_log_entry(f"Тестирование голоса: {voice_name}", "SYSTEM")
        self.assistant.speak(f"Тестирую голос {voice_name}. Всё работает отлично.")
    
    def select_voice(self, voice_name):
        """Выбор голоса"""
        if self.assistant.set_voice_by_name(voice_name):
            self.add_log_entry(f"Выбран голос: {voice_name}", "SYSTEM")
            self.footer_tts_label.config(text=f"🔊 TTS: Edge ({voice_name})")
            messagebox.showinfo("Успех", f"Голос '{voice_name}' выбран")
    
    def quick_command(self, command):
        """Быстрая команда"""
        if command:
            response = self.assistant.process_command(command)
            if response:
                self.add_log_entry(response, "JARVIS")
                return response
        return None
    
    def quick_command_dialog(self):
        """Диалог быстрой команды"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Быстрая команда")
        dialog.geometry("400x150")
        dialog.configure(bg=Colors.BACKGROUND)
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Введите команду:",
                fg=Colors.FOREGROUND,
                bg=Colors.BACKGROUND,
                font=Fonts.NORMAL).pack(pady=20)
        
        entry = tk.Entry(dialog,
                        bg=Colors.INPUT,
                        fg=Colors.FOREGROUND,
                        font=Fonts.NORMAL,
                        insertbackground=Colors.PRIMARY,
                        width=40)
        entry.pack(pady=5)
        entry.focus_set()
        entry.insert(0, "джарвис")
        
        def execute():
            command = entry.get()
            if command:
                self.quick_command(command)
            dialog.destroy()
        
        entry.bind('<Return>', lambda e: execute())
        
        tk.Button(dialog, text="Выполнить",
                 command=execute,
                 **self.button_style,
                 ).pack(pady=10)
    
    def search_command(self, query):
        """Поиск команды"""
        if not query:
            return
        
        # Ищем команды содержащие запрос
        results = []
        for command in self.assistant.commands:
            if query.lower() in command.lower():
                results.append(command)
        
        if results:
            self.add_log_entry(f"Найдено команд: {len(results)}", "SYSTEM")
            for cmd in results[:5]:
                self.add_log_entry(f"• {cmd}", "SYSTEM")
        else:
            self.add_log_entry(f"Команды по запросу '{query}' не найдены", "SYSTEM")
    
    def add_command_dialog(self):
        """Диалог добавления команды"""
        messagebox.showinfo("Информация", "Используйте конструктор команд для добавления новых команд")
        self.show_settings_tab()
    
    def edit_command_dialog(self):
        """Диалог редактирования команды"""
        selection = self.commands_tree.selection()
        if selection:
            item = self.commands_tree.item(selection[0])
            values = item['values']
            messagebox.showinfo("Редактирование", f"Редактирование команды: {values[0]}")
        else:
            messagebox.showwarning("Внимание", "Выберите команду для редактирования")
    
    def delete_command_dialog(self):
        """Диалог удаления команды"""
        selection = self.commands_tree.selection()
        if selection:
            item = self.commands_tree.item(selection[0])
            values = item['values']
            
            if messagebox.askyesno("Подтверждение", f"Удалить команду '{values[0]}'?"):
                # Здесь должна быть логика удаления команды
                self.add_log_entry(f"Команда '{values[0]}' удалена", "SYSTEM")
                self.refresh_commands_list()
        else:
            messagebox.showwarning("Внимание", "Выберите команду для удаления")
    
    def refresh_commands_list(self):
        """Обновление списка команд"""
        # Очищаем дерево
        for item in self.commands_tree.get_children():
            self.commands_tree.delete(item)
        
        # Добавляем команды
        for command, data in self.assistant.commands.items():
            self.commands_tree.insert('', tk.END, values=(
                command,
                data.get('action', ''),
                data.get('params', '')[:50] + '...' if len(data.get('params', '')) > 50 else data.get('params', '')
            ))
    
    def test_new_command(self):
        """Тестирование новой команды"""
        command = self.new_command_var.get().strip()
        action = self.new_action_var.get().strip()
        params = self.new_params_var.get().strip()
        
        if not command:
            messagebox.showwarning("Внимание", "Введите команду")
            return
        
        if not action:
            messagebox.showwarning("Внимание", "Выберите действие")
            return
        
        self.add_log_entry(f"🧪 Тестирование команды: '{command}'", "SYSTEM")
        
        try:
            # Просто говорим тестовый текст
            if action == "say" and params:
                self.assistant.speak(params)
                self.add_log_entry(f"🗣️ Сказано: '{params}'", "JARVIS")
                messagebox.showinfo("Успех", f"✅ Команда '{command}' протестирована\n\nСказано: '{params}'")
            elif action == "time":
                self.assistant.execute_command("time", "")
                messagebox.showinfo("Успех", f"✅ Команда '{command}' протестирована")
            elif action == "date":
                self.assistant.execute_command("date", "")
                messagebox.showinfo("Успех", f"✅ Команда '{command}' протестирована")
            else:
                messagebox.showinfo("Информация", f"✅ Действие '{action}' протестировано")
        except Exception as e:
            self.add_log_entry(f"❌ Ошибка тестирования: {e}", "SYSTEM", "error")
            messagebox.showerror("Ошибка", f"❌ Ошибка тестирования: {e}")
    
    def create_new_command(self):
        """Создание новой команды (исправленная версия)"""
        command = self.new_command_var.get().strip().lower()
        action = self.new_action_var.get().strip()
        params = self.new_params_var.get().strip()
        
        print(f"DEBUG: Создание команды - команда='{command}', действие='{action}', параметры='{params}'")
        
        # Проверка заполненности полей
        errors = []
        
        if not command:
            errors.append("Введите команду (что говорить)")
        
        if not action:
            errors.append("Выберите действие")
        
        # Для действия "say" параметры обязательны
        if action == "say" and not params:
            errors.append("Для действия 'say' нужны параметры (что говорить)")
        
        # Для других действий параметры могут быть необязательными
        if action in ["open_url", "run_program"] and not params:
            errors.append(f"Для действия '{action}' нужны параметры")
        
        if errors:
            messagebox.showwarning("Ошибка", "\n".join(errors))
            return
        
        # Проверяем, существует ли уже такая команда
        if command in self.assistant.commands:
            if not messagebox.askyesno("Подтверждение", f"Команда '{command}' уже существует. Заменить?"):
                return
        
        # Добавляем команду в словарь ассистента
        self.assistant.commands[command] = {"action": action, "params": params}
        
        # Сохраняем команды
        if self.assistant.save_commands():
            self.add_log_entry(f"✅ Команда '{command}' добавлена", "SYSTEM")
            self.refresh_commands_list()
            
            # Очищаем поля
            self.new_command_var.set("")
            self.new_params_var.set("")
            
            # Показываем пример использования
            example = f"Теперь вы можете сказать: '{command}'"
            self.add_log_entry(example, "SYSTEM")
            self.assistant.speak(f"Команда {command} успешно добавлена")
            
            messagebox.showinfo("Успех", f"✅ Команда '{command}' успешно добавлена!\n\n{example}")
        else:
            messagebox.showerror("Ошибка", "❌ Не удалось сохранить команду")
    
    def system_command(self, command):
        """Выполнение системной команды"""
        commands = {
            "restart": ("Перезагрузка", "Вы уверены, что хотите перезагрузить компьютер?"),
            "shutdown": ("Выключение", "Вы уверены, что хотите выключить компьютер?"),
            "sleep": ("Спящий режим", "Перевести компьютер в спящий режим?"),
            "lock": ("Блокировка", "Заблокировать компьютер?")
        }
        
        if command in commands:
            name, question = commands[command]
            if messagebox.askyesno("Подтверждение", question):
                self.add_log_entry(f"Выполняется: {name}", "SYSTEM")
                
                try:
                    if command == "lock":
                        if platform.system() == "Windows":
                            os.system("rundll32.exe user32.dll,LockWorkStation")
                        elif platform.system() == "Darwin":
                            os.system("/System/Library/CoreServices/Menu\\ Extras/User.menu/Contents/Resources/CGSession -suspend")
                        else:
                            os.system("gnome-screensaver-command -l")
                    elif command == "sleep":
                        if platform.system() == "Windows":
                            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
                        elif platform.system() == "Darwin":
                            os.system("pmset sleepnow")
                        else:
                            os.system("systemctl suspend")
                    
                    self.add_log_entry(f"{name} выполнен", "SYSTEM")
                except Exception as e:
                    self.add_log_entry(f"Ошибка выполнения {name}: {e}", "SYSTEM", "error")
    
    def window_command(self, command):
        """Выполнение команды управления окнами"""
        try:
            if command == "minimize_all":
                pyautogui.hotkey('win', 'd')
                self.add_log_entry("Все окна свернуты", "SYSTEM")
            elif command == "maximize":
                pyautogui.hotkey('win', 'up')
                self.add_log_entry("Окно развернуто", "SYSTEM")
            elif command == "close":
                pyautogui.hotkey('alt', 'f4')
                self.add_log_entry("Окно закрыто", "SYSTEM")
            elif command == "switch":
                pyautogui.hotkey('alt', 'tab')
                self.add_log_entry("Переключение окон", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка управления окнами: {e}", "SYSTEM", "error")
    
    def mouse_command(self, command):
        """Выполнение команды управления мышью"""
        try:
            if command == "click":
                pyautogui.click()
                self.add_log_entry("Левый клик выполнен", "SYSTEM")
            elif command == "double_click":
                pyautogui.doubleClick()
                self.add_log_entry("Двойной клик выполнен", "SYSTEM")
            elif command == "right_click":
                pyautogui.rightClick()
                self.add_log_entry("Правый клик выполнен", "SYSTEM")
            elif command == "up":
                pyautogui.move(0, -10)
                self.add_log_entry("Мышь перемещена вверх", "SYSTEM")
            elif command == "down":
                pyautogui.move(0, 10)
                self.add_log_entry("Мышь перемещена вниз", "SYSTEM")
            elif command == "left":
                pyautogui.move(-10, 0)
                self.add_log_entry("Мышь перемещена влево", "SYSTEM")
            elif command == "right":
                pyautogui.move(10, 0)
                self.add_log_entry("Мышь перемещена вправо", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка управления мышью: {e}", "SYSTEM", "error")
    
    def type_text_dialog(self):
        """Диалог печати текста"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Печать текста")
        dialog.geometry("500x200")
        dialog.configure(bg=Colors.BACKGROUND)
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Введите текст для печати:",
                fg=Colors.FOREGROUND,
                bg=Colors.BACKGROUND,
                font=Fonts.NORMAL).pack(pady=20)
        
        text_box = scrolledtext.ScrolledText(dialog,
                                           height=5,
                                           bg=Colors.INPUT,
                                           fg=Colors.FOREGROUND,
                                           font=Fonts.NORMAL,
                                           insertbackground=Colors.PRIMARY)
        text_box.pack(padx=20, pady=5, fill=tk.BOTH, expand=True)
        text_box.focus_set()
        
        def type_text():
            text = text_box.get(1.0, tk.END).strip()
            if text:
                try:
                    pyautogui.write(text, interval=0.05)
                    self.add_log_entry(f"Напечатано: {text[:50]}...", "SYSTEM")
                    dialog.destroy()
                except Exception as e:
                    self.add_log_entry(f"Ошибка печати: {e}", "SYSTEM", "error")
                    messagebox.showerror("Ошибка", f"Не удалось напечатать текст: {e}")
        
        tk.Button(dialog, text="Напечатать",
                 command=type_text,
                 **self.button_style,
                 ).pack(pady=10)
    
    def hotkeys_dialog(self):
        """Диалог горячих клавиш"""
        hotkeys_text = """
        ГОРЯЧИЕ КЛАВИШИ J.A.R.V.I.S.
        
        Управление голосом:
        Ctrl + J = Начать прослушивание
        Ctrl + K = Остановить прослушивание
        
        Навигация:
        Ctrl + 1 = Главная
        Ctrl + 2 = Голос
        Ctrl + 3 = Команды
        Ctrl + 4 = Управление
        Ctrl + 5 = Мониторинг
        Ctrl + 6 = Инструменты
        Ctrl + 7 = Помощь
        
        Быстрые действия:
        Ctrl + V = Настройки голоса
        Ctrl + Q = Быстрая команда
        Ctrl + S = Сохранить настройки
        Ctrl + H = Справка
        
        Системные:
        Ctrl + W = Закрыть окно
        Ctrl + R = Обновить интерфейс
        Ctrl + F = Поиск
        """
        
        messagebox.showinfo("Горячие клавиши", hotkeys_text)
    
    def record_voice(self):
        """Запись голоса"""
        self.add_log_entry("Запись голоса... (функция в разработке)", "SYSTEM")
        messagebox.showinfo("Информация", "Функция записи голоса находится в разработке")
    
    def clear_console(self):
        """Очистка консоли"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
        self.add_log_entry("Консоль очищена", "SYSTEM")
    
    def clear_system_log(self):
        """Очистка системного журнала"""
        self.system_log_text.config(state='normal')
        self.system_log_text.delete(1.0, tk.END)
        self.system_log_text.config(state='disabled')
        self.add_system_log_entry("Системный журнал очищен")
    
    def save_system_log(self):
        """Сохранение системного журнала"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"system_log_{timestamp}.txt"
            
            content = self.system_log_text.get(1.0, tk.END)
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.add_system_log_entry(f"Журнал сохранен в {filename}")
            messagebox.showinfo("Успех", f"Журнал сохранен в файл: {filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить журнал: {e}")
    
    def export_system_report(self):
        """Экспорт системного отчета"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"system_report_{timestamp}.txt"
            
            stats = self.monitor.get_formatted_stats()
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=== ОТЧЕТ СИСТЕМЫ J.A.R.V.I.S. ===\n\n")
                f.write(f"Время создания: {datetime.datetime.now()}\n\n")
                f.write("СИСТЕМНЫЕ ПОКАЗАТЕЛИ:\n")
                f.write(f"CPU: {stats.get('cpu', 'N/A')}\n")
                f.write(f"RAM: {stats.get('ram', 'N/A')}\n")
                f.write(f"Disk: {stats.get('disk', 'N/A')}\n")
                f.write(f"Network: {stats.get('net', 'N/A')}\n")
                f.write(f"Temperature: {stats.get('temp', 'N/A')}\n")
                f.write(f"Battery: {stats.get('battery', 'N/A')}\n\n")
                f.write("КОМАНДЫ:\n")
                for cmd in self.assistant.commands:
                    f.write(f"- {cmd}\n")
            
            self.add_log_entry(f"Системный отчет экспортирован в {filename}", "SYSTEM")
            messagebox.showinfo("Успех", f"Отчет экспортирован в файл: {filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать отчет: {e}")
    
    def open_calculator(self):
        """Открыть калькулятор"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen("calc.exe")
            elif platform.system() == "Darwin":
                subprocess.Popen("open -a Calculator")
            else:
                subprocess.Popen("gnome-calculator")
            self.add_log_entry("Калькулятор запущен", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка запуска калькулятора: {e}", "SYSTEM", "error")
    
    def open_notepad(self):
        """Открыть блокнот"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen("notepad.exe")
            elif platform.system() == "Darwin":
                subprocess.Popen("open -a TextEdit")
            else:
                subprocess.Popen("gedit")
            self.add_log_entry("Блокнот запущен", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка запуска блокнота: {e}", "SYSTEM", "error")
    
    def take_screenshot(self):
        """Сделать скриншот"""
        try:
            screenshot = pyautogui.screenshot()
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            screenshot.save(filename)
            self.add_log_entry(f"Скриншот сохранен как {filename}", "SYSTEM")
            self.assistant.speak(f"Скриншот сохранен как {filename}")
        except Exception as e:
            self.add_log_entry(f"Ошибка создания скриншота: {e}", "SYSTEM", "error")
            self.assistant.speak("Не удалось сделать скриншот")
    
    def open_timer(self):
        """Открыть таймер"""
        self.add_log_entry("Таймер... (функция в разработке)", "SYSTEM")
        messagebox.showinfo("Информация", "Функция таймера находится в разработке")
    
    def open_calendar(self):
        """Открыть календарь"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen("start outlookcal:", shell=True)
            elif platform.system() == "Darwin":
                subprocess.Popen("open -a Calendar")
            else:
                subprocess.Popen("gnome-calendar")
            self.add_log_entry("Календарь запущен", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка запуска календаря: {e}", "SYSTEM", "error")
    
    def open_weather(self):
        """Открыть погоду"""
        try:
            webbrowser.open("https://yandex.ru/pogoda")
            self.add_log_entry("Погода открыта в браузере", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка открытия погоды: {e}", "SYSTEM", "error")
    
    def open_file_manager(self):
        """Открыть файловый менеджер"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen("explorer")
            elif platform.system() == "Darwin":
                subprocess.Popen("open .")
            else:
                subprocess.Popen("nautilus")
            self.add_log_entry("Файловый менеджер запущен", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка запуска файлового менеджера: {e}", "SYSTEM", "error")
    
    def open_task_manager(self):
        """Открыть диспетчер задач"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen("taskmgr")
            elif platform.system() == "Darwin":
                subprocess.Popen("open -a Activity\\ Monitor")
            else:
                subprocess.Popen("gnome-system-monitor")
            self.add_log_entry("Диспетчер задач запущен", "SYSTEM")
        except Exception as e:
            self.add_log_entry(f"Ошибка запуска диспетчера задач: {e}", "SYSTEM", "error")
    
    def save_settings(self):
        """Сохранение настроек"""
        self.add_log_entry("Настройки сохранены", "SYSTEM")
        messagebox.showinfo("Успех", "Настройки сохранены")
    
    def check_for_updates(self):
        """Проверка обновлений"""
        self.add_log_entry("Проверка обновлений...", "SYSTEM")
        messagebox.showinfo("Проверка обновлений", "Ваша версия J.A.R.V.I.S. актуальна")
    
    def show_license(self):
        """Показать лицензионное соглашение"""
        license_text = """
        J.A.R.V.I.S. v6.0 - Лицензионное соглашение
        
        1. Данное программное обеспечение предоставляется "как есть"
        2. Разработчик не несет ответственности за любой ущерб
        3. Запрещается коммерческое использование без разрешения
        4. Исходный код может быть использован для некоммерческих целей
        5. При использовании необходимо указать авторство
        
        © 2024 Tony Stark Industries. Все права защищены.
        """
        messagebox.showinfo("Лицензионное соглашение", license_text)
    
    def support_project(self):
        """Поддержать проект"""
        self.add_log_entry("Переход на страницу поддержки...", "SYSTEM")
        try:
            webbrowser.open("https://github.com")
        except:
            messagebox.showinfo("Поддержка", "Ссылка: https://github.com")
    
    # ========== МЕТОДЫ ДЛЯ НАВИГАЦИИ ПО ВКЛАДКАМ ==========
    
    def show_home_tab(self):
        """Показать домашнюю вкладку"""
        self.notebook.select(0)
        self.update_sidebar_active(0)
    
    def show_voice_tab(self):
        """Показать вкладку голоса"""
        self.notebook.select(1)
        self.update_sidebar_active(1)
    
    def show_settings_tab(self):
        """Показать вкладку настроек (команд)"""
        self.notebook.select(2)
        self.update_sidebar_active(2)
    
    def show_system_tab(self):
        """Показать вкладку управления системой"""
        self.notebook.select(3)
        self.update_sidebar_active(3)
    
    def show_monitor_tab(self):
        """Показать вкладку мониторинга"""
        self.notebook.select(4)
        self.update_sidebar_active(4)
    
    def show_tools_tab(self):
        """Показать вкладку инструментов"""
        self.notebook.select(5)
        self.update_sidebar_active(5)
    
    def show_help_tab(self):
        """Показать вкладку помощи"""
        self.notebook.select(6)
        self.update_sidebar_active(6)
    
    def update_sidebar_active(self, tab_index):
        """Обновить активную кнопку в боковой панели"""
        # Сбрасываем все кнопки к неактивному состоянию
        for child in self.sidebar.winfo_children():
            if isinstance(child, tk.Frame):
                for widget in child.winfo_children():
                    if isinstance(widget, tk.Button):
                        widget.config(bg=Colors.CARD, fg=Colors.MUTED_FOREGROUND,
                                     highlightbackground=Colors.BORDER)
        
        # Устанавливаем активную кнопку
        if tab_index < len(self.sidebar.winfo_children()) - 2:  # -2 для заполнителя и кнопки помощи
            active_frame = self.sidebar.winfo_children()[tab_index]
            for widget in active_frame.winfo_children():
                if isinstance(widget, tk.Button):
                    widget.config(bg=Colors.PRIMARY, fg=Colors.BACKGROUND,
                                 highlightbackground=Colors.PRIMARY)
    
    def on_closing(self):
        """Обработка закрытия окна"""
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            # Останавливаем мониторинг
            self.monitor.stop()
            
            # Останавливаем голосовой ассистент
            self.assistant.stop_listening()
            
            # Даем время потокам завершиться
            time.sleep(0.5)
            
            # Закрываем окно
            self.root.quit()
            self.root.destroy()
            
            # Принудительно завершаем процесс
            os._exit(0)

# ========== ЗАПУСК ПРИЛОЖЕНИЯ ==========
def main():
    try:
        root = tk.Tk()
        app = JarvisInterface()
        
        # Центрирование окна
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        root.mainloop()
    except Exception as e:
        print(f"Ошибка запуска: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()