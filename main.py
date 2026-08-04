# main.py
import asyncio
import uvicorn
from api.server import app
from orchestrator import CompleteAssistantAsync
from core.config import logger


async def main_async_orchestrator():
    # Instanciamos el sistema pesado
    assistant = CompleteAssistantAsync()

    # Lo inyectamos al servidor web para unir ambos mundos
    app.state.assistant = assistant

    # Configuramos el servidor móvil
    config = uvicorn.Config(app, host="0.0.0.0",
                            port=5000, log_level="warning")
    web_server = uvicorn.Server(config)

    logger.info("🌐 Servidor Web FastAPI corriendo en: http://localhost:5000")

    # Lanzamos el servidor y el asistente al mismo tiempo en el bucle asíncrono
    await asyncio.gather(
        web_server.serve(),
        assistant.start_system()
    )

if __name__ == "__main__":
    try:
        asyncio.run(main_async_orchestrator())
    except KeyboardInterrupt:
        print("\n👋 ¡Matando proceso de forma limpia! Sistema desconectado.")
