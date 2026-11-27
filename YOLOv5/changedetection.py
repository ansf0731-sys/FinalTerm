import os
import cv2
import pathlib
import requests
from datetime import datetime, timezone

try:  # QODER-ADD: F1 realtime publisher (optional, only needs websocket-client)
    from ws_publisher import WsPublisher
except Exception:  # pragma: no cover
    WsPublisher = None

OWNER_TAG = '5799'  # QODER-ADD: F1 assignment requires owner tag 5799 in all test data


class ChangeDetection:
    result_prev = []
    # QODER-ADD (FN3): base URL is env-overridable so the same edge code can upload to
    # the local demo (default) or the hosted PythonAnywhere service without a code edit.
    # Only the variable NAME is documented; no credentials live in this file.
    HOST = os.environ.get('PHOTO_BLOG_BASE', 'http://127.0.0.1:8000').rstrip('/')
    # QODER-ADD (security): no default account/password in a public repository.
    username = os.environ.get('DJANGO_USERNAME', '')
    password = os.environ.get('DJANGO_PASSWORD', '')
    token = ''
    title = ''
    text = ''
    publisher = None  # QODER-ADD: F1
    _class_name = ''  # QODER-ADD: F1 subject class of current change
    _info = {}  # QODER-ADD: F1 conf/bbox of current change

    def __init__(self, names):
        self.result_prev = [0 for i in range(len(names))]
        # QODER-ADD (security): only authenticate when explicit env credentials exist.
        if not self.username or not self.password:
            print("[ChangeDetection] DJANGO_USERNAME/DJANGO_PASSWORD not set; token auth skipped")
            self.token = ''
        else:
            try:
                res = requests.post(self.HOST + '/api-token-auth/', {
                    'username': self.username,
                    'password': self.password,
                })
                res.raise_for_status()
                self.token = res.json()['token']
                print("[ChangeDetection] Token acquired: **** (masked)")
            except Exception as e:
                print(f"[ChangeDetection] Failed to acquire token: {e}")
                self.token = ''
        if self.token and WsPublisher is not None:  # QODER-ADD: F1 start WS publisher
            self.publisher = WsPublisher(self.token)

    def add(self, names, detected_current, save_dir, image, detected_info=None):
        self.title = ''
        self.text = ''
        self._class_name = ''  # QODER-ADD: F1
        self._info = {}  # QODER-ADD: F1
        changed = []  # QODER-ADD: F1 class indices that changed in this frame

        i = 0
        while i < len(self.result_prev):
            if self.result_prev[i] == 0 and detected_current[i] == 1:
                changed.append(i)  # QODER-ADD: F1
                self.text += names[i] + ' (' + OWNER_TAG + '), '  # QODER-ADD: F1 owner tag in text
            i += 1

        self.result_prev = detected_current[:]

        if changed:  # QODER-ADD: F1 pick the most confident changed class as event subject
            best_index, best_conf = changed[0], None
            for index in changed:
                conf = ((detected_info or {}).get(index) or {}).get('conf')
                if conf is not None and (best_conf is None or conf > best_conf):
                    best_index, best_conf = index, conf
            self._class_name = names[best_index]
            self._info = (detected_info or {}).get(best_index) or {}
            self.title = self._class_name + ' [' + OWNER_TAG + ']'  # QODER-ADD: F1 owner tag in title
            self.send(save_dir, image)

    def _publish_event(self, res):  # QODER-ADD: F1 send realtime event after successful upload
        if self.publisher is None:
            return
        try:
            payload = res.json()
        except ValueError:
            payload = {}
        info = self._info or {}
        event = {
            'event': 'change_detected',
            'image_id': payload.get('id'),
            'post_id': payload.get('id'),
            'title': payload.get('title', self.title),
            'class': self._class_name,
            'conf': info.get('conf'),
            'bbox': info.get('bbox'),
            'image_url': payload.get('image_url'),
            'owner_tag': OWNER_TAG,
            'ts': datetime.now(timezone.utc).isoformat(),
        }
        self.publisher.publish(event)

    def send(self, save_dir, image):
        now = datetime.now()
        today = datetime.now()

        save_path = os.path.join(os.getcwd(), save_dir, 'detected',
                                 str(today.year), str(today.month), str(today.day))
        pathlib.Path(save_path).mkdir(parents=True, exist_ok=True)

        full_path = os.path.join(save_path,
                                 f'{today.hour}-{today.minute}-{today.second}-{today.microsecond}.jpg')

        dst = cv2.resize(image, dsize=(320, 240), interpolation=cv2.INTER_AREA)
        cv2.imwrite(full_path, dst)

        if not self.token:
            print("[ChangeDetection] No token available, skipping upload")
            return

        headers = {
            'Authorization': 'Token ' + self.token,
            'Accept': 'application/json'
        }

        data = {
            'title': self.title,
            'text': self.text,
            'created_date': now.isoformat(),
            'published_date': now.isoformat()
        }

        try:
            file = {'image': open(full_path, 'rb')}
            res = requests.post(self.HOST + '/api_root/Post/',
                                data=data, files=file, headers=headers)
            print(f"[ChangeDetection] Upload result: {res.status_code}")
            file['image'].close()
            if res.status_code == 201:  # QODER-ADD: F1 notify subscribed clients
                self._publish_event(res)
        except Exception as e:
            print(f"[ChangeDetection] Upload failed: {e}")
