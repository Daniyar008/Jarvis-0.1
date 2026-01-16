import tkinter as tk
import pyttsx3
import threading

class VoiceTestGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Тест голоса в GUI")
        self.root.geometry("400x300")
        
        self.engine = None
        self.init_tts()
        
        self.setup_ui()
    
    def init_tts(self):
        try:
            self.engine = pyttsx3.init()
            voices = self.engine.getProperty('voices')
            print(f"Найдено голосов: {len(voices)}")
            for v in voices:
                print(f"  - {v.name}")
            
            # Устанавливаем русский голос
            for voice in voices:
                if 'russian' in str(voice.languages).lower():
                    self.engine.setProperty('voice', voice.id)
                    print(f"Установлен голос: {voice.name}")
                    break
                    
            self.engine.setProperty('rate', 180)
            self.engine.setProperty('volume', 1.0)
            
        except Exception as e:
            print(f"Ошибка инициализации TTS: {e}")
            self.engine = None
    
    def setup_ui(self):
        tk.Label(self.root, text="Тест голоса в GUI", font=("Arial", 16)).pack(pady=20)
        
        tk.Label(self.root, text="Введите текст для произнесения:").pack(pady=10)
        
        self.text_entry = tk.Entry(self.root, width=40)
        self.text_entry.pack(pady=10)
        self.text_entry.insert(0, "Привет, я Джарвис")
        
        tk.Button(self.root, text="🗣️ Произнести", command=self.speak_text, 
                 bg="green", fg="white", font=("Arial", 12)).pack(pady=20)
        
        tk.Button(self.root, text="Тест 1", command=lambda: self.test_speak("Тест номер один")).pack(pady=5)
        tk.Button(self.root, text="Тест 2", command=lambda: self.test_speak("Тест номер два")).pack(pady=5)
        tk.Button(self.root, text="Тест 3", command=lambda: self.test_speak("Тест номер три")).pack(pady=5)
        
        tk.Button(self.root, text="Выход", command=self.root.quit, bg="red", fg="white").pack(pady=20)
    
    def speak_text(self):
        text = self.text_entry.get()
        if text and self.engine:
            threading.Thread(target=self._speak, args=(text,), daemon=True).start()
    
    def test_speak(self, text):
        if self.engine:
            threading.Thread(target=self._speak, args=(text,), daemon=True).start()
    
    def _speak(self, text):
        try:
            print(f"Говорю: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
            print("Готово")
        except Exception as e:
            print(f"Ошибка произнесения: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceTestGUI(root)
    root.mainloop()