from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json

class RoomManager:
    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][username] = websocket
        await self.broadcast(room_id, {
            "type": "system",
            "message": f"{username} joined the room"
        })

    def disconnect(self, room_id: str, username: str):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        if room_id in self.rooms:
            for username, ws in list(self.rooms[room_id].items()):
                try:
                    await ws.send_json(payload)
                except:
                    pass

    def get_users(self, room_id: str) -> list:
        if room_id in self.rooms:
            return list(self.rooms[room_id].keys())
        return []

    async def handle_message(self, room_id: str, sender: str, data: dict):
        if data.get("type") == "message":
            text = data.get("text", "")
            if len(text) > 300:
                await self.rooms[room_id][sender].send_json({
                    "type": "error",
                    "detail": "Message is too long"
                })
            else:
                await self.broadcast(room_id, {
                    "type": "message",
                    "room_id": room_id,
                    "username": sender,
                    "text": text
                })

room_manager = RoomManager()