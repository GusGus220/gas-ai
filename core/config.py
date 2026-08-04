# core/config.py
import os
import logging

# Rutas Dinámicas y Absolutas
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOSK_MODEL_PATH = os.path.join(BASE_DIR, "models", "vosk-model-small-es-0.42")
LLAMA_REPO_ID = "QuantFactory/Meta-Llama-3-8B-Instruct-GGUF"
LLAMA_FILENAME = "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"

# Configuración de Hardware
TTS_VOICE = "es-CO-SalomeNeural"
TTS_RATE = "+25%"
TTS_VOLUME = "-50%"
SAMPLERATE = 16000

# Archivos Locales de Memoria
NOTES_FILE = os.path.join(BASE_DIR, "jarvis_notes.txt")
REMINDERS_FILE = os.path.join(BASE_DIR, "jarvis_reminders.json")

# Configuración del Logger Pro


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - [%(levelname)s] - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(os.path.join(
                BASE_DIR, 'gas_pro_async.log'), encoding='utf-8', mode='w')
        ]
    )
    return logging.getLogger("GAS_Pro")


logger = setup_logging()
