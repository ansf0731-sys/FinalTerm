# F2 이미지 블로그 AI 검색 챗봇 — 구현 및 검증 노트 / F2 AI 图像检索聊天机器人说明

本文件只描述 F2 的增量改动、启动方式与验证步骤。所有新增代码带 `QODER-ADD` 标记。

## 1. 架构

```
Android (PhotoViewer)                    Host PC
┌──────────────────────────┐   WebView   ┌──────────────────────────────────────────┐
│ MainActivity "AI 검색"    │ ──────────▶ │ Streamlit app.py :8501                   │
│ ChatbotActivity (WebView) │             │   └─ bot.py                              │
└──────────────────────────┘             │        ├─ LangChain tool search_posts    │
                                         │        │    └─ retrieval.py (read-only DB)│
      Django :8000 (images) ◀────────────┼────────┘        └─ PhotoBlogServer/db.sqlite3
                                         │   ChatPromptTemplate                     │
                                         │      | ChatOllama(gemma3, local :11434)  │
                                         │      | StrOutputParser                   │
                                         └──────────────────────────────────────────┘
```

- 检索是**确定性工具调用**（LangChain `@tool`），不依赖小模型自主决定调用工具，保证질의마다 같은 결과.
- 回答链固定为 `ChatPromptTemplate | ChatOllama | StrOutputParser`；没有命中时直接返回固定文案，不让模型自由发挥.
- 每条回答必须出现 `image_id=숫자`；若模型漏写，`ensure_citation()` 强制追加出处（含原图 URL）.

## 2. 变更文件清单（路径 / 函数 / 行号）

### 2.1 AI 端（新增 `ai/`，独立 Python 3.12 venv）

| 文件 | 位置 | 说明 |
|---|---|---|
| `ai/retrieval.py` | `parse_question` L114；`_to_local` L122；`search_posts` L133；`get_post` L187；`count_posts` L212 | 只读 SQLite；解析 날짜/시간대/키워드(5799, class, 한·중·영)；UTC→本地时区；命中排序 |
| `ai/bot.py` | `NO_PROXY` 修正 L12-15；`@tool search_posts_tool` L46；`get_post_tool` L52；`build_llm` L61；`build_chain` L65；`ensure_citation` L73；`ask` L84；`retrieval_only_answer` L95；`ollama_status` L109 | 检索工具 + LangChain 链 + 强制 image_id 引注 + 无命中固定回答 |
| `ai/app.py` | `set_page_config` L14；`answer_question` L86 | Streamlit 对话 UI（`st.chat_input`/`st.chat_message`/`session_state`）、图片+原图链接、侧栏诊断 |
| `ai/cli.py` | `main` L20 | 终端验证脚本（可按 `--no-llm` 只测检索） |
| `ai/.streamlit/config.toml` | — | `enableCORS=false` 等，允许 Android WebView 建立 Streamlit WebSocket（仅本地演示） |
| `ai/requirements.txt` | — | streamlit / langchain / langchain-ollama |

### 2.2 Android

| 文件 | 位置 | 说明 |
|---|---|---|
| `ChatbotActivity.kt` | 新增 | WebView 打开 Streamlit，进度条，返回键 |
| `activity_chatbot.xml` | 新增 | Toolbar + ProgressBar(3dp) + WebView |
| `res/menu/menu_main.xml` | 新增 | Toolbar 菜单项 `AI 검색` |
| `MainActivity.kt` | `onCreateOptionsMenu` L194；`onOptionsItemSelected` L200-205 | 菜单入口打开 ChatbotActivity |
| `AndroidManifest.xml` | F2 `<activity .ChatbotActivity>` | 注册页面 |
| `app/build.gradle` | `F2_CHAT_URL` buildConfigField | 地址来自 `local.properties`（不入库） |
| `local.properties`（本地） | `F2_CHAT_URL` | 本机实测值，不提交 |

### 2.3 环境变量（只写变量名）

`OLLAMA_MODEL`（기본 gemma3）、`OLLAMA_BASE_URL`（기본 http://127.0.0.1:11434）、`PHOTOBLOG_DB`（기본 ../PhotoBlogServer/db.sqlite3）、`PHOTOBLOG_MEDIA_BASE`（기본 http://127.0.0.1:8000）。

## 3. 启动命令（Git Bash, Windows）

