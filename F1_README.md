# F1 실시간 Change Detection 알림 — 구현 및 검증 노트 / F1 实时变更检测告警说明

本文件只描述 F1（WebSocket 实时告警）的增量改动、启动方式与验证步骤。原始工程结构未改动，
所有新增代码均带 `QODER-ADD` 标记（Python `# QODER-ADD`，Kotlin/XML `// QODER-ADD`）。

## 1. 架构

```
┌──────────── Edge (YOLOv5, Python 3.8) ────────────┐        ┌──────── Server (Django, Python 3.12) ────────┐
│ detect.py                                          │        │ manage.py runserver 0.0.0.0:8000             │
│   └─ changedetection.py                            │  HTTP  │   /api-token-auth/  /api_root/Post/          │
│        ├─ POST 이미지 업로드 (기존 로직) ───────────┼───────▶│   media/ 이미지 저장                          │
│        └─ ws_publisher.py (신규) ───────────┐      │        │                                              │
└─────────────────────────────────────────────┼──────┘        │ notify/ws_server.py (신규, :8765)            │
                                              │ WebSocket     │   ├─ token 인증 (DRF Token 테이블)            │
                                              └──────────────▶│   ├─ event 브로드캐스트 + history(20)        │
                                                              │   └─ service_recv_ts / service_latency_ms    │
                                                              └──────────────┬───────────────────────────────┘
                                                                             │ WebSocket (ws://)
                                                              ┌──────────────▼───────────────┐
                                                              │ Android (PhotoViewer)         │
                                                              │  RealtimeClient.kt (신규)     │
                                                              │  MainActivity: 자동 새로고침,  │
                                                              │  카드 하이라이트, 상태 표시     │
                                                              │  PostDetailActivity: bbox 오버레이│
                                                              │  + 30초 HTTP 폴링 폴백         │
                                                              └───────────────────────────────┘
```

设计要点：Django 与 WS 中继是两个独立进程；WS 中继不修改 Django 路由，仅通过 `asgiref.sync_to_async`
只读查询 `authtoken_token` 完成鉴权，推送失败不影响原来的 HTTP 上传链路。

## 2. 变更文件清单（路径 / 函数 / 行号）

### 2.1 边缘端 YOLOv5

| 文件 | 新增/修改 | 位置 | 说明 |
|---|---|---|---|
| `YOLOv5/ws_publisher.py` | 新文件 | `class WsPublisher` L18；`publish()` L38；`_connect()` L45；`_run()` L55 | 后台线程连接中继、auth 鉴权、断线指数退避重连、离线队列(100) |
| `YOLOv5/changedetection.py` | 修改 | `OWNER_TAG='5799'` L12；`__init__` L27-41；`add()` L43-68；`_publish_event()` L70-90；`send()` L92，发布调用 L128-129 | 标题/正文写入 5799；上传 201 后推送 `event/image_id/post_id/title/class/conf/bbox/owner_tag/ts` |
| `YOLOv5/detect.py` | 修改 | `detected_info` L254；最高置信度 bbox 归一化 L273-288；`cd.add(..., detected_info)` L310 | 每帧按类别保留最高置信度框，坐标归一化到 [0,1] |
| `YOLOv5/requirements.txt` | 修改 | L18 | 增加 `websocket-client>=1.7` |

### 2.2 服务端 Django

| 文件 | 新增/修改 | 位置 | 说明 |
|---|---|---|---|
| `PhotoBlogServer/notify/__init__.py` | 新文件 | — | 空包 |
| `PhotoBlogServer/notify/ws_server.py` | 新文件 | `_lookup_user` L45；`_latency_ms` L56；`broadcast_event` L66；`handler` L102；`main` L149 | WS 中继：auth 握手、订阅广播、history 最近 10 条、ping/pong、延迟计算 |
| `PhotoBlogServer/notify/test_client.py` | 新文件 | `fetch_token`；`listen`；`print_event` | 验证用命令行客户端（非业务代码） |
| `PhotoBlogServer/requirements.txt` | 修改 | L7 | 增加 `websockets>=12.0` |

事件字段（服务端补充）：`service_recv_ts`、`service_latency_ms`。

### 2.3 Android PhotoViewer

