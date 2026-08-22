from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json

from app.core.websocket_manager import ws_manager

router = APIRouter()

@router.websocket("/buses/live")
async def websocket_buses_live(websocket: WebSocket):
    """WebSocket for live bus updates."""
    await ws_manager.connect(websocket, "buses_live")
    try:
        # Initial state payload
        await websocket.send_json({"type": "init", "data": "connected"})
        
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                action = msg.get("action")
                channel = msg.get("channel")
                
                if action == "subscribe" and channel:
                    # Logic to handle subscription for this connection
                    await websocket.send_json({"type": "subscribed", "channel": channel})
            except json.JSONDecodeError:
                pass
                
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "buses_live")

