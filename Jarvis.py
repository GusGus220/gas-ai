# ==============================================================================
# PROYECTO IA: GAS PRO (Generative Assistant System) - CORE ASÍNCRONO MAESTRO
# Suite Avanzada de Automatización Local, Control de Windows y Servidor Remoto
# ==============================================================================

import urllib.parse
import locale
import calendar
import random
import math
import webbrowser
import subprocess
import io
import traceback
from datetime import datetime
import asyncio
import logging
import json
import sys
import os
import re

# base de datos
from collections import deque

# Capa de Comunicación en Red de Alta Velocidad (Sustituye a Flask)
from fastapi import FastAPI, WebSocket, Request
from fastapi.responses import JSONResponse
import uvicorn

# Capa de Ubicación, Distancias e Inteligencia Geográfica
import geocoder
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import feedparser

# Capa de Interacción Nativa con el Sistema Operativo y Hardware
import sounddevice as sd
import vosk
import edge_tts
from llama_cpp import Llama
import pygame
import pyautogui
import psutil
import pynput.keyboard as keyboard
import ctypes
from ctypes import wintypes

# ==================== CONFIGURACIÓN DE STACK LOCAL ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VOSK_MODEL_PATH = os.path.join(BASE_DIR, "models", "vosk-model-small-es-0.42")
LLAMA_REPO_ID = "QuantFactory/Meta-Llama-3-8B-Instruct-GGUF"
LLAMA_FILENAME = "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"
TTS_VOICE = "es-CO-SalomeNeural"
TTS_RATE = "+25%"
TTS_VOLUME = "-50%"
SAMPLERATE = 16000

NOTES_FILE = "jarvis_notes.txt"
REMINDERS_FILE = "jarvis_reminders.json"

# ==================== LOGGING ESTRUCTURADO ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('gas_pro_async.log', encoding='utf-8', mode='w')
    ]
)
logger = logging.getLogger("GAS_Pro")

# ==================== DECORADOR ======================


def comando(keywords):
    """Decorador para registrar funciones de automatización dinámicamente."""
    def decorator(func):
        func._command_keywords = keywords
        return func
    return decorator

# ==================== RECONOCIMIENTO DE VOZ LOCAL (STT) ====================


class SimpleSpeech:
    def __init__(self):
        if not os.path.exists(VOSK_MODEL_PATH):
            raise FileNotFoundError(
                f"Modelo Vosk no encontrado en: {VOSK_MODEL_PATH}")
        self.model = vosk.Model(VOSK_MODEL_PATH)
        self.recognizer = vosk.KaldiRecognizer(self.model, SAMPLERATE)
        logger.info(
            "✅ Reconocimiento de Voz Vosk configurado correctamente en local.")

    def process_audio(self, audio_data):
        try:
            if self.recognizer.AcceptWaveform(audio_data):
                result = json.loads(self.recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    logger.info(f"🗣️ Micrófono Detectado: {text}")
                    return text
        except Exception as e:
            logger.error(f"Error en callback del motor Vosk: {e}")
        return None

# ==================== MODELO DE LENGUAJE INTEGRADO (LLM) ====================


class SimpleLlama:
    def __init__(self):
        try:
            logger.info(
                "🧠 Cargando pesos de Llama 3 en memoria acelerada (GPU/RAM)...")
            self.llm = Llama.from_pretrained(
                repo_id=LLAMA_REPO_ID,
                filename=LLAMA_FILENAME,
                n_threads=4,
                n_gpu_layers=35,  # 🔥 MEJORA: Aceleración por Hardware VRAM activada
                verbose=False
            )
            logger.info(
                "✅ Llama 3 Local listo para el despacho de comandos Pro.")
        except Exception as e:
            logger.error(f"Fallo crítico al levantar Llama localmente: {e}")
            raise

    def generate_response(self, text):
        try:
            ahora = datetime.now().strftime('%H:%M del %A %d de %B de %Y')

            # PROMPT REDISEÑADO: Perfil de Operador Avanzado de Sistema Operativo
            system_prompt = (
                "Eres GAS (Generative Assistant System), un asistente de voz inteligente de nivel avanzado, "
                "diseñado con control absoluto sobre el sistema operativo Windows de esta estación de trabajo.\n\n"

                "DIRECTRICES ESTRICTAS DE RESPUESTA:\n"
                "1. Rol y Tono: Actúa como el núcleo central de comandos de la PC. Sé ultra-conciso, directo, eficiente "
                "y seguro. Elimina cortesías innecesarias como 'Claro, con gusto te ayudo'. Ve directo a la información.\n"
                "2. Salida de Voz Limpia (Formato TTS): Tienes estrictamente prohibido usar negritas (**), viñetas, guiones, "
                "asteriscos o estructuras de código en tu respuesta. Tu salida debe ser exclusivamente texto continuo y "
                "plano, optimizado para una reproducción de audio fluida y natural.\n"
                f"3. Datos de Entorno: La hora y fecha actual de la máquina es {ahora}.\n"
                "4. Confirmación de Entorno: Si el usuario te solicita una acción del sistema (como cerrar un proceso o ventana) "
                "que ya fue interceptada por los scripts nativos del core, confirma la ejecución de manera integrada y natural."
            )

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ]

            response = self.llm.create_chat_completion(
                messages=messages,
                max_tokens=90,  # Respuestas rápidas para priorizar la velocidad en producción
                temperature=0.4  # Menor creatividad, mayor precisión técnica
            )
            return response['choices'][0]['message']['content'].strip()
        except Exception as e:
            logger.error(f"Error en la inferencia del modelo local Llama: {e}")
            return "Error en la matriz de lenguaje. Instrucción no procesada."

