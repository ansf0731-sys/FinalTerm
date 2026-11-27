# Django와 YOLO를 이용한 침입자 감시 시스템

## 프로젝트 개요

본 프로젝트는 YOLOv5 객체 감지 기술을 활용하여 침입자를 감지하고, 감지된 이미지를 Django 기반의 블로그 서버에 자동으로 업로드하는 시스템입니다. Android 앱을 통해 감지된 게시물을 실시간으로 조회할 수 있습니다.

## 시스템 구성도

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   YOLOv5        │  HTTP   │  PhotoBlogServer │  HTTP   │  PhotoViewer    │
│  (Edge Client)  │ ──────> │  (Django Server) │ <────── │  (Android App)  │
│                 │  REST   │                  │  REST   │                 │
│  - 객체 감지     │  API    │  - 게시물 저장    │  API    │  - 게시물 조회   │
│  - 변화 감지     │         │  - 이미지 관리    │         │  - 이미지 표시   │
│  - 자동 업로드   │         │  - REST API 제공  │         │  - 최신화 기능   │
└─────────────────┘         └──────────────────┘         └─────────────────┘
       │                            │                            │
       │                            │                            │
       ▼                            ▼                            ▼
   USB/WebCam              SQLite DB + Media              Mobile Device
```

<!-- QODER-ADD: F1/F2 확장 기능 안내. 원본 구조/내용은 수정하지 않고 아래 링크만 추가. -->
## F1/F2 확장 기능 (QODER-ADD)

- **F1 실시간 Change Detection 알림(WebSocket)**: [F1_README.md](F1_README.md)
- **F2 AI 이미지 블로그 검색 챗봇(Streamlit + LangChain + Ollama)**: [ai/README.md](ai/README.md)

```bash
# 1) Django (Python 3.12 venv 로 재구성)
cd PhotoBlogServer && ./.venv/Scripts/python.exe manage.py runserver 0.0.0.0:8000

# 2) F1 WebSocket 중계 (새 터미널, 기본 ws://0.0.0.0:8765)
cd PhotoBlogServer && ./.venv/Scripts/python.exe notify/ws_server.py

# 3) F2 Streamlit 챗봇 (새 터미널, 기본 http://0.0.0.0:8501)
cd ai && ./.venv/Scripts/streamlit.exe run app.py

