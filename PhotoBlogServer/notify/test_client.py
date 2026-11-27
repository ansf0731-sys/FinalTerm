"""F1 verification client: authenticate, listen for realtime events, print latency.

QODER-ADD file: PhotoBlogServer/notify/test_client.py
Run (from PhotoBlogServer, Python 3.12 venv):
    .venv\\Scripts\\python.exe notify\\test_client.py --timeout 60
Options:
    --url      WebSocket relay address (default ws://127.0.0.1:8765)
    --http     Django base URL used to obtain a token (default http://127.0.0.1:8000)
    --username / --password   credentials for token auth (or DJANGO_USERNAME/DJANGO_PASSWORD)
    --timeout  seconds to keep listening (default 30, 0 = forever)
"""
import argparse
import asyncio
import json
import os
from datetime import datetime

import requests
import websockets


def fetch_token(http_base, username, password):
    res = requests.post(http_base + "/api-token-auth/", {"username": username, "password": password}, timeout=5)
    res.raise_for_status()
    token = res.json()["token"]
    print(f"[client] token acquired: {token[:12]}...")
    return token


async def listen(args, token):
    async with websockets.connect(args.url) as ws:
        await ws.send(json.dumps({"type": "auth", "token": token}))
        auth = json.loads(await ws.recv())
        print(f"[client] auth reply: {auth}")
        if auth.get("type") != "auth_ok":
            return 1

        await ws.send(json.dumps({"type": "ping"}))

        async def receiver():
            async for raw in ws:
                msg = json.loads(raw)
                if msg.get("type") == "event":
                    print_event(msg)
                elif msg.get("type") == "history":
                    events = msg.get("events") or []
                    print(f"[client] history: {len(events)} cached event(s)")
                    for event in events:
                        print_event(event, prefix="  history")
                elif msg.get("type") == "pong":
                    print("[client] pong (ping/pong ok)")
                else:
                    print(f"[client] {msg.get('type')}: {msg}")

        if args.timeout and args.timeout > 0:
            try:
                await asyncio.wait_for(receiver(), timeout=args.timeout)
            except asyncio.TimeoutError:
                print(f"[client] {args.timeout}s elapsed, closing")
        else:
            try:
                await receiver()
            except asyncio.CancelledError:
                pass
    return 0


def print_event(msg, prefix="[event]"):
    received = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(
        f"{prefix} {received} image_id={msg.get('image_id')} post_id={msg.get('post_id')} "
        f"class={msg.get('class')} conf={msg.get('conf')} bbox={msg.get('bbox')} "
        f"title={msg.get('title')!r} owner_tag={msg.get('owner_tag')} "
        f"service_latency_ms={msg.get('service_latency_ms')}"
    )


def main():
    parser = argparse.ArgumentParser(description="F1 WebSocket verification client")
    parser.add_argument("--url", default="ws://127.0.0.1:8765")
    parser.add_argument("--http", default="http://127.0.0.1:8000")
    # QODER-ADD (security): credentials come from flags or env, never hardcoded defaults.
    parser.add_argument("--username", default=os.environ.get("DJANGO_USERNAME", ""))
    parser.add_argument("--password", default=os.environ.get("DJANGO_PASSWORD", ""))
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if not args.username or not args.password:
        parser.error("set --username/--password or DJANGO_USERNAME/DJANGO_PASSWORD")

    token = fetch_token(args.http, args.username, args.password)
    try:
        return asyncio.run(listen(args, token))
    except KeyboardInterrupt:
        print("[client] stopped")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())