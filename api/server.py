# api/server.py
from fastapi import FastAPI, WebSocket
from fastapi.responses import JSONResponse
from datetime import datetime
from core.config import logger

app = FastAPI()


@app.get("/api/status")
async def get_status():
    return JSONResponse(content={"status": "online", "timestamp": datetime.now().isoformat()})


@app.websocket("/ws/mobile")
async def websocket_mobile(websocket: WebSocket):
    await websocket.accept()
    logger.info("📱 WebSocket: Terminal móvil enlazada.")

    # Extraemos la instancia de IA inyectada desde main.py
    assistant = app.state.assistant
    try:
        while True:
            data = await websocket.receive_json()
            command = data.get("command", "").strip()
            if command:
                await assistant.command_queue.put(f"gas {command}")
                await websocket.send_json({
                    "status": "ejecutando",
                    "msg": f"Comando despachado: {command}"
                })
    except Exception as e:
        logger.warning(f"Conexión remota cerrada: {e}")
