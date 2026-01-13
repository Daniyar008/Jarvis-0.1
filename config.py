# Конфигурация приложения JARVIS

APP_CONFIG = {
    "name": "J.A.R.V.I.S.",
    "version": "1.0.0",
    "author": "Tony Stark",
    "hotkey": "ctrl+alt+j",
    "autostart": False,
    "theme": "dark",
    "language": "ru"
}

# Настройки голоса
VOICE_CONFIG = {
    "rate": 200,  # Скорость речи
    "volume": 1.0,  # Громкость
    "voice_id": 0  # ID голоса
}

# Настройки распознавания
RECOGNITION_CONFIG = {
    "language": "ru-RU",
    "energy_threshold": 300,
    "pause_threshold": 0.8
}