```bash
# 1) Ollama（已用 winget 安装 0.40.18，服务随安装启动）
ollama --version
ollama pull gemma3          # 已下载：gemma3:latest, 3.9B Q4_K_M, 3.35GB
ollama list

# 2) F2 AI 应用（独立 venv）
cd /f/SEC/IntruderDetection/ai
./.venv/Scripts/python.exe -m pip install -r requirements.txt   # 首次
./.venv/Scripts/streamlit.exe run app.py

# 3) 边缘端/服务端（同 F1，需保持运行）
cd ../PhotoBlogServer && ./.venv/Scripts/python.exe manage.py runserver 0.0.0.0:8000
cd ../PhotoBlogServer && ./.venv/Scripts/python.exe notify/ws_server.py

# 4) Android（WebView 会加载 http://10.0.2.2:8501）
cd ../PhotoViewer && ./gradlew assembleDebug
adb reverse tcp:8000 tcp:8000
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

`.streamlit/config.toml` 中 `enableCORS=false / enableXsrfProtection=false` 仅用于本地 WebView 嵌入；
若部署到公网，必须改回安全默认值并使用 HTTPS/WSS。

## 4. 验证步骤与实测输出

### 4.1 边缘端生成带 5799 的数据

F1 的检测上传已经产生标题/正文含 5799 的帖子（如 `person [5799]`）。F2 直接复用这些 DB 记录。

### 4.2 命中场景（真实输出）

```bash
cd ai
PYTHONIOENCODING=utf-8 ./.venv/Scripts/python.exe cli.py "오늘 저녁 5799 person 사진"
```
实测：
```
[2] filters: {"date": "2026-11-26", "hour_range": [17, 24], "keywords": ["person", "5799"]}
[3] hits: 6
[4] answer:
오늘 저녁 5799 person 사진에 대한 검색 결과는 다음과 같습니다.
* image_id=10: 제목: "person [5799]", 촬영 시각: 2026-11-26 17:54:35, ...
* image_id=9: ...
```
- answer 中必须出现 `image_id=`；Streamlit 页面在文字下方按命中顺序展示图片，并提供 `원본 이미지 열기` 原图链接。

### 4.3 无命中场景（真实输出）

```bash
PYTHONIOENCODING=utf-8 ./.venv/Scripts/python.exe cli.py "2020년 1월 1일 5799"
```
实测：
```
[3] hits: 0
[4] answer:
검색 결과가 없습니다. (未找到相关图像)
```
原因：日期过滤 + 5799 필터 → 0 行；`ask()` 直接返回固定文案，不调用 LLM，避免编造。

### 4.4 Android 集成验证（截图已留档）

| 文件 | 内容 |
|---|---|
| `f2_main_menu.png` | 主界面右上 `AI 검색` 菜单 |
| `f2_sidebar_open.png` | WebView 内 Streamlit：Ollama 연결됨 gemma3:latest、DB 행 수 10、샘플 질문 |
| `f2_answer_top.png` | 提问 `오늘 저녁 5799 person 사진` + 回答含 image_id=10/9/8/7 |
| `f2_answer_full.png` | 命中图片卡片 + `image_id` 캡션 + 원본 링크 |

截图路径：`…\81b33450\verification\`。正式报告请自行重拍并保证四要素（终端路径/账号/时间/结果）≥2 项。

## 5. 已知限制 / 本机踩坑记录

- **httpx 解析 NO_PROXY 失败**：Windows 环境继承 `NO_PROXY=... [::1] ...`，`ollama` 客户端在 import 时崩溃
  （`Invalid port: ':1]'`）。在 `ai/bot.py` 导入 `langchain_ollama` 前把 `NO_PROXY` 规范为 `localhost,127.0.0.1`。
- **Streamlit WebView 被拒**：日志 `Rejecting WebSocket connection with disallowed Origin or Host header`，
  通过 `ai/.streamlit/config.toml` 关闭 CORS/XSRF 校验解决（仅本地演示）。
- **时区**：Django `auto_now_add` 存 UTC，SQLite 无时区；`retrieval._to_local()` 显式按 UTC 解析再转本地，
  否则“저녁/傍晚”会把 17:54 KST 误判成 08:54 而过滤掉。
- **控制台编码**：Windows Python 默认 GBK，`cli.py` 强制 stdout UTF-8；命令行前可加 `PYTHONIOENCODING=utf-8`。
- 检索非向量库语义搜索：按时间/关键词/类别过滤 + 排序，足够本作业规模；如需语义检索可后续加 embedding。

## 6. 구두확인 예상 질문

1. **为什么用本地 Ollama/gemma3？** 图像与检测记录不出本机，无外部 API 费用；`ChatOllama` 走本地 11434。
2. **image_id 强制附注如何防幻觉？** 上下文只包含 DB 实际行；prompt 要求引用 `image_id`；
   `ensure_citation()` 检测缺失时追加出处；空结果直接固定回答，不经过 LLM。
3. **检索失败兜底？** DB 连接/查询异常返回空列表；Ollama 未连接时 UI 显示 `retrieval_only_answer` 检索结果 + 警告，不编造摘要。
4. **工具调用是否让模型自主决定？** 否，用确定性 LangChain tool `search_posts` 先检索再生成，
   避免小模型工具选择不稳定；`get_post_tool` 可按键查详情。