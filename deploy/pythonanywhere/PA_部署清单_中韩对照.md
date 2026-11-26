# PythonAnywhere 部署清单 / 배포 매뉴얼（FN3 第 3 步）

对象 / 대상: PhotoBlogServer（Django Service 层）部署到 PythonAnywhere，拿到正式 URL 填进报告书第 15/22 页。
Qoder 已把脚本、WSGI、settings 全部写好 / Qoder가 스크립트·WSGI·settings를 모두 작성함。
**浏览器控制台里的 5 次点击只能你本人做 / 웹 콘솔 클릭 5회는 너만 가능**（平台限制，脚本无法代点）。

---

## 0. Qoder 生成的文件 / 생성된 파일

| 파일 | 경로 | 역할 |
|---|---|---|
| 一键部署 bash | `deploy/pythonanywhere/pa_deploy.sh` | clone → virtualenv → pip → migrate → collectstatic → superuser → **seed 5799** → 冒烟测试 |
| 种子数据 JSON | `PhotoBlogServer/blog/fixtures/seed_5799.json` | 54 条本人 webcam 检测记录（标题带 `5799`，本地 image_id 6~59，含 created/published 时间） |
| 种子图片 | `PhotoBlogServer/blog/fixtures/seed_5799_media/posts/2026/11/26/*.jpg` | 上述 54 条对应的真实帧（1.8 MB，随仓库分发；`media/` 本身仍被 .gitignore） |
| 种子命令 | `PhotoBlogServer/blog/management/commands/seed_5799.py` | 读 JSON + 拷图进 `MEDIA_ROOT`，按 (author,title,image) 幂等；`--dry-run` 可先看计划 |
| WSGI 内容 | `deploy/pythonanywhere/wsgi_config.py` | 粘贴到 `/var/www/<user>_pythonanywhere_com_wsgi.py` |
| 生产 settings | `PhotoBlogServer/config/settings_production.py` | DEBUG=False、host 锁定、STATIC_ROOT、绝对 sqlite 路径；**不改** `config/settings.py`（本地演示照旧） |
| Edge 端可指向线上 | `YOLOv5/changedetection.py` 第 17–20 行 `# QODER-ADD` | `PHOTO_BLOG_BASE` 环境变量覆盖 `HOST`，默认仍是 `http://127.0.0.1:8000` |

密钥只以**变量名**出现在仓库里 / 비밀은 변수명만 저장: `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOST`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_SQLITE_PATH`, `DJANGO_SUPERUSER_*` — 值放在 PA 家目录 `~/.finalterm_env`（600 权限，不在 git、不在提交包）。

---

## 1. 依赖审计 / 의존성 감사（手册里"补 channels/redis"这一条不成立）

`PhotoBlogServer/requirements.txt` 实测内容：

| 包 | 状态 | PA 是否需要 |
|---|---|---|
| `Django>=4.2,<7.0` | 有 | 需要 |
| `djangorestframework>=3.14` | 有 | 需要（`/api_root/`、`/api-token-auth/`） |
| `djangorestframework-simplejwt>=5.3` | 有 | 可选，装了无害 |
| `django-cors-headers>=4.0` | 有 | 需要 |
| `Pillow>=10.0` | 有 | 需要（ImageField） |
| `requests>=2.31` | 有 | 服务端不必需，留着 |
| `websockets>=12.0` | **已有**（F1 加的） | PA 上用不到，见第 4 节 |

结论 / 결론: F1 的实时通道是自研 `websockets` 中继（`PhotoBlogServer/notify/ws_server.py`，独立进程 8765），**不是** Django Channels，也**不用** Redis → 不需要往 requirements 里加 `channels` / `redis`。加了反而会让 PA 装一堆用不上的东西。
`ai/requirements.txt`（streamlit / langchain / langchain-ollama）**不部署**到 PA，理由见第 4 节。

---

## 2. 你本人在 PA 网页做的 5 步 / 브라우저에서 직접 하는 5단계

| # | 中文 | 한국어 |
|---|---|---|
| 1 | Web 页没有内容前，先进 **Files → Bash**，跑：`bash ~/FinalTerm/deploy/pythonanywhere/pa_deploy.sh`（脚本自己 clone；第一次会生成 `~/.finalterm_env` 并停下，让你填 superuser 邮箱/密码，再跑一次） | 웹 탭에 들어가기 전에 **Files → Bash**에서 `bash ~/FinalTerm/deploy/pythonanywhere/pa_deploy.sh` 실행. 첫 실행은 `~/.finalterm_env`를 만들고 멈추니 메일·비밀번호를 채운 뒤 다시 실행. |
| 2 | 回到 **Web** 标签 → *Add a new WSGI configuration file* → 选 Django → 域名选 `<user>.pythonanywhere.com` | **Web** 탭 → *Add a new WSGI configuration file* → Django 선택 → 도메인 `<user>.pythonanywhere.com` |
| 3 | 打开该 WSGI 文件编辑器，整份替换成 `deploy/pythonanywhere/wsgi_config.py` 的内容，只改开头的 `PA_USER`；**Source code directory** 填 `/home/<user>/FinalTerm/PhotoBlogServer`（`manage.py` 所在目录） | WSGI 편집기 내용을 `wsgi_config.py`로 통째 교체, 맨 위의 `PA_USER`만 수정. **Source code directory** = `/home/<user>/FinalTerm/PhotoBlogServer` |
| 4 | Static files: URL `/static/` → directory `/home/<user>/FinalTerm/PhotoBlogServer/staticfiles/`；Media files: URL `/media/` → `/home/<user>/FinalTerm/PhotoBlogServer/media/` | Static `/static/` → `.../staticfiles/`, Media `/media/` → `.../media/` |
| 5 | 点 **Reload**，然后开 `https://<user>.pythonanywhere.com/api_root/Post/` 与 `/` | **Reload** 후 `https://<user>.pythonanywhere.com/api_root/Post/` 와 `/` 열기 |

