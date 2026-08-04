# core/audio_stt.py
import os
import json
import vosk
from core.config import VOSK_MODEL_PATH, SAMPLERATE, logger


class SimpleSpeech:
    def __init__(self):
        if not os.path.exists(VOSK_MODEL_PATH):
            raise FileNotFoundError(
                f"Modelo Vosk no encontrado en: {VOSK_MODEL_PATH}")
        self.model = vosk.Model(VOSK_MODEL_PATH)
        self.recognizer = vosk.KaldiRecognizer(self.model, SAMPLERATE)
        logger.info("✅ Reconocimiento de Voz Vosk configurado correctamente.")

    def process_audio(self, audio_data):
        try:
            if self.recognizer.AcceptWaveform(audio_data):
                result = json.loads(self.recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    logger.info(f"🗣️ Micrófono Detectado: {text}")
                    return text
        except Exception as e:
            logger.error(f"Error en motor Vosk: {e}")
        return None