# 4) Edge / Android 는 기존 실행 방법과 동일 (상세: F1_README.md §4)
```

환경 변수는 **이름만** 정의한다(값은 로컬에서 설정): `WS_HOST`, `WS_PORT`, `F1_WS_URL`,
`DJANGO_USERNAME`, `DJANGO_PASSWORD`, `F1_USERNAME`, `F1_PASSWORD`(Android `local.properties`),
`F2_CHAT_URL`(Android `local.properties`), `OLLAMA_MODEL`, `OLLAMA_BASE_URL`,
`PHOTOBLOG_DB`, `PHOTOBLOG_MEDIA_BASE`.

<!-- QODER-ADD (FN3): 호스팅/제출 정보 — 엣지 업로드 대상과 프로덕션 오버레이의 변수 이름만 추가 기재. -->
추가(호스팅·제출 준비용, 값은 적지 않음): `PHOTO_BLOG_BASE`(엣지가 업로드할 Service base URL, 기본 `http://127.0.0.1:8000`),
`DJANGO_SETTINGS_MODULE=config.settings_production`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOST`,
`DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_MEDIA_ROOT`, `DJANGO_SQLITE_PATH`, `DJANGO_LOG_LEVEL`.
배포 절차와 스크립트는 `deploy/pythonanywhere/`(WS 릴레이·Streamlit·Ollama는 무료 티어 제한으로 미호스팅 → 앱은 30초 폴링 폴백).
호스팅 DB 시딩은 저장소에 동봉된 실측 데이터로 재현한다: `python manage.py seed_5799`
(`blog/fixtures/seed_5799.json` + `seed_5799_media/` 54장, 제목 태그 `5799`, 멱등 — `pa_deploy.sh` 4단계에서 자동 실행).

| 제출 항목 | 값 |
| --- | --- |
| 서비스 URL | https://ansf.pythonanywhere.com |
| 소스코드 | https://github.com/ansf0731-sys/FinalTerm (branch `main`) |
| 최종 발표 자료 | [FinalTerm. 보고서_GUOYANRONG2020105799.pptx](<FinalTerm. 보고서_GUOYANRONG2020105799.pptx>) |
| 조회용 계정 | 제출 패키지 `url.txt` 참조(비밀번호·DRF 토큰은 저장소에 없음, 토큰은 제출 직전 재발급) |
| 증빙 | 최종 보고서 PPT에 데모 영상 임베드, 원본 mp4/캡처는 제출 폴더 `증빙_evidence/` |

## 폴더 구조

```
ROOT/
├── PhotoBlogServer/          # Django 서버
│   ├── blog/                 # 블로그 앱
│   │   ├── migrations/       # 데이터베이스 마이그레이션
│   │   ├── static/           # CSS, JS 등 정적 파일
│   │   ├── templates/        # HTML 템플릿
│   │   ├── admin.py          # 관리자 페이지 설정
│   │   ├── forms.py          # 폼 클래스
│   │   ├── models.py         # 데이터 모델
│   │   ├── serializers.py    # DRF 시리얼라이저
│   │   ├── urls.py           # URL 라우팅
│   │   └── views.py          # 뷰 함수
│   ├── config/               # 프로젝트 설정
│   │   ├── settings.py       # Django 설정
│   │   ├── urls.py           # 프로젝트 URL
│   │   └── wsgi.py           # WSGI 설정
│   ├── media/                # 업로드된 이미지 저장
│   ├── manage.py             # Django 관리 스크립트
│   ├── requirements.txt      # Python 의존성
│   └── README.md             # 서버 설명서
│
├── PhotoViewer/              # Android 클라이언트
│   ├── app/
│   │   └── src/main/
│   │       ├── java/com/example/photoviewer/
│   │       │   ├── MainActivity.kt
│   │       │   ├── PostDetailActivity.kt
│   │       │   ├── PostAdapter.kt
│   │       │   ├── Post.kt
│   │       │   ├── ApiService.kt
│   │       │   └── RetrofitClient.kt
│   │       ├── res/
│   │       │   ├── layout/
│   │       │   ├── values/
│   │       │   └── xml/
│   │       └── AndroidManifest.xml
│   ├── build.gradle
│   ├── settings.gradle
│   └── README.md
│
├── YOLOv5/                   # 엣지 클라이언트
│   ├── changedetection.py    # 변화 감지 모듈 (새로 추가)
│   ├── detect.py             # 객체 감지 스크립트 (수정됨)
│   ├── requirements.txt      # YOLOv5 의존성
│   ├── README_CUSTOM.md      # YOLOv5 커스텀 설명서
│   └── [YOLOv5 원본 파일들]
│
├── 모바일웹서비스 프로젝트_공통평가 02_수행 결과 보고서_작성완료.docx
├── README.md                 # 이 파일
└── SCREENSHOT_GUIDE.md       # 캡처 화면 가이드
```

## 설치 및 실행 가이드

### 1. PhotoBlogServer (Django 서버) 설정

```bash
# PhotoBlogServer 디렉토리로 이동
cd PhotoBlogServer

# 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 의존성 설치
pip install -r requirements.txt

# 데이터베이스 마이그레이션
python manage.py makemigrations
python manage.py migrate

# 슈퍼유저 생성 (비밀번호는 로컬/PA 환경에서만 설정하고 저장소에 기록하지 않음)
python manage.py createsuperuser

# 서버 실행
python manage.py runserver
```

서버 접속: http://127.0.0.1:8000/
관리자 페이지: http://127.0.0.1:8000/admin/
API 엔드포인트: http://127.0.0.1:8000/api_root/Post/

### 2. YOLOv5 (엣지 클라이언트) 설정

```bash
# YOLOv5 디렉토리로 이동
cd YOLOv5

# 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 의존성 설치
pip install -r requirements.txt

# 웹캠에서 실행
python detect.py --source 0

# 비디오 파일에서 실행
python detect.py --source path/to/video.mp4
```

**중요:** `changedetection.py`는 자격증명을 환경 변수에서만 읽습니다(값은 저장소에 기록하지 않음).
```python
HOST = os.environ['PHOTO_BLOG_BASE']       # 예: http://127.0.0.1:8000
username = os.environ['DJANGO_USERNAME']
password = os.environ['DJANGO_PASSWORD']
```

### 3. PhotoViewer (Android 앱) 빌드

```bash
# Android Studio에서 PhotoViewer 폴더 열기
# 또는 명령줄에서:
cd PhotoViewer
./gradlew assembleDebug

# APK 설치
adb install app/build/outputs/apk/debug/app-debug.apk
```

**서버 주소 설정:** `ApiService.kt` 파일 수정
```kotlin
companion object {
    // 에뮬레이터 사용 시:
    const val BASE_URL = "http://10.0.2.2:8000/"
    
    // 실제 기기 사용 시 (PC의 IP 주소):
    // const val BASE_URL = "http://192.168.0.100:8000/"
}
```

## 평가 항목별 수행 가이드

### 1. 폴더 구조 ✓
- ROOT 폴더에 PhotoBlogServer, PhotoViewer, YOLOv5 폴더 생성
- 각 폴더에 해당 프로젝트 파일 포함
- 평가 보고서 파일 포함

### 2. Github 레파지토리 push ✓
```bash
# 새 Github 레포지토리 생성 (예: intruder-detection-system)

