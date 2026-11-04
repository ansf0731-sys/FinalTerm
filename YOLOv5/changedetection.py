import os
import cv2
import pathlib
import requests
from datetime import datetime


class ChangeDetection:
    result_prev = []
    HOST = 'http://127.0.0.1:8000'
    username = os.environ.get('DJANGO_USERNAME', 'admin')
    password = os.environ.get('DJANGO_PASSWORD', 'password')
    token = ''
    title = ''
    text = ''

    def __init__(self, names):
        self.result_prev = [0 for i in range(len(names))]
        try:
            res = requests.post(self.HOST + '/api-token-auth/', {
                'username': self.username,
                'password': self.password,
            })
            res.raise_for_status()
            self.token = res.json()['token']
            print(f"[ChangeDetection] Token acquired: {self.token[:20]}...")
        except Exception as e:
            print(f"[ChangeDetection] Failed to acquire token: {e}")
            self.token = ''

    def add(self, names, detected_current, save_dir, image):
        self.title = ''
        self.text = ''
        change_flag = 0

        i = 0
        while i < len(self.result_prev):
            if self.result_prev[i] == 0 and detected_current[i] == 1:
                change_flag = 1
                self.title = names[i]
                self.text += names[i] + ", "
            i += 1

        self.result_prev = detected_current[:]

        if change_flag == 1:
            self.send(save_dir, image)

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
        except Exception as e:
            print(f"[ChangeDetection] Upload failed: {e}")
