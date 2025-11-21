from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from typing import Dict
import requests
import jwt

app = FastAPI(title="Real-time Chat")

# Foydalanuvchilar websocket bilan
clients: Dict[str, WebSocket] = {}

# DRF auth service token verify URL

AUTH_SERVICE_VERIFY_URL = "http://auth_service:8000/api/token/verify/"

def verify_jwt(token: str) -> str | None:
    """Tokenni DRF auth service bilan tekshiradi."""

    # ENG MUHIM QO‘SHIMCHA
    headers = {
        "Content-Type": "application/json",
        "Host": "localhost"     # ← Django uchun to‘g‘ri host shu
    }

    try:
        res = requests.post(
            AUTH_SERVICE_VERIFY_URL,
            json={"token": token},
            headers=headers,
            timeout=5
        )
    except Exception:
        return None

    if res.status_code == 200:
        data = jwt.decode(token, options={"verify_signature": False})
        return data.get("user_id")

    return None


@app.websocket("/ws/chat")
async def chat_endpoint(websocket: WebSocket, token: str = Query(...)):
    username = verify_jwt(token)
    if not username:
        await websocket.close(code=1008)  # Unauthorized
        return

    await websocket.accept()
    clients[username] = websocket
    await broadcast_message(f"{username} joined the chat", sender=None)

    try:
        while True:
            data = await websocket.receive_text()
            await broadcast_message(data, sender=username)
    except WebSocketDisconnect:
        clients.pop(username, None)
        await broadcast_message(f"{username} left the chat", sender=None)

async def broadcast_message(message: str, sender: str | None):
    """Xabarni barcha ulanishlarga yuboradi (except sender)"""
    to_remove = []
    for user, client_ws in clients.items():
        if user == sender:
            continue
        try:
            if sender:
                await client_ws.send_text(f"{sender}: {message}")
            else:
                await client_ws.send_text(f"{message}")
        except:
            to_remove.append(user)
    for user in to_remove:
        clients.pop(user, None)