# ==================== SÍNTESIS DE VOZ ASÍNCRONA (TTS) ====================


class SafeAudioTTS:
    def __init__(self):
        self.audio_enabled = True
        self.pygame_ready = False
        self._init_mixer()
        logger.info(
            f"🔊 Salida TTS lista. Estado de hardware de reproducción: {'ON' if self.audio_enabled else 'OFF'}")

    def _init_mixer(self):
        try:
            pygame.mixer.pre_init(frequency=22050, size=-
                                  16, channels=2, buffer=512)
            pygame.mixer.init()
            self.pygame_ready = True
        except Exception as e:
            logger.error(
                f"⚠️ Mezclador Pygame inaccesible: {e}. Despliegue en modo redundante de texto.")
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
            logger.error(f"Fallo en la cadena TTS asíncrona: {e}")

    async def _stream_and_play(self, text):
        try:
            communicate = edge_tts.Communicate(
                text, voice=TTS_VOICE, rate=TTS_RATE, volume=TTS_VOLUME)
            audio_buffer = io.BytesIO()

            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])

            if audio_buffer.tell() == 0:
                return
            audio_buffer.seek(0)

            # 🔥 MEJORA: Reproducción directa desde RAM, latencia cero en I/O
            pygame.mixer.music.load(audio_buffer, 'mp3')
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.05)

            pygame.mixer.music.unload()
        except Exception as e:
            logger.warning(
                f"Aviso en la ejecución del stream de audio temporal: {e}")

# ==================== SUITE DE AUTOMATIZACIÓN DE WINDOWS (PARTE 1) ====================


