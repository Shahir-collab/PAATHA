from typing import Dict, Set
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.channels: Dict[str, Set[WebSocket]] = {}
        
    async def connect(self, websocket: WebSocket, channel: str = "default"):
        await websocket.accept()
        if channel not in self.channels:
            self.channels[channel] = set()
        self.channels[channel].add(websocket)
        
    def disconnect(self, websocket: WebSocket, channel: str = "default"):
        if channel in self.channels and websocket in self.channels[channel]:
            self.channels[channel].remove(websocket)
            
    async def send_personal(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
        
    async def broadcast(self, message: str, channel: str):
        if channel in self.channels:
            for connection in self.channels[channel]:
                await connection.send_text(message)
                
    async def broadcast_all(self, message: str):
        for channel_connections in self.channels.values():
            for connection in channel_connections:
                await connection.send_text(message)
                
ws_manager = ConnectionManager()
