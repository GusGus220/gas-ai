# commands/system.py
import subprocess
import ctypes
import pyautogui
import pynput.keyboard as keyboard
from commands.registry import comando


class SystemFunctions:
    def __init__(self):
        self.keyboard = keyboard.Controller()

    @comando(["reproduce", "play", "música", "pon"])
    def play_media(self, text):
        self.keyboard.press(keyboard.Key.media_play_pause)
        self.keyboard.release(keyboard.Key.media_play_pause)
        return "Transmitiendo señal de reproducción multimedia."

    @comando(["pausa", "pause", "para"])
    def pause_media(self, text):
        self.keyboard.press(keyboard.Key.media_play_pause)
        self.keyboard.release(keyboard.Key.media_play_pause)
        return "Pausando multimedia activa."

    @comando(["volumen sistema"])
    def change_system_volume(self, text):
        if "subir" in text or "aumentar" in text:
            for _ in range(8):
                pyautogui.press('volumeup')
            return "Volumen incrementado."
        elif "bajar" in text or "disminuir" in text:
            for _ in range(8):
                pyautogui.press('volumedown')
            return "Volumen disminuido."
        elif "máximo" in text:
            for _ in range(50):
                pyautogui.press('volumeup')
            return "Volumen configurado al tope máximo."
        return "Especifica subir, bajar o maximizar el volumen."

    @comando(["silenciar sistema", "mute"])
    def toggle_mute(self, text):
        pyautogui.press('volumemute')
        return "Silenciador de hardware activado."

    @comando(["abre", "abrir"])
    def launch_app(self, text):
        if "chrome" in text or "navegador" in text:
            subprocess.Popen(["cmd", "/c", "start chrome"], shell=True)
            return "Google Chrome inicializado."
        elif "bloc de notas" in text or "notepad" in text:
            subprocess.Popen(["notepad"])
            return "Bloc de notas en ejecución."
        return "Aplicación no indexada en mi base de datos de inicio rápido."

    @comando(["cerrar ventana", "cierra la ventana"])
    def close_active_window(self, text):
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        ctypes.windll.user32.PostMessageW(hwnd, 0x0010, 0, 0)
        return "Ventana activa destruida."
