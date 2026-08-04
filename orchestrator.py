# orchestrator.py
import asyncio
import sounddevice as sd
from core.config import SAMPLERATE, logger
from core.audio_stt import SimpleSpeech
from core.audio_tts import SafeAudioTTS
from core.llm import SimpleLlama
from commands.registry import CommandDispatcher
from commands.system import SystemFunctions
from commands.tools import ToolFunctions


class CompleteAssistantAsync:
    def __init__(self):
        self.running = False
        self.command_queue = asyncio.Queue()
        self.tts_queue = asyncio.Queue()

        self.speech = SimpleSpeech()
        self.llama = SimpleLlama()
        self.tts = SafeAudioTTS()

        # Inyectamos los módulos en el Despachador de Comandos
        self.dispatcher = CommandDispatcher(
            [SystemFunctions(), ToolFunctions()])

    async def start_system(self):
        self.running = True
        print("\n" + "="*80)
        print("🚀 NÚCLEO ASÍNCRONO GAS PRO ACTIVO")
        print("🎤 Escuchando hardware... Di 'GAS' al inicio de tu orden.")
        print("="*80 + "\n")

        await asyncio.gather(
            self._audio_capture_loop(),
            self._process_commands_loop(),
            self._tts_playback_loop()
        )

    async def _audio_capture_loop(self):
        loop = asyncio.get_running_loop()
        event_queue = asyncio.Queue()

        def stream_callback(indata, frames, time, status):
            loop.call_soon_threadsafe(event_queue.put_nowait, bytes(indata))

        stream = sd.RawInputStream(
            samplerate=SAMPLERATE, blocksize=8000,
            dtype='int16', channels=1, callback=stream_callback
        )
        with stream:
            while self.running:
                audio_chunk = await event_queue.get()
                text = await loop.run_in_executor(None, self.speech.process_audio, audio_chunk)
                if text:
                    await self.command_queue.put(text)

    async def _process_commands_loop(self):
        loop = asyncio.get_running_loop()
        while self.running:
            text = await self.command_queue.get()
            text_lower = text.lower().strip()

            if not text_lower.startswith("gas"):
                self.command_queue.task_done()
                continue

            payload = text_lower[3:].strip()
            if not payload:
                self.command_queue.task_done()
                continue

            # 1. El Dispatcher intenta ejecutar el comando nativo (API Windows)
            response = self.dispatcher.process(payload)

            # 2. Si no es comando de sistema, delega a la Inteligencia (Llama 3)
            if response is None:
                response = await loop.run_in_executor(None, self.llama.generate_response, payload)

            if response:
                await self.tts_queue.put(response)
            self.command_queue.task_done()

    async def _tts_playback_loop(self):
        while self.running:
            text = await self.tts_queue.get()
            await self.tts.speak(text)
            self.tts_queue.task_done()