| 文件 | 新增/修改 | 位置 | 说明 |
|---|---|---|---|
| `RealtimeClient.kt` | 新文件 | `connect()` L42；`close()` L48；`scheduleReconnect()` L56；回调 L66/L70/L94/L99 | OkHttp WebSocket、auth、指数退避重连（1→2→4→…30s）、心跳 20s |
| `RealtimeEvent.kt` | 新文件 | — | 事件模型，`class` 映射为 `className` |
| `TokenResponse.kt` | 新文件 | — | `/api-token-auth/` 响应 |
| `BboxOverlayView.kt` | 新文件 | `setBox()`；`onDraw()` | 按归一化坐标绘制红框 + 类别/置信度标签 |
| `ApiService.kt` | 修改 | L17-24 | `getToken()`；`BASE_URL` 本地调试常量 L26-27 |
| `MainActivity.kt` | 修改 | 状态/定时器 L25-35；`onDestroy` L53；`loadPosts` L83；`scrollToHighlight` L130；`startRealtime` L140；`realtimeListener` L161-192 | token 自动登录→连接；事件到达后刷新+高亮+滚动+Toast+副标题延迟；每 30s 检测断线则轮询 |
| `PostAdapter.kt` | 修改 | `highlightPostId`；`bind()` 内 stroke | 新事件卡片红色描边 |
| `PostDetailActivity.kt` | 修改 | bbox 读取与 `tvRealtimeInfo` | 打开事件对应帖子时叠加红框并显示 conf/bbox/latency |
| `activity_post_detail.xml` | 修改 | L64-102 | ImageView 外包 FrameLayout + `BboxOverlayView` + 信息栏 |
| `item_post.xml` | 修改 | 根布局改为 `MaterialCardView` | 支持描边高亮 |
| `app/build.gradle` | 修改 | L6-10；L26-29；L47 | 从 `local.properties` 注入 `F1_USERNAME/F1_PASSWORD/F1_WS_URL`，开启 buildConfig |
| `local.properties` | 本地修改（不提交） | — | `F1_WS_URL=ws://10.0.2.2:8765`、`F1_USERNAME`、`F1_PASSWORD` |

### 2.4 根目录

| 文件 | 说明 |
|---|---|
| `.gitignore` | 忽略 `.venv_*`（保留损坏的 Anaconda 3.8 venv 但不入库） |

## 3. 环境变量（只写变量名，不写值）

| 变量 | 作用 | 默认 |
|---|---|---|
| `WS_HOST` / `WS_PORT` | WS 中继监听地址/端口 | `0.0.0.0` / `8765` |
| `F1_WS_URL` | 边缘端发布地址（也可用于服务端脚本） | `ws://127.0.0.1:8765` |
| `DJANGO_USERNAME` / `DJANGO_PASSWORD` | 边缘端获取 DRF token | 本机设置，不入库 |
| `F1_USERNAME` / `F1_PASSWORD` / `F1_WS_URL` | Android `local.properties` 注入的自动登录与 WS 地址 | 本机实测值，不入库 |

## 4. 启动顺序（Git Bash, Windows）

```bash
# 终端 1：Django（已重建 Python 3.12 venv）
cd /f/SEC/IntruderDetection/PhotoBlogServer
./.venv/Scripts/python.exe manage.py runserver 0.0.0.0:8000

# 终端 2：F1 WebSocket 中继（新进程）
cd /f/SEC/IntruderDetection/PhotoBlogServer
./.venv/Scripts/python.exe notify/ws_server.py
# 期望：WS server listening on ws://0.0.0.0:8765

# 终端 3：验证客户端（可选，先连上再触发检测）
cd /f/SEC/IntruderDetection/PhotoBlogServer
./.venv/Scripts/python.exe notify/test_client.py --timeout 60

# 终端 4：边缘端（图片或摄像头）
cd /f/SEC/IntruderDetection/YOLOv5
./.venv/Scripts/python.exe detect.py --weights yolov5s.pt --source data/images/bus.jpg \
    --project runs/detect --name f1_demo --exist-ok
# 摄像头： --source 0

# 终端 5：Android
cd /f/SEC/IntruderDetection/PhotoViewer
./gradlew assembleDebug
adb reverse tcp:8000 tcp:8000    # 媒体 URL 由 Django 生成 127.0.0.1:8000，模拟器需反向映射
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.example.photoviewer/.MainActivity
```

Android WS 地址 `ws://10.0.2.2:8765` 不需要 `adb reverse`；只有图片 URL 需要 8000 反向映射。

## 5. 验证步骤与预期行为

### 5.1 链路验证（WS 正常）

1. 三端启动后，test_client 输出：
   ```
   [client] auth reply: {'type': 'auth_ok', 'username': '<username>'}
   [client] pong (ping/pong ok)
   ```
2. 执行一次边缘检测，边缘端输出：
   ```
   [ChangeDetection] Upload result: 201
   [WsPublisher] sent event image_id=7 post_id=7 class=person
   ```
3. test_client 立即收到（本机实测）：
   ```
   [event] 17:49:59.366 image_id=7 post_id=7 class=person conf=0.8799
           bbox=[0.5805, 0.0667, 0.8922, 1.0] title='person [5799]'
           owner_tag=5799 service_latency_ms=0.0
   ```
4. Android 列表顶部出现新卡片，红色描边，副标题显示 `실시간 · person 0.90 · 0.0ms`；
   点击进入详情可见红框与 `class/conf/bbox/service latency` 信息栏。

### 5.2 断线 + 30 秒轮询兜底

1. 停止 WS 中继进程；Android 副标题变为 `실시간 재연결 중... (30초 폴링)`。
2. 此状态下再执行一次检测：边缘端仍 `Upload result: 201`，但无 WS 事件。
3. 30 秒内（下一次轮询）Android 列表自动出现该新帖子，证明 HTTP 轮询兜底生效。
4. 重启 WS 中继，Android 自动重连，副标题恢复 `실시간 연결됨 · <username>`。