class CompleteSystemFunctions:
    def __init__(self):
        self.realtime_available = True
        self.reminders = self._load_reminders()

        self.keyboard_controller = keyboard.Controller()
        self.geocoders_nominatim = Nominatim(
            user_agent="gas_pro_automation_system")

        self.news_rss_feeds = {
            "technology": "https://www.xataka.com/feed",
            "science": "https://www.cienciaplus.com/rss/cienciaplus.xml",
            "general": "https://ep00.epimg.net/rss/elpais/portada.xml"
        }

        try:
            locale.setlocale(locale.LC_TIME, 'Spanish_Peru')
        except:
            pass

    def _load_reminders(self):
        try:
            if os.path.exists(REMINDERS_FILE):
                with open(REMINDERS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.warning(
                f"Error al abrir persistencia de recordatorios: {e}")
            return []

    def _save_reminders(self):
        try:
            with open(REMINDERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Fallo de escritura en JSON de recordatorios: {e}")

    def handle_command(self, text):
        text_lower = text.lower().strip()

        # === CONTROL MULTIMEDIA NATIVO (Pynput Fijo) ===
        if any(word in text_lower for word in ["reproduce", "play", "música", "canción", "pon"]):
            return self._send_media_signal("play_pause", "Transmitiendo señal multimedia de reproducción.")
        elif any(word in text_lower for word in ["pausa", "pause", "para"]):
            return self._send_media_signal("play_pause", "Señal multimedia de pausa enviada.")
        elif any(word in text_lower for word in ["siguiente", "next", "adelante"]):
            return self._send_media_signal("next", "Saltando a la siguiente pista.")
        elif any(word in text_lower for word in ["anterior", "previous", "atrás"]):
            return self._send_media_signal("previous", "Retornando a la pista previa.")

        # === CONTROL DE HARDWARE DE SONIDO REAL DE WINDOWS ===
        elif "volumen sistema" in text_lower:
            return self._change_system_volume(text_lower)
        elif "silenciar sistema" in text_lower:
            return self._toggle_system_mute()

        # === LANZADOR DE APLICACIONES ===
        elif "abre" in text_lower or "abrir" in text_lower:
            return self._launch_app(text_lower)

        # === INTELIGENCIA GEOGRÁFICA ===
        elif "distancia" in text_lower and ("de" in text_lower and "a" in text_lower):
            return self._calculate_geodesic_distance(text_lower)
        elif "ubicación" in text_lower or "donde estoy" in text_lower:
            return self._fetch_ip_location()

        return None

    def _send_media_signal(self, action, success_msg):
        try:
            if action == "play_pause":
                self.keyboard_controller.press(keyboard.Key.media_play_pause)
                self.keyboard_controller.release(keyboard.Key.media_play_pause)
            elif action == "next":
                self.keyboard_controller.press(keyboard.Key.media_next)
                self.keyboard_controller.release(keyboard.Key.media_next)
            elif action == "previous":
                self.keyboard_controller.press(keyboard.Key.media_previous)
                self.keyboard_controller.release(keyboard.Key.media_previous)
            return success_msg
        except Exception as e:
            return f"Fallo al inyectar código multimedia por hardware: {e}"

    def _change_system_volume(self, text):
        try:
            if "subir" in text or "aumentar" in text:
                for _ in range(8):
                    pyautogui.press('volumeup')
                return "Volumen maestro de Windows incrementado."
            elif "bajar" in text or "disminuir" in text:
                for _ in range(8):
                    pyautogui.press('volumedown')
                return "Volumen maestro de Windows disminuido."
            elif "máximo" in text:
                for _ in range(50):
                    pyautogui.press('volumeup')
                return "Volumen configurado al tope máximo de hardware."
            return "Especifica una acción válida de volumen: subir, bajar o maximizar."
        except Exception as e:
            return f"Excepción en el despachador de audio de Windows: {e}"

    def _toggle_system_mute(self):
        try:
            pyautogui.press('volumemute')
            return "Estado de silencio alternado en la tarjeta de sonido."
        except Exception as e:
            return f"Error en interrupción de silencio: {e}"

    def _launch_app(self, text):
        try:
            if "chrome" in text or "navegador" in text:
                subprocess.Popen(["cmd", "/c", "start chrome"], shell=True)
                return "Inicializando Google Chrome en el escritorio."
            elif "bloc de notas" in text or "notepad" in text:
                subprocess.Popen(["notepad"])
                return "Desplegando instancia de Bloc de notas."
            elif "calculadora" in text:
                subprocess.Popen(["calc"])
                return "Abriendo Calculadora del sistema."
            elif "explorador" in text or "archivos" in text:
                subprocess.Popen(["explorer"])
                return "Abriendo Explorador de archivos de Windows."
            return "Aplicación externa no indexada en la suite Pro."
        except Exception as e:
            return f"Error de llamada al subproceso de Windows: {e}"

    def _calculate_geodesic_distance(self, text):
        try:
            words = text.split()
            if "de" in words and "a" in words:
                de_idx = words.index("de")
                a_idx = words.index("a")
                c1 = " ".join(words[de_idx+1:a_idx])
                c2 = " ".join(words[a_idx+1:])

                l1 = self.geocoders_nominatim.geocode(c1)
                l2 = self.geocoders_nominatim.geocode(c2)

                if l1 and l2:
                    dist = geodesic((l1.latitude, l1.longitude),
                                    (l2.latitude, l2.longitude)).kilometers
                    return f"La distancia métrica lineal entre {c1} y {c2} es de {dist:.0f} kilómetros."
            return "Formato erróneo. Intenta con: calcula la distancia de Piura a Lima."
        except Exception as e:
            return f"Error en la consulta cartográfica: {e}"

    def _fetch_ip_location(self):
        try:
            g = geocoder.ip('me')
            if g.city and g.country:
                return f"Coordenadas de red aproximadas localizadas en {g.city}, {g.country}."
            return "Imposible resolver la geolocalización de red local."
        except Exception as e:
            return f"Error al procesar la IP pública: {e}"

    def _get_current_weather(self):
        try:
            g = geocoder.ip('me')
            city = g.city if g.city else "Piura"
            url = f"http://wttr.in/{city}?format=j1"
            res = subprocess.check_output(["curl", "-s", url]).decode('utf-8')
            data = json.loads(res)
            curr = data['current_condition'][0]
            return f"Métricas del clima en {city}. Temperatura: {curr['temp_C']} grados, Humedad: {curr['humidity']}%, Condición: {curr['weatherDesc'][0]['value']}."
        except Exception as e:
            return "Servidor meteorológico wttr.in fuera de línea temporalmente."

    def _get_system_performance(self):
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            return f"Diagnóstico de hardware activo. Carga de CPU al {cpu} por ciento. Uso de memoria RAM al {ram} por ciento. Ocupación de disco principal al {disk} por ciento."
        except Exception as e:
            return f"Imposible extraer telemetría del sistema operativo: {e}"

    def _execute_screenshot(self):
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            path = os.path.join(
                desktop, f"captura_pro_{datetime.now().strftime('%H%M%S')}.png")
            pyautogui.screenshot().save(path)
            return "Captura del monitor guardada de forma limpia en tu escritorio de Windows."
        except Exception as e:
            return f"Fallo en la API gráfica de PyAutoGUI: {e}"

    def _execute_google_search(self, text):
        query = text.replace("buscar en google", "").strip()
        if query:
            webbrowser.open(
                f"https://www.google.com/search?q={urllib.parse.quote(query)}")
            return f"Abriendo consulta de búsqueda para {query} en el navegador web."
        return "Indica explícitamente el término que deseas indexar en Google."

    def _handle_note_io(self, text):
        try:
            content = text.replace("nota", "").replace("apunta", "").strip()
            if not content:
                return "Especifica el bloque de texto que se inyectará en la nota."
            with open(NOTES_FILE, 'a', encoding='utf-8') as f:
                f.write(
                    f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {content}\n")
            return f"Registro inyectado con éxito en la bitácora local: {content}"
        except Exception as e:
            return f"Error en la escritura de E/S en disco: {e}"

    def _handle_reminder_io(self, text):
        try:
            content = text.replace("recuerda", "").replace(
                "recordatorio", "").strip()
            if not content:
                return "Indica el recordatorio que deseas agendar en el planificador."
            self.reminders.append(
                {"text": content, "created": datetime.now().isoformat()})
            self._save_reminders()
            return f"Evento agendado en el planificador local: {content}"
        except Exception as e:
            return f"Fallo en el volcado JSON de recordatorios: {e}"

    # === AUTOMATIZACIÓN AVANZADA DE VENTANAS POR INTERRUPCIONES DE API WINDOWS ===
    def _close_active_window(self):
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            # Macro nativa WM_CLOSE de Windows para forzar el cierre sin delays
            ctypes.windll.user32.PostMessageW(hwnd, 0x0010, 0, 0)
            return "Señal de terminación de proceso de ventana activa despachada."
        except Exception as e:
            return f"Error al interactuar con user32.dll: {e}"

    def _maximize_active_window(self):
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            # 3 representa la macro de escalado SW_MAXIMIZE
            ctypes.windll.user32.ShowWindow(hwnd, 3)
            return "Ventana activa maximizada por interrupción de hardware."
        except Exception as e:
            return f"Error al modificar el estado de la ventana: {e}"

    def _minimize_active_window(self):
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            # 6 representa la macro de minimización SW_MINIMIZE
            ctypes.windll.user32.ShowWindow(hwnd, 6)
            return "Ventana activa minimizada de forma limpia."
        except Exception as e:
            return f"Fallo en la llamada nativa a ShowWindow: {e}"

# ==================== ORQUESTADOR DE INTERRUPCIONES ASÍNCRONAS ====================


class CompleteAssistantAsync:
    def __init__(self):
        self.running = False

        # Migración de Infraestructura: Colas Asíncronas nativas de alto rendimiento
        self.command_queue = asyncio.Queue()
        self.tts_queue = asyncio.Queue()

        # Instanciación limpia y encapsulada de los módulos locales de IA y Hardware
        self.speech = SimpleSpeech()
        self.llama = SimpleLlama()
        self.tts = SafeAudioTTS()
        self.functions = CompleteSystemFunctions()

    async def start_system(self):
        self.running = True
        logger.info(
            "🚀 ENTORNO ASÍNCRONO INICIADO - CORRIENDO TAREAS CONCURRENTES EN PRODUCCIÓN")
        print("\n" + "="*80)
        print("🤖 ARCHIVO MAESTRO DE AUTOMATIZACIÓN 'GAS PRO' INICIALIZADO")
        print("🎤 Escuchando hardware de sonido local... Di 'GAS' al inicio de tu orden.")
        print("="*80 + "\n")

        # Lanzamiento paralelo unificado en el Bucle de Eventos global de asyncio
        await asyncio.gather(
            self._audio_capture_loop(),
            self._process_commands_loop(),
            self._tts_playback_loop()
        )

    async def _audio_capture_loop(self):
        """Bucle de captura no bloqueante optimizado que mitiga por completo el Input Overflow"""
        loop = asyncio.get_running_loop()
        event_queue = asyncio.Queue()

        def stream_callback(indata, frames, time, status):
            if status:
                loop.call_soon_threadsafe(
                    logger.warning, f"Estado del driver físico de entrada: {status}")
            # Volcado inmediato de bytes para liberar la tarjeta de sonido
            loop.call_soon_threadsafe(event_queue.put_nowait, bytes(indata))

        # 🔧 SOLUCIÓN OVERFLOW: Búfer expandido a 8000 muestras fijas
        stream = sd.RawInputStream(
            samplerate=SAMPLERATE,
            blocksize=8000,
            dtype='int16',
            channels=1,
            callback=stream_callback
        )

        with stream:
            while self.running:
                audio_chunk = await event_queue.get()
                # Aislamiento de la inferencia pesada acústica fuera del event loop principal
                text = await loop.run_in_executor(None, self.speech.process_audio, audio_chunk)
                if text:
                    await self.command_queue.put(text)

    async def _process_commands_loop(self):
        """Manejador lógico reactivo de colas de control"""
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

            logger.info(f"⚡ Orden limpia identificada: {payload}")

            # Intenta primero validar interrupción por scripts nativos de automatización de Windows
            response = self.functions.handle_command(payload)

            # Si la suite devuelve None, se delega de inmediato el prompt optimizado a Llama 3
            if response is None:
                response = await loop.run_in_executor(None, self.llama.generate_response, payload)

            if response:
                await self.tts_queue.put(response)

            self.command_queue.task_done()

    async def _tts_playback_loop(self):
        """Despachador asíncrono nativo para la síntesis de edge-tts"""
        while self.running:
            text = await self.tts_queue.get()
            await self.tts.speak(text)
            self.tts_queue.task_done()


# ==================== CAPA DE SERVIDOR REMOTO MÓVIL (FASTAPI + WEBSOCKETS) ====================
app = FastAPI()
assistant_instance = CompleteAssistantAsync()


@app.get("/api/status")
async def get_server_network_status():
    return JSONResponse(content={"status": "online", "timestamp": datetime.now().isoformat()})


@app.websocket("/ws/mobile")
async def websocket_mobile_endpoint(websocket: WebSocket):
    """Canal WebSocket reactivo puro para el control inalámbrico desde el dispositivo móvil"""
    await websocket.accept()
    logger.info(
        "📱 Terminal de control móvil emparejada con éxito mediante WebSocket seguro de FastAPI.")
    try:
        while True:
            data = await websocket.receive_json()
            command = data.get("command", "").strip()

            if command:
                # Inyección directa de la orden remota a la cola central del asistente
                await assistant_instance.command_queue.put(f"gas {command}")
                await websocket.send_json({
                    "status": "ejecutando",
                    "msg": f"Instrucción de red redirigida al core principal de la PC: {command}"
                })
    except Exception as e:
        logger.warning(f"Conexión remota finalizada o interrumpida: {e}")

# ==================== ORQUESTADOR GENERAL DE ARRANQUE ====================


async def main_async_orchestrator():
    try:
        # Servidor Uvicorn administrando las llamadas HTTP/WS de FastAPI de forma paralela
        config = uvicorn.Config(app, host="0.0.0.0",
                                port=5000, log_level="warning")
        web_server = uvicorn.Server(config)

        logger.info(
            "🌐 Servidor Web Móvil en producción activo en: http://localhost:5000")

        # Concurrencia real unificada sobre el mismo Bucle de Eventos sin redundancias de inicialización
        await asyncio.gather(
            web_server.serve(),
            assistant_instance.start_system()
        )
    except KeyboardInterrupt:
        print("\n👋 ¡Entorno GAS PRO finalizado de forma limpia! Sistema cerrado correctamente.")
    except Exception as e:
        logger.error(
            f"Fallo crítico en el despachador maestro de arranque: {e}")

if __name__ == "__main__":
    # Arranca la suite completa bajo el nuevo paradigma asíncrono
    asyncio.run(main_async_orchestrator())