# 로컬에서 초기화
cd ROOT
git init
git add .
git commit -m "Initial commit: Intruder detection system"
git branch -M main
git remote add origin https://github.com/[사용자ID]/[저장소명].git
git push -u origin main
```

### 3. YOLOv5 설치 및 실행 ✓
```bash
cd YOLOv5
python detect.py --source 0
```
**캡처 항목:**
- 웹캠 화면에 객체 감지 박스가 표시된 화면
- 다양한 객체(person, car 등)가 감지된 모습

### 4. 검출기 코드 수정 ✓
**캡처 항목:**
- VSCode에서 `changedetection.py` 파일 전체 화면
- `detect.py`의 수정된 부분 (import, 초기화, 감지 로직)

### 5-6. 블로그 등록 결과 (localhost) ✓
**캡처 항목:**
- http://127.0.0.1:8000/api_root/Post/ - API 목록 화면
- http://127.0.0.1:8000/ - 게시물 목록 및 이미지 화면

### 7. 모바일 화면 확인 ✓
**캡처 항목:**
- Android 앱에서 게시물 목록이 표시된 화면
- 게시물 상세 보기 화면 (이미지 포함)

### 8-9. Pythonanywhere 클라우드상 동작 ✓
**Pythonanywhere 배포 방법:**

1. Pythonanywhere 계정 생성: https://www.pythonanywhere.com/
2. Dashboard에서 "Add a new web app" 선택
3. "Manual configuration" 선택
4. Python 3.10 선택
5. Bash console에서:
```bash
git clone [본인 Github URL]
cd [프로젝트명]/PhotoBlogServer
mkvirtualenv --python=/usr/bin/python3.10 myenv
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic
```
6. Web 탭에서 WSGI 설정:
```python
import os
import sys
path = '/home/[사용자ID]/[프로젝트명]/PhotoBlogServer'
if path not in sys.path:
    sys.path.insert(0, path)
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
7. Static files 추가:
   - URL: /static/
   - Directory: /home/[사용자ID]/[프로젝트명]/PhotoBlogServer/static

**캡처 항목:**
- http://[사용자ID].pythonanywhere.com/api_root/Post/
- http://[사용자ID].pythonanywhere.com/

### 10. 기타 편의 기능 ✓
**구현된 편의 기능:**

1. **웹 인터페이스를 통한 게시물 작성 기능**
   - Django admin 없이도 웹에서 직접 게시물 작성 가능
   - 이미지 업로드 지원
   - URL: http://127.0.0.1:8000/post/new/

2. **Pull-to-refresh 기능**
   - Android 앱에서 아래로 당겨 최신 데이터 자동 새로고침
   - 사용자 경험 향상

## 기술 스택

### Server (PhotoBlogServer)
- Django 6.1
- Django REST Framework
- SQLite
- Pillow (이미지 처리)
- django-cors-headers (CORS 지원)

### Edge Client (YOLOv5)
- YOLOv5 (Ultralytics)
- PyTorch
- OpenCV
- Requests (HTTP 통신)

### Mobile Client (PhotoViewer)
- Kotlin
- Retrofit2 (REST API)
- Glide (이미지 로딩)
- Coroutines (비동기 처리)
- Material Components (UI)

## 문제 해결

### Django 서버가 시작되지 않는 경우
```bash
# 포트가 사용 중인지 확인
netstat -ano | findstr :8000  # Windows
# lsof -i :8000  # Linux/Mac

# 다른 포트 사용
python manage.py runserver 8080
```

### YOLOv5가 서버에 연결하지 못하는 경우
1. Django 서버가 실행 중인지 확인
2. `changedetection.py`의 HOST 주소 확인
3. 방화벽 설정 확인

### Android 앱이 서버에 연결하지 못하는 경우
1. 에뮬레이터: `10.0.2.2:8000` 사용
2. 실제 기기: PC의 IP 주소 사용
3. Django `ALLOWED_HOSTS = ['*']` 설정 확인
4. AndroidManifest.xml에 `android:usesCleartextTraffic="true"` 확인

## 라이선스

- YOLOv5: AGPL-3.0 License
- Django: BSD License
- 본 프로젝트: 교육 목적

## 참고 자료

- Ch08 강의 자료: Django와 YOLO를 이용한 침입자 감시 시스템
- YOLOv5 공식 문서: https://github.com/ultralytics/yolov5
- Django 공식 문서: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/

## 작성자

[본인 이름]
[본인 학번]
[본인 이메일]

## 날짜

2026년 11월
