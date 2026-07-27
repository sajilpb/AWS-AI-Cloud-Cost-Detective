import asyncio
import uuid

from fastapi import WebSocket


class ConnectionManager:
    """Tracks the single active WebSocket connection per scan and broadcasts progress events to it."""

    def __init__(self) -> None:
        self._connections: dict[uuid.UUID, WebSocket] = {}
        self._lock = asyncio.Lock()

    async def connect(self, scan_id: uuid.UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections[scan_id] = websocket

    async def disconnect(self, scan_id: uuid.UUID) -> None:
        async with self._lock:
            self._connections.pop(scan_id, None)

    async def send(self, scan_id: uuid.UUID, event: dict) -> None:
        websocket = self._connections.get(scan_id)
        if websocket is None:
            return
        try:
            await websocket.send_json(event)
        except Exception:
            await self.disconnect(scan_id)


manager = ConnectionManager()
