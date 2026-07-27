import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from database import SessionLocal
from models import Scan
from security import decode_access_token
from ws_manager import manager

router = APIRouter()


@router.websocket("/ws/scans/{scan_id}")
async def scan_progress(websocket: WebSocket, scan_id: uuid.UUID) -> None:
    token = websocket.query_params.get("token")
    if token is None:
        await websocket.close(code=4401)
        return

    try:
        user_id = decode_access_token(token)
    except Exception:
        await websocket.close(code=4401)
        return

    db = SessionLocal()
    try:
        scan = db.get(Scan, scan_id)
    finally:
        db.close()

    if scan is None or scan.user_id != user_id:
        await websocket.close(code=4404)
        return

    await manager.connect(scan_id, websocket)
    try:
        while True:
            # This channel is server -> client only; block here just to detect disconnects.
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(scan_id)
