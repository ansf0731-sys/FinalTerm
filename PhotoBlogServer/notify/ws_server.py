"""F1 realtime WebSocket relay for the Intruder Detection service.

QODER-ADD file: PhotoBlogServer/notify/ws_server.py
- Edge publishes change-detection events to this process.
- Authenticated clients (Android / test client) receive broadcasts.
- The existing Django HTTP API on :8000 is not modified.

Run (from PhotoBlogServer, Python 3.12 venv):
    .venv\\Scripts\\python.exe notify\\ws_server.py
Environment variables (names only):
    WS_HOST, WS_PORT
"""
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import django
from asgiref.sync import sync_to_async
from websockets.asyncio.server import serve

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rest_framework.authtoken.models import Token  # noqa: E402

WS_HOST = os.environ.get("WS_HOST", "0.0.0.0")
WS_PORT = int(os.environ.get("WS_PORT", "8765"))
MAX_HISTORY = 20

# websocket -> username (only authenticated clients are broadcast targets)
clients = {}
history = []


def log(message):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def _lookup_user(token):
    if not token:
        return None
    token_obj = Token.objects.select_related("user").filter(key=token).first()
    return token_obj.user.username if token_obj else None


async def authenticate(token):
    return await sync_to_async(_lookup_user, thread_sensitive=True)(token)


def _latency_ms(edge_ts):
    try:
        edge = datetime.fromisoformat(edge_ts.replace("Z", "+00:00"))
        if edge.tzinfo is None:
            edge = edge.replace(tzinfo=timezone.utc)
        return round((datetime.now(timezone.utc) - edge).total_seconds() * 1000, 1)
    except Exception:
        return None


async def broadcast_event(sender, message):
    event = {k: v for k, v in message.items() if k != "type"}
    event["service_recv_ts"] = datetime.now(timezone.utc).isoformat()
    latency = _latency_ms(event.get("ts"))
    if latency is not None:
        event["service_latency_ms"] = latency

    history.append(event)
    if len(history) > MAX_HISTORY:
        history.pop(0)

    payload = json.dumps({"type": "event", **event}, ensure_ascii=False)
    dead = []
    delivered = 0
    for ws, username in list(clients.items()):
        if ws is sender:
            continue
        try:
            await ws.send(payload)
            delivered += 1
            log(f"SEND -> {username}")
        except Exception as exc:
            log(f"SEND FAIL user={username}: {exc}")
            dead.append(ws)
    for ws in dead:
        clients.pop(ws, None)

    log(
        "BROADCAST "
        f"image_id={event.get('image_id')} post_id={event.get('post_id')} "
        f"class={event.get('class')} conf={event.get('conf')} "
        f"title={event.get('title')!r} edge_latency_ms={latency} "
        f"delivered={delivered}"
    )


async def handler(websocket):
    remote = getattr(websocket, "remote_address", None)
    username = None
    try:
        raw = await asyncio.wait_for(websocket.recv(), timeout=10)
        message = json.loads(raw)
        if message.get("type") != "auth":
            await websocket.close(1008, "auth required")
            return

        username = await authenticate(message.get("token"))
        if not username:
            await websocket.send(json.dumps({"type": "auth_error", "reason": "invalid token"}))
            await websocket.close(1008, "invalid token")
            log(f"AUTH FAIL remote={remote}")
            return

        clients[websocket] = username
        await websocket.send(json.dumps({"type": "auth_ok", "username": username}))
        if history:
            await websocket.send(json.dumps({"type": "history", "events": history[-10:]}, ensure_ascii=False))
        log(f"AUTH OK user={username} remote={remote} clients={len(clients)}")

        async for raw in websocket:
            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send(json.dumps({"type": "error", "reason": "invalid json"}))
                continue

            msg_type = message.get("type")
            if msg_type == "event":
                await broadcast_event(websocket, message)
            elif msg_type == "ping":
                await websocket.send(json.dumps({"type": "pong"}))
            else:
                await websocket.send(json.dumps({"type": "error", "reason": "unknown type"}))
    except asyncio.TimeoutError:
        log(f"AUTH TIMEOUT remote={remote}")
    except Exception as exc:
        log(f"CONNECTION END user={username} remote={remote}: {exc}")
    finally:
        if websocket in clients:
            clients.pop(websocket, None)
            log(f"DISCONNECT user={username} clients={len(clients)}")


async def main():
    log(f"WS server listening on ws://{WS_HOST}:{WS_PORT}")
    async with serve(handler, WS_HOST, WS_PORT, ping_interval=20, ping_timeout=20):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log("stopped")