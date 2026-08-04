# core/llm.py
from datetime import datetime
from llama_cpp import Llama
from core.config import LLAMA_REPO_ID, LLAMA_FILENAME, logger


class SimpleLlama:
    def __init__(self):
        try:
            logger.info("🧠 Cargando Llama 3 en VRAM/RAM...")
            self.llm = Llama.from_pretrained(
                repo_id=LLAMA_REPO_ID, filename=LLAMA_FILENAME,
                n_threads=4, n_gpu_layers=35, verbose=False
            )
            logger.info("✅ Llama 3 Local listo.")
        except Exception as e:
            logger.error(f"Fallo crítico al levantar Llama: {e}")
            raise

    def generate_response(self, text):
        ahora = datetime.now().strftime('%H:%M del %A %d de %B de %Y')
        system_prompt = (
            "Eres GAS, asistente inteligente avanzado con control absoluto sobre Windows.\n"
            "1. Sé conciso, directo, eficiente. Elimina cortesías.\n"
            "2. No uses formato markdown. Usa texto plano para TTS.\n"
            f"3. Hora y fecha del sistema: {ahora}.\n"
            "4. Confirma ejecuciones si fueron procesadas por los scripts."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ]
        response = self.llm.create_chat_completion(
            messages=messages, max_tokens=90, temperature=0.4)
        return response['choices'][0]['message']['content'].strip()
