# core/audio_tts.py
import asyncio
import io
import pygame
import edge_tts
from core.config import TTS_VOICE, TTS_RATE, TTS_VOLUME, logger


class SafeAudioTTS:
    def __init__(self):
        self.audio_enabled = True
        self.pygame_ready = False
        self._init_mixer()
        logger.info(
            f"🔊 Salida TTS lista. Modo de hardware: {'ON' if self.audio_enabled else 'OFF'}")

    def _init_mixer(self):
        try:
            pygame.mixer.pre_init(frequency=22050, size=-
                                  16, channels=2, buffer=512)
            pygame.mixer.init()
            self.pygame_ready = True
        except Exception as e:
            logger.error(f"⚠️ Pygame inaccesible: {e}. Despliegue en texto.")
            self.audio_enabled = False

    async def speak(self, text):
        try:
            clean_text = text.replace(
                "**", "").replace("*", "").replace("- ", "").replace("• ", "")
            print(f"\n🤖 GAS [PRO]: {clean_text}\n")

            if self.audio_enabled and self.pygame_ready:
                await self._stream_and_play(clean_text)
            else:
                await asyncio.sleep(max(1, len(clean_text.split()) * 0.2))
        except Exception as e:
            logger.error(f"Fallo TTS asíncrona: {e}")

    async def _stream_and_play(self, text):
        communicate = edge_tts.Communicate(
            text, voice=TTS_VOICE, rate=TTS_RATE, volume=TTS_VOLUME)
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])

        if audio_buffer.tell() == 0:
            return
        audio_buffer.seek(0)

        pygame.mixer.music.load(audio_buffer, 'mp3')
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.05)
        pygame.mixer.music.unload()
