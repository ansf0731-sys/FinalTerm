# YOLOv5 Edge Client

YOLOv5 기반의 엣지 클라이언트로, 실시간 객체 감지 및 변화 감지 기능을 통해 침입자를 탐지하고 Django 서버로 자동 업로드하는 시스템입니다.

## 주요 기능

- YOLOv5를 사용한 실시간 객체 감지
- 변화 감지 (Change Detection): 새로운 객체 출현 시에만 서버로 전송
- Django PhotoBlogServer와 자동 연동
- 웹캠, 비디오 파일, RTSP 스트림 지원

## 설치

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 의존성 설치
pip install -r requirements.txt

# YOLOv5 모델 다운로드 (자동 다운로드됨)
python detect.py --source 0
```

## 사용법

### 웹캠에서 실행

```bash
python detect.py --source 0
```

### 비디오 파일에서 실행

```bash
python detect.py --source path/to/video.mp4
```

### RTSP 스트림에서 실행

```bash
python detect.py --source rtsp://username:password@ip:port/stream
```

### 신뢰도 임계값 조정

```bash
python detect.py --source 0 --conf-thres 0.5
```

## 변경된 파일

### changedetection.py (새로 추가)

- `ChangeDetection` 클래스: 객체 변화 감지 및 서버 전송
- 토큰 기반 인증으로 Django 서버와 통신
- 감지된 이미지를 리사이즈하여 서버로 업로드

### detect.py (수정됨)

- 67번째 줄: `from changedetection import ChangeDetection` 추가
- 176-178번째 줄: ChangeDetection 인스턴스 생성
- 247-248번째 줄: 프레임별 감지 배열 초기화
- 261번째 줄: 감지된 클래스 마킹
- 286번째 줄: `cd.add()` 호출로 변화 감지 및 서버 전송

## 작동 방식

1. YOLOv5가 각 프레임에서 객체 감지
2. `detected` 배열에 현재 프레임에서 감지된 객체 클래스 표시
3. `ChangeDetection.add()`가 이전 상태와 비교
4. 새로운 객체 출현 감지 시 (이전: 0 → 현재: 1):
   - 이미지 저장
   - Django 서버로 POST 요청 전송
   - 토큰 인증 사용

## 감지 가능한 객체 클래스 (80가지)

COCO 데이터셋 기준: person, bicycle, car, motorcycle, airplane, bus, train, truck, boat, traffic light, fire hydrant, stop sign, parking meter, bench, bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack, umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball, kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket, bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors, teddy bear, hair drier, toothbrush

## 서버 설정

`changedetection.py`는 서버 정보를 환경 변수에서 읽습니다(값은 저장소에 기록하지 않음):

```python
HOST = os.environ['PHOTO_BLOG_BASE']       # 예: http://127.0.0.1:8000
username = os.environ['DJANGO_USERNAME']   # 서버 사용자명
password = os.environ['DJANGO_PASSWORD']   # 서버 비밀번호 (로컬에서만 설정)
```

## 기술 스택

- YOLOv5 (Ultralytics)
- PyTorch
- OpenCV
- Requests
