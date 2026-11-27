# 캡처 화면 가이드

이 문서는 공통평가 02 수행 결과 보고서에 포함해야 할 캡처 화면들을 안내합니다.

## 필수 캡처 화면 목록

### 1. 폴더 구조 (평가 항목 ID: 1)

**캡처 방법:**
- Windows 탐색기 또는 Mac Finder에서 ROOT 폴더 구조 캡처
- 또는 Git 레포지토리에서 폴더 구조 캡처

**포함 내용:**
```
ROOT/
├── PhotoBlogServer/
├── PhotoViewer/
├── YOLOv5/
└── 모바일웹서비스 프로젝트_공통평가 02_수행 결과 보고서.docx
```

**캡처 도구:**
- Windows: Win + Shift + S (Snipping Tool)
- Mac: Cmd + Shift + 4
- 또는 PrintScreen 키 사용

---

### 2. Github 레파지토리 (평가 항목 ID: 2)

**캡처 방법:**
- Github 레포지토리 페이지 전체 캡처
- 또는 Git 명령어 실행 결과 캡처

**포함 내용:**
- 레포지토리 URL
- 파일 및 폴더 목록
- 최근 커밋 내역

**예시 명령어:**
```bash
git log --oneline
git remote -v
```

---

### 3. YOLOv5 설치 및 실행 (평가 항목 ID: 3)

**캡처 방법:**
1. YOLOv5 디렉토리에서 터미널 열기
2. 다음 명령어 실행:
```bash
python detect.py --source 0
```
3. 웹캠이 켜지고 객체가 감지되는 화면 캡처

**포함 내용:**
- 터미널 실행 로그
- 웹캠 화면에 표시된 객체 감지 박스
- person, car 등 다양한 객체 인식 모습

**팁:**
- 사람이 많이 있는 곳에서 촬영하면 좋음
- 조명이 충분한 곳에서 촬영

---

### 4. 검출기 코드 수정 (평가 항목 ID: 4)

**캡처 방법:**
1. VSCode에서 YOLOv5 폴더 열기
2. `changedetection.py` 파일 열기
3. 전체 코드 캡처 (또는 주요 부분)
4. `detect.py` 파일에서 수정된 부분 캡처

**포함 내용:**
- `changedetection.py` 전체 또는 주요 클래스
- `detect.py`의 다음 부분:
  - import 문 (67번째 줄)
  - ChangeDetection 초기화 (176-178번째 줄)
  - detected 배열 초기화 (247-248번째 줄)
  - detected[c] = 1 (261번째 줄)
  - cd.add() 호출 (286번째 줄)

**VSCode 단축키:**
- Ctrl + P: 파일 빠른 열기
- Ctrl + G: 특정 줄로 이동
- Ctrl + Shift + P: 명령 팔레트

---

### 5. 블로그 등록 결과 - API (평가 항목 ID: 5)

**캡처 방법:**
1. Django 서버 실행:
```bash
cd PhotoBlogServer
python manage.py runserver
```
2. 브라우저에서 다음 URL 접속:
```
http://127.0.0.1:8000/api_root/Post/
```
3. API 응답 화면 캡처

**포함 내용:**
- JSON 형식의 게시물 목록
- 각 게시물의 id, title, text, image_url 등
- 브라우저 주소창 URL 표시

---

### 6. 블로그 등록 결과 - 웹 (평가 항목 ID: 6)

**캡처 방법:**
1. Django 서버 실행 중 상태에서
2. 브라우저에서 다음 URL 접속:
```
http://127.0.0.1:8000/
```
3. 게시물 목록 화면 캡처
4. 특정 게시물 클릭하여 상세 화면도 캡처

**포함 내용:**
- 게시물 카드 목록
- 이미지, 제목, 작성자, 날짜
- 게시물 상세 보기 화면

---

### 7. 모바일 화면 확인 (평가 항목 ID: 7)

**캡처 방법:**

**Android 에뮬레이터 사용 시:**
1. Android Studio에서 에뮬레이터 실행
2. PhotoViewer 앱 실행
3. 에뮬레이터 캡처 도구 사용:
   - 도구 모음의 카메라 아이콘
   - 또는 Ctrl + M (메뉴)

**실제 Android 기기 사용 시:**
1. USB 디버깅 활성화
2. 앱 설치 및 실행
3. 기기 캡처:
   - 전원 버튼 + 볼륨 다운 (대부분의 기기)
   - 또는 제조사별 캡처 방법 사용

**포함 내용:**
- 게시물 목록 화면
- 게시물 상세 화면 (이미지 포함)
- Pull-to-refresh 동작

---

### 8-9. Pythonanywhere 클라우드 동작 (평가 항목 ID: 8, 9)

