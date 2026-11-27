# 빠른 시작 가이드

## 1분 만에 프로젝트 실행하기

### 사전 요구사항
- Python 3.8 이상
- Android Studio (Android 앱 빌드 시)
- 웹캠 또는 비디오 파일 (YOLOv5 테스트 시)

---

## Step 1: Django 서버 시작 (터미널 1)

```bash
# PhotoBlogServer 디렉토리로 이동
cd PhotoBlogServer

# 가상환경 활성화
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 서버 실행
python manage.py runserver
```

✅ 서버가 실행되었습니다: http://127.0.0.1:8000/

**로그인 정보:**
- 관리자: 로컬에서 생성한 계정(비밀번호는 저장소에 기록하지 않음)
- 웹 인터페이스: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/api_root/Post/

---

## Step 2: YOLOv5 실행 (터미널 2)

```bash
# YOLOv5 디렉토리로 이동
cd YOLOv5

# 가상환경 활성화
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 웹캠에서 실행
python detect.py --source 0
```

✅ YOLOv5가 실행되고 객체를 감지합니다.
✅ 감지된 이미지가 자동으로 Django 서버에 업로드됩니다.

**테스트 방법:**
- 웹캠 앞에 사람이 지나가면 "person" 감지
- 자동차, 고양이 등 다양한 객체 인식
- 서버의 게시물 목록에 자동으로 추가됨

---

## Step 3: Android 앱 실행

### 방법 A: Android Studio 사용 (권장)

1. Android Studio 열기
2. "Open an existing project" 선택
3. PhotoViewer 폴더 선택
4. Gradle 빌드 완료 대기
5. 에뮬레이터 또는 실제 기기에서 실행

### 방법 B: APK 직접 설치

```bash
cd PhotoViewer

# APK 빌드
./gradlew assembleDebug

# 에뮬레이터에 설치
adb install app/build/outputs/apk/debug/app-debug.apk
```

✅ 앱이 실행되고 서버의 게시물을 조회할 수 있습니다.

**주의:** 에뮬레이터에서는 서버 주소가 `10.0.2.2:8000`으로 자동 설정됨

---

## 확인 사항

### 1. 서버 → YOLOv5 연결 확인

YOLOv5 터미널에서 다음 메시지 확인:
```
[ChangeDetection] Token acquired: abc123...
[ChangeDetection] Upload result: 201
```

### 2. 서버 게시물 확인

브라우저에서 http://127.0.0.1:8000/ 접속
- YOLOv5에서 감지된 게시물이 표시됨
- 이미지, 제목, 내용 확인 가능

### 3. Android 앱 확인

앱에서 게시물 목록 확인
- 서버와 동일한 게시물 표시
- 이미지 로딩 확인
- Pull-to-refresh 동작 확인

---

## 문제 해결

### "Token acquired" 메시지가 나오지 않는 경우

1. Django 서버가 실행 중인지 확인
2. `changedetection.py`가 읽는 환경 변수 확인(값은 셸/`local.properties`에만 보관):
```python
username = os.environ['DJANGO_USERNAME']
password = os.environ['DJANGO_PASSWORD']
```

### "Upload result: 403" 에러가 발생하는 경우

1. 토큰이 만료되었을 수 있음
2. Django 서버 재시작
3. YOLOv5 재실행

### Android 앱에서 "서버에 연결할 수 없습니다" 메시지가 나오는 경우

1. Django 서버가 실행 중인지 확인
2. `ApiService.kt`의 BASE_URL 확인:
   - 에뮬레이터: `http://10.0.2.2:8000/`
   - 실제 기기: `http://[PC_IP]:8000/`
3. PC의 IP 주소 확인:
```bash
ipconfig  # Windows
ifconfig  # Linux/Mac
```

---

## Pythonanywhere 배포 (선택사항)

### 1. Pythonanywhere 계정 생성

https://www.pythonanywhere.com/ 가입

### 2. Bash console에서 코드 클론

```bash
git clone [본인 Github URL]
cd [프로젝트명]/PhotoBlogServer
```

### 3. 가상환경 설정

```bash
mkvirtualenv --python=/usr/bin/python3.10 myenv
pip install -r requirements.txt
```

### 4. 데이터베이스 설정

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. 정적 파일 수집

```bash
python manage.py collectstatic
```

### 6. Web 앱 설정

- Dashboard > Web > Add a new web app
- Manual configuration
- Python 3.10 선택
- WSGI 파일 편집:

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

### 7. Static files 설정

- Web 탭 > Static files
- URL: `/static/`
- Directory: `/home/[사용자ID]/[프로젝트명]/PhotoBlogServer/static`

### 8. Reload 클릭

✅ 배포 완료: http://[사용자ID].pythonanywhere.com/

---

## 캡처 화면 촬영

### 필수 캡처 목록

1. ✅ 폴더 구조 (탐색기 또는 Git)
2. ✅ Github 레포지토리 페이지
3. ✅ YOLOv5 실행 화면 (객체 감지)
4. ✅ changedetection.py 코드 (VSCode)
5. ✅ detect.py 수정 부분 (VSCode)
6. ✅ localhost API 화면 (브라우저)
7. ✅ localhost 웹 화면 (브라우저)
8. ✅ Android 앱 화면
9. ✅ Pythonanywhere API 화면
10. ✅ Pythonanywhere 웹 화면
11. ✅ 편의 기능 1 (웹 게시물 작성)
12. ✅ 편의 기능 2 (Pull-to-refresh)

**상세 가이드:** `SCREENSHOT_GUIDE.md` 참조

---

## Github에 업로드

```bash
# ROOT 디렉토리에서
git init
git add .
git commit -m "Complete project: Intruder detection system"
git branch -M main
git remote add origin https://github.com/[사용자ID]/[저장소명].git
git push -u origin main
```

✅ 업로드 완료!

---

## 최종 제출

1. ✅ Github 레포지토리 URL 확인
2. ✅ 평가 보고서에 캡처 이미지 삽입
3. ✅ 학번, 이름, URL 입력
4. ✅ 파일 이름 확인
5. ✅ Github에 문서도 push

---

## 성공적인 테스트를 위한 팁

### YOLOv5 테스트
- 조명이 충분한 곳에서 테스트
- 사람이 명확하게 보이도록 위치
- 다양한 객체 테스트 (person, car, cat 등)

### 서버 테스트
- 브라우저에서 새로고침하여 최신 데이터 확인
- 관리자 페이지에서 게시물 관리 가능
- API 응답 확인 (JSON 형식)

### Android 테스트
- 에뮬레이터보다 실제 기기가 더 정확함
- Pull-to-refresh 동작 확인
- 이미지 로딩 속도 확인

---

## 추가 도움

### 문서 참조
- `README.md` - 전체 프로젝트 설명
- `SCREENSHOT_GUIDE.md` - 캡처 화면 가이드
- `PhotoBlogServer/README.md` - Django 서버 상세
- `YOLOv5/README_CUSTOM.md` - YOLOv5 커스텀 상세
- `PhotoViewer/README.md` - Android 앱 상세

### 공식 문서
- Django: https://docs.djangoproject.com/
- DRF: https://www.django-rest-framework.org/
- YOLOv5: https://github.com/ultralytics/yolov5
- Android: https://developer.android.com/

---

**행운을 빕니다! 🎉**

모든 단계가 완료되면 평가 항목을 모두 충족하게 됩니다.
