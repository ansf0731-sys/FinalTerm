# PhotoBlogServer

Django 기반의 사진 블로그 서버로, YOLOv5 엣지 클라이언트에서 감지된 침입자 이미지를 수신하고 저장하는 시스템입니다.

## 기능

- REST API를 통한 게시물 CRUD
- Token 기반 인증
- 이미지 업로드 및 관리
- 웹 인터페이스를 통한 게시물 조회
- 관리자 페이지

## 설치

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 의존성 설치
pip install -r requirements.txt

# 데이터베이스 마이그레이션
python manage.py makemigrations
python manage.py migrate

# 슈퍼유저 생성
python manage.py createsuperuser

# 서버 실행
python manage.py runserver
```

## API 엔드포인트

- `POST /api-token-auth/` - 토큰 인증 (username, password)
- `GET /api_root/Post/` - 게시물 목록 조회
- `POST /api_root/Post/` - 새 게시물 생성 (인증 필요)
- `GET /api_root/Post/{id}/` - 특정 게시물 조회
- `PUT /api_root/Post/{id}/` - 게시물 수정 (인증 필요)
- `DELETE /api_root/Post/{id}/` - 게시물 삭제 (인증 필요)

## 웹 인터페이스

- `/` - 게시물 목록
- `/post/{id}/` - 게시물 상세 보기
- `/post/new/` - 새 게시물 작성 (로그인 필요)
- `/admin/` - 관리자 페이지

## 기본 계정

- 관리자: 로컬에서 생성한 계정 (비밀번호는 저장소에 기록하지 않음)

## 기술 스택

- Django 6.1
- Django REST Framework
- SQLite
- Pillow (이미지 처리)