### 5.3 无变化不上报（对照）

```bash
./.venv/Scripts/python.exe detect.py --weights yolov5s.pt --source data/images/bus.jpg \
    --project runs/detect --name f1_none --exist-ok --conf-thres 0.9
```
置信度全部低于阈值 → 无检测类别 → 不上传、无事件（test_client 无输出）。

### 5.4 Wireshark 四阶段取证（建议过滤器 `tcp.port == 8765`）

1. TCP 三次握手（SYN / SYN,ACK / ACK）。
2. HTTP `GET /` + `Upgrade: websocket` → `101 Switching Protocols`（同一 TCP 连接）。
3. 客户端 auth 文本帧（Client→Server，Masked）→ `{"type":"auth_ok",...}`（Server→Client，Unmasked）。
4. 检测触发后的 event 文本帧（含 `image_id/post_id/class/conf/bbox/owner_tag/ts`）与 `service_latency_ms`。

### 5.5 本地已保存的验证截图（`…\81b33450\verification\`）

| 文件 | 内容 |
|---|---|
| `f1_main_after_launch.png` | 启动即 `실시간 연결됨 · <username>`，历史帖子含 `[5799]` |
| `f1_main_event_bus.png` | 事件到达：顶部红框卡片、副标题 `실시간 · person 0.90 · 0.0ms` |
| `f1_detail_bbox3.png` | 详情页 bbox 红框 + `class=person conf=0.90 bbox=[0.830,0.366,1.000,0.813] service latency=1.0ms` |
| `f1_ws_down_immediate.png` | WS 停止后：`실시간 재연결 중...` |
| `f1_ws_polling_fallback.png` | WS 停止期间仍通过 30 秒轮询刷新出新帖子 |
| `f1_reconnect_restored2.png` | WS 重启后自动重连成功 |

> 正式报告用的截图/视频需自行补拍：至少同时出现地址/终端路径、账号、时间、运行结果中的 2 项以上，
> 并嵌入 PPT。以上仅为本机联调留档。

## 6. 已知限制与说明

- 依据既定方案复用管理员 token 自动登录，未新增登录 UI；`local.properties` 不入库。
- 边缘端上传的图片是 YOLO 已绘制检测框的 `im0`（原工程行为），详情页红框为 F1 事件独立叠加，可能与图中烘焙框重叠。
- Django 生成的 `image_url` 为 `127.0.0.1:8000`，模拟器通过 `adb reverse tcp:8000 tcp:8000` 访问；真机需改为服务器局域网 IP。
- WS 中继无持久化消息队列：仅保留最近 20 条内存历史（新订阅者收到最近 10 条），进程重启后清空，Android 依赖 HTTP 轮询补齐。
- 断线期间边缘端事件最多缓存 100 条，重连后补发；进程退出则丢弃（由重跑检测或轮询兜底）。

## 7. 구두확인 예상 질문 (F1)

1. **왜 WebSocket인가? SSE/MQTT가 아니라?**
   이벤트는 서버→클라이언트 단방향이면 충분하지만, 인증/핑/재연결을 같은 연결에서 다루고
   Android OkHttp가 기본 지원하며, MQTT처럼 별도 브로커 인프라가 필요 없다. SSE는 브라우저
   EventSource 중심이고 Android에서 직접 지원이 약하다. 101 핸드셰이크는 HTTP `GET` +
   `Upgrade: websocket` + `Sec-WebSocket-Key` → 서버 `101 Switching Protocols` +
   `Sec-WebSocket-Accept`(Key의 SHA-1/base64) 후 **같은 TCP 연결**에서 프레임 전송으로 전환된다.
2. **끊김 시 왜 30초 폴링 + 지수 백오프인가?**
   WS 재연결은 1→2→4→…→30초로 늘려 재연결 폭주를 막고, 연결이 없을 때만 30초 주기 HTTP
   목록 조회로 새 글을 보장한다(최종 일관성). 폴링은 WS가 살아 있으면 완전히 멈춘다.
   서버는 최근 이벤트 10개를 새 구독자에게 보내고, 클라이언트는 재연결 후 목록을 다시 읽는다.
3. **인증은 어떻게 하나?**
   DRF `/api-token-auth/`로 받은 토큰을 WS 첫 프레임 `{"type":"auth","token":...}`로 보내고,
   서버가 `authtoken_token`을 조회해 `auth_ok` 또는 `1008` 종료로 응답한다. 토큰은
   `local.properties`(git 제외)에서 BuildConfig로 주입되어 앱 시작 시 자동 로그인된다.
4. **가장 큰 삽질 하나?**
   상세 화면의 bbox가 어긋난 문제. 원인은 Glide `centerCrop` + `adjustViewBounds`로 화면에
   표시된 이미지 영역과 실제 이미지 좌표가 달라진 것. `fitCenter`로 표시 방식을 고정하고
   bbox를 [0,1] 정규화 좌표로 전달해 오버레이에서 `viewWidth/Height`를 곱하는 방식으로 해결.