期望 / 기대: `/api_root/Post/` 未带 token 返回 **401**（= 路由与鉴权都活着），带 token 返回 **200**；`/` 返回 **200** 且能看到 "Photo Blog" 列表页。

---

## 3. 部署后的验证命令 / 확인 명령（你自己也能跑）

```bash
# PA Bash —— 脚本跑完（含 seed_5799）后再确认
curl -s -o /dev/null -w "list(no token) %{http_code}\n" https://<user>.pythonanywhere.com/api_root/Post/
curl -s -o /dev/null -w "home            %{http_code}\n" https://<user>.pythonanywhere.com/
# 种子数据自检：应出现 title 里带 5799 的记录（54 条，image_id 6~59）
curl -s https://<user>.pythonanywhere.com/api_root/Post/?format=json | grep -c 5799
```

若某次 pull 后想单独补种子（幂等，不会重复）：

```bash
cd ~/FinalTerm/PhotoBlogServer
workon finalterm && source ~/.finalterm_env
python manage.py seed_5799 --author admin --settings=config.settings_production
# 先看计划不写库：加 --dry-run
```

```powershell
# 你本机 Windows PowerShell —— 可选：再给线上库追加"新的"webcam 检测（不是 bus.jpg）
# 注意：54 条历史检测已由 seed_5799 灌好，这步只是演示 Edge→线上 Service 的实时链路
$env:PHOTO_BLOG_BASE = "https://<user>.pythonanywhere.com"
$env:DJANGO_USERNAME = "admin"; $env:DJANGO_PASSWORD = "<~/.finalterm_env里的密码>"
cd F:\SEC\IntruderDetection\YOLOv5
.venv\Scripts\python.exe detect.py --weights yolov5s.pt --source <webcam clip>.mp4 --conf-thres 0.5 --vid-stride 4 --publish
```

看到 `Upload result: 201` 就说明线上 Service 层真的收到了本机 webcam 检测的图。

Android 端要连线上：`PhotoViewer/app/src/main/java/com/example/photoviewer/ApiService.kt:27`
`const val BASE_URL = "http://10.0.2.2:8000/"` → 改成 `"https://<user>.pythonanywhere.com/"` 后重新 Build（https 不需要 cleartext 白名单）。**这一步会改动客户端源码，建议只在报告里写"可切换"，提交包保留本地联调版本。**

---

## 4. 诚实的限制 / 정직한 제한（答辩被问到就这么答）

1. **F1 实时 WebSocket 中继不能上 PA 免费版**：`notify/ws_server.py` 是常驻进程并监听 8765 端口；PA free 不允许开额外端口、也不允许 always-on 进程。所以线上环境走的是客户端本来就实现的 **30 秒 REST 轮询兜底**（`MainActivity.kt:30-35`），实时高亮/低延迟数字（1.0ms 级）来自本地联调演示，已由演示视频与举证截图证明。
2. **F2 AI 检索问答不部署**：依赖本机 Ollama(gemma3) + Streamlit(8501)，PA free 既不能常驻也不能装本地大模型。线上只部署 Service 层（Django + DRF）。
3. **数据库仍是 SQLite**（作业要求），`db.sqlite3` 与 `media/` 被 `.gitignore` 排除 → PA 上是干净库。因此仓库**随带** `blog/fixtures/seed_5799.json` + 54 张 JPEG（1.8 MB），`pa_deploy.sh` 第 4 步会自动跑 `manage.py seed_5799` 把它们灌进线上库并拷进 `media/`；幂等，可重复执行。这样线上无需再跑一次 Edge 上传也有本人 webcam 数据。
4. **免费档每天要续命**：Web 标签里的 "Run until 30 days" 按钮每天要点（或每天 Reload 一次），**截止日前保持在线**，否则 URL 变 403/停用。
5. 域名以实际 PA 用户名为准（当前窗口显示是 `ansf`）；`ALLOWED_HOSTS` 由 `DJANGO_ALLOWED_HOST` 注入，不要写死。

---

## 5. 提交包与安全 / 제출 패키지·보안

- admin 的 DRF token **已轮换**：旧 key 请求返回 401，新 key 返回 200；仓库任何 commit 都不含明文 token（已用 `git log -S` 复验）。
- `*.pcap` / `f1.pcap` / `~/.finalterm_env` / `db.sqlite3` / `media/` **不进** git、不进提交包。
- 拿到 URL 后：报告书第 15 页（线上地址）与第 22 页（PA URL + git URL + commit hash）由 Qoder 回填，`url.txt` 一行一个链接。

内容由 Qoder 生成，实际点击与每日续期由本人负责。