**캡처 방법:**
1. Pythonanywhere 대시보드 접속
2. Web 앱이 배포되었는지 확인
3. 브라우저에서 다음 URL 접속:
```
http://[본인사용자ID].pythonanywhere.com/api_root/Post/
http://[본인사용자ID].pythonanywhere.com/
```
4. 각 화면 캡처

**포함 내용:**
- Pythonanywhere URL
- API 응답 또는 웹 페이지
- 로컬과 동일한 기능 동작 확인

**Pythonanywhere 배포 체크리스트:**
- [ ] 계정 생성
- [ ] Bash console에서 코드 클론
- [ ] 가상환경 생성 및 의존성 설치
- [ ] 데이터베이스 마이그레이션
- [ ] 정적 파일 수집
- [ ] WSGI 파일 설정
- [ ] Web 앱 설정
- [ ] Reload 버튼 클릭

---

### 10. 기타 편의 기능 (평가 항목 ID: 10)

**구현된 기능:**

**기능 1: 웹 인터페이스를 통한 게시물 작성**
- 캡처 방법:
  1. 브라우저에서 http://127.0.0.1:8000/post/new/ 접속
  2. 로그인 (로컬에서 생성한 계정, 비밀번호는 저장소에 기록하지 않음)
  3. 게시물 작성 폼 캡처
  4. 실제 게시물 작성 과정 캡처

**기능 2: Pull-to-refresh**
- 캡처 방법:
  1. Android 앱 실행
  2. 목록을 아래로 당기는 동작 캡처
  3. 새로고침 중인 화면 (로딩 인디케이터)
  4. 새로고침 완료 후 화면

---

## 캡처 화면 정리 방법

### Word 문서에 삽입하는 방법

1. 캡처한 이미지 파일 준비 (PNG, JPG 형식)
2. Word 문서 열기
3. 해당 평가 항목 칸에 커서 위치
4. "삽입" > "그림" > "이 장치의 그림" 선택
5. 이미지 파일 선택
6. 이미지 크기 조절 (적당한 크기로)
7. 이미지 아래에 설명 추가

### 이미지 크기 권장

- 전체 화면 캡처: 너비 15cm 내외
- 코드 캡처: 너비 14cm 내외 (가독성 중요)
- 모바일 화면: 너비 8-10cm 내외

### 이미지 품질

- 해상도: 1920x1080 이상 권장
- 형식: PNG (선명한 텍스트) 또는 JPG (사진)
- 파일 크기: 각 1-2MB 이하

---

## 캡처 도구 추천

### Windows
- **Snipping Tool** (기본 제공): Win + Shift + S
- **Snip & Sketch**: 더 많은 편집 기능
- **Greenshot**: 무료, 다양한 기능

### Mac
- **Screenshot**: Cmd + Shift + 3 (전체) / Cmd + Shift + 4 (선택)
- **CleanShot X**: 유료, 강력한 기능

### 온라인 도구
- **Lightshot**: 브라우저 확장 프로그램
- **Nimbus Screenshot**: Chrome 확장 프로그램

---

## 체크리스트

모든 캡처가 완료되었는지 확인하세요:

- [ ] 1. 폴더 구조 캡처
- [ ] 2. Github 레포지토리 캡처
- [ ] 3. YOLOv5 실행 화면 캡처
- [ ] 4. changedetection.py 코드 캡처
- [ ] 5. detect.py 수정 부분 캡처
- [ ] 6. localhost API 화면 캡처
- [ ] 7. localhost 웹 화면 캡처
- [ ] 8. Android 앱 화면 캡처
- [ ] 9. Pythonanywhere API 화면 캡처
- [ ] 10. Pythonanywhere 웹 화면 캡처
- [ ] 11. 편의 기능 1 캡처
- [ ] 12. 편의 기능 2 캡처

---

## 최종 제출 전 확인사항

1. **학번과 이름** 입력 확인
2. **Github URL** 입력 확인
3. 모든 **캡처 이미지** 삽입 확인
4. **Pythonanywhere URL** 입력 확인
5. 파일 이름 확인: `모바일웹서비스 프로젝트_공통평가 02_수행 결과 보고서.docx`
6. **Github에 문서도 push** 했는지 확인

---

## 문제 발생 시

### Django 서버가 실행되지 않는 경우
```bash
cd PhotoBlogServer
python manage.py runserver
```
에러 메시지 확인 및 해결

### YOLOv5가 실행되지 않는 경우
```bash
cd YOLOv5
pip install -r requirements.txt
python detect.py --source 0
```

### Android 앱이 연결되지 않는 경우
- 에뮬레이터: `10.0.2.2:8000` 사용
- 실제 기기: PC의 IP 주소 사용
- 방화벽 설정 확인

### Pythonanywhere 배포 문제
- Web 탭에서 설정 확인
- Error log 확인
- Reload 버튼 클릭

---

## 연락처

질문 사항이 있으면 강사님께 문의하세요.

**행운을 빕니다!** 🎉
