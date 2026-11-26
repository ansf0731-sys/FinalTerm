# QODER-ADD: F1 realtime event publisher (Edge -> WebSocket relay)
# Publishes change-detection events to PhotoBlogServer/notify/ws_server.py over WebSocket.
# Uses websocket-client (threaded, synchronous) to stay compatible with the Python 3.8 YOLO venv.
import json
import os
import queue
import threading
import time

try:
    from websocket import create_connection
except ImportError:  # websocket-client not installed -> F1 disabled, upload still works
    create_connection = None

WS_URL = os.environ.get('F1_WS_URL', 'ws://127.0.0.1:8765')


class WsPublisher:
    """Background WebSocket publisher with auth + auto-reconnect.

    Events are queued in memory; while disconnected they wait and are sent
    after the next successful (re)connect. Only the last 100 events are kept.
    """

    def __init__(self, token, ws_url=None):
        self.ws_url = ws_url or WS_URL
        self.token = token
        self._queue = queue.Queue(maxsize=100)
        self._stop = threading.Event()
        self.connected = False
        self._thread = None
        if not token or create_connection is None:
            print('[WsPublisher] disabled (missing token or websocket-client)')
            return
        self._thread = threading.Thread(target=self._run, name='f1-ws-publisher', daemon=True)
        self._thread.start()

    def publish(self, event):
        """Queue one event dict for the relay (non-blocking, never raises)."""
        try:
            self._queue.put_nowait(event)
        except queue.Full:
            print('[WsPublisher] queue full, dropping event')

    def _connect(self):
        ws = create_connection(self.ws_url, timeout=5)
        ws.send(json.dumps({'type': 'auth', 'token': self.token}))
        reply = json.loads(ws.recv())
        if reply.get('type') != 'auth_ok':
            ws.close()
            raise RuntimeError('auth rejected: %s' % reply)
        print('[WsPublisher] authenticated as %s' % reply.get('username'))
        return ws

    def _run(self):
        backoff = 1
        while not self._stop.is_set():
            ws = None
            try:
                ws = self._connect()
                self.connected = True
                backoff = 1
                while not self._stop.is_set():
                    try:
                        event = self._queue.get(timeout=1)
                    except queue.Empty:
                        continue
                    ws.send(json.dumps({'type': 'event', **event}, ensure_ascii=False))
                    print('[WsPublisher] sent event image_id=%s post_id=%s class=%s' % (
                        event.get('image_id'), event.get('post_id'), event.get('class')))
            except Exception as e:
                print('[WsPublisher] connection lost: %s (retry in %ss)' % (e, backoff))
            finally:
                self.connected = False
                if ws is not None:
                    try:
                        ws.close()
                    except Exception:
                        pass
            if self._stop.is_set():
                break
            time.sleep(backoff)
            backoff = min(backoff * 2, 10)

    def close(self):
        self._stop.set()