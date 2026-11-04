# PhotoViewer - Android Client

Django PhotoBlogServer에서 전송된 침입자 감지 게시물들을 조회하는 Android 앱입니다.

## 주요 기능

- 서버의 게시물 목록 조회
- 게시물 상세 보기 (이미지, 제목, 내용, 작성자, 날짜)
- Pull-to-refresh로 최신 데이터 업데이트
- Material Design UI

## 기술 스택

- Kotlin
- Retrofit2 (REST API 통신)
- Glide (이미지 로딩)
- Coroutines (비동기 처리)
- RecyclerView (목록 표시)
- Material Components (UI)

## 요구사항

- Android 7.0 (API 24) 이상
- 인터넷 권한
- Django 서버 실행 중

## 서버 연결 설정

`ApiService.kt` 파일에서 서버 주소 변경:

```kotlin
companion object {
    const val BASE_URL = "http://10.0.2.2:8000/"  // 에뮬레이터에서 localhost 접근
}
```

**참고:**
- Android 에뮬레이터에서 호스트의 localhost 접근: `10.0.2.2:8000`
- 실제 기기에서 테스트: PC의 IP 주소 사용 (예: `192.168.0.100:8000`)
- Django 서버에서 `ALLOWED_HOSTS = ['*']` 설정 필요

## 빌드 및 실행

```bash
# Android Studio에서 프로젝트 열기
# 또는 명령줄에서:
./gradlew assembleDebug

# APK 설치
adb install app/build/outputs/apk/debug/app-debug.apk
```

## 프로젝트 구조

```
app/src/main/java/com/example/photoviewer/
├── MainActivity.kt          # 메인 화면 (게시물 목록)
├── PostDetailActivity.kt    # 게시물 상세 화면
├── PostAdapter.kt           # RecyclerView 어댑터
├── Post.kt                  # 데이터 모델
├── ApiService.kt            # Retrofit API 인터페이스
└── RetrofitClient.kt        # Retrofit 클라이언트
```

## 화면 구성

### 메인 화면
- 게시물 목록 (카드形式)
- Pull-to-refresh 지원
- 빈 상태 표시

### 상세 화면
- 게시물 이미지
- 제목, 작성자, 날짜
- 본문 내용

## 문제 해결

### 서버에 연결할 수 없는 경우

1. Django 서버가 실행 중인지 확인
   ```bash
   cd PhotoBlogServer
   python manage.py runserver
   ```

2. 에뮬레이터 사용 시 `10.0.2.2` 주소 사용
3. 실제 기기 사용 시 PC의 IP 주소 확인
   ```bash
   ipconfig  # Windows
   ifconfig  # Mac/Linux
   ```

4. Django `settings.py`에서 `ALLOWED_HOSTS` 확인
   ```python
   ALLOWED_HOSTS = ['*']
   ```

5. AndroidManifest.xml에 인터넷 권한 확인
   ```xml
   <uses-permission android:name="android.permission.INTERNET" />
   ```

## 향후 개선 사항

- 게시물 작성 기능
- 이미지 캐싱
- 오프라인 지원
- 푸시 알림
