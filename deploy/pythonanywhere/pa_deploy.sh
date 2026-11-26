#!/usr/bin/env bash
# QODER-ADD (FN3 step 3): one-shot PythonAnywhere deploy for FinalTerm / PhotoBlogServer.
#
# Run this INSIDE the PythonAnywhere "Bash" console (Files -> Bash, or the Bash tab).
# It cannot do the browser part for you: creating the Web app, pasting the WSGI file,
# mapping static files and clicking [Reload] are 4 mouse actions in the Web tab —
# see PA_배치매뉴얼_中韩对照.md next to this script.
#
# Nothing here prints secret values.  Secrets live in ~/.finalterm_env (mode 600),
# which is outside the git checkout and outside the submission package.
set -euo pipefail

PA_USER="${PA_USER:-ansf}"                       # your PythonAnywhere username
REPO="${REPO_URL:-https://github.com/ansf0731-sys/FinalTerm.git}"
APP_ROOT="/home/${PA_USER}/FinalTerm"
PROJ="${APP_ROOT}/PhotoBlogServer"               # the dir that holds manage.py
VENV_NAME="${VENV_NAME:-finalterm}"
PY_BIN="${PA_PYTHON:-/usr/bin/python3.10}"       # PA system pythons: ls /usr/bin/python3.*
SECRETS="${HOME}/.finalterm_env"
WSGI_TARGET="/var/www/${PA_USER}_pythonanywhere_com_wsgi.py"
SETTINGS="--settings=config.settings_production"

echo "[1/6] source code -> ${APP_ROOT}"
if [ -d "${APP_ROOT}/.git" ]; then
  git -C "${APP_ROOT}" fetch origin && git -C "${APP_ROOT}" reset --hard origin/main
else
  git clone "${REPO}" "${APP_ROOT}"
fi
[ -f "${PROJ}/manage.py" ] || { echo "!! ${PROJ}/manage.py missing — wrong repo layout"; exit 1; }

echo "[2/6] virtualenv ${VENV_NAME} (${PY_BIN})"
workon "${VENV_NAME}" 2>/dev/null || mkvirtualenv --python="${PY_BIN}" "${VENV_NAME}"
pip install --upgrade pip
pip install -r "${PROJ}/requirements.txt"
python -c "import django, rest_framework, corsheaders, PIL; print('deps ok django', django.get_version())"

echo "[3/6] secrets file ${SECRETS}"
if [ ! -f "${SECRETS}" ]; then
  umask 077
  cat > "${SECRETS}" <<EOF
# read by pa_deploy.sh and by the PA WSGI file — never commit this
export DJANGO_SECRET_KEY="$(python -c "from django.core.management.utils import get_random_secret_key as g; print(g())" 2>/dev/null || echo REPLACE_ME)"
export DJANGO_ALLOWED_HOST="${PA_USER}.pythonanywhere.com"
export DJANGO_CSRF_TRUSTED_ORIGINS="https://${PA_USER}.pythonanywhere.com"
export DJANGO_SQLITE_PATH="${PROJ}/db.sqlite3"
export DJANGO_SUPERUSER_NAME="admin"
export DJANGO_SUPERUSER_EMAIL="change-me@example.com"
export DJANGO_SUPERUSER_PASSWORD="change-me"
EOF
  chmod 600 "${SECRETS}"
  echo "!! created ${SECRETS} with placeholders."
  echo "!! Edit DJANGO_SUPERUSER_EMAIL / DJANGO_SUPERUSER_PASSWORD (and keep the"
  echo "!! generated DJANGO_SECRET_KEY), then re-run this script."
  exit 1
fi
# shellcheck disable=SC1090
source "${SECRETS}"
case "${DJANGO_SUPERUSER_PASSWORD}" in change-me|"") echo "!! set a real DJANGO_SUPERUSER_PASSWORD in ${SECRETS} first"; exit 1;; esac
grep -q "REPLACE_ME" <<<"${DJANGO_SECRET_KEY:-}" && { echo "!! DJANGO_SECRET_KEY still a placeholder"; exit 1; }
echo "    allowed host = ${DJANGO_ALLOWED_HOST}"

echo "[4/6] migrate + collectstatic + superuser + seed 5799"
cd "${PROJ}"
python manage.py migrate ${SETTINGS}
python manage.py collectstatic --noinput ${SETTINGS}
DJANGO_SUPERUSER_PASSWORD="${DJANGO_SUPERUSER_PASSWORD}" python manage.py createsuperuser --noinput \
  --username "${DJANGO_SUPERUSER_NAME}" --email "${DJANGO_SUPERUSER_EMAIL}" ${SETTINGS} \
  || echo "    (superuser already exists — fine)"
# QODER-ADD (FN3): db.sqlite3 and media/ are gitignored, so a fresh clone is empty.
# blog/fixtures/seed_5799.json + seed_5799_media (54 real webcam detections, tag 5799)
# are committed and this command is idempotent (safe to re-run after every pull).
python manage.py seed_5799 --author "${DJANGO_SUPERUSER_NAME}" ${SETTINGS}
python manage.py check ${SETTINGS}

echo "[5/6] smoke test through runserver (PA-only, not the public URL yet)"
python manage.py runserver 127.0.0.1:8899 --noreload ${SETTINGS} & SRV=$!
sleep 5
code="$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:8899/api_root/Post/" || echo 000)"
home="$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:8899/" || echo 000)"
kill "${SRV}" 2>/dev/null || true
echo "    GET /api_root/Post/ -> ${code}   (200 = list, 401/403 = token required, both mean routing works)"
echo "    GET /               -> ${home}"
[ "${code}" = "000" ] && { echo "!! runserver did not answer — check the console output above"; exit 1; }

echo "[6/6] what to do in the PA Web tab (browser — you click these)"
echo "    a) Web -> Add a new WSGI configuration file -> Django -> ${PA_USER}.pythonanywhere.com"
echo "    b) edit ${WSGI_TARGET} and paste deploy/pythonanywhere/wsgi_config.py"
echo "       (change nothing else; it sources ${SECRETS} itself)"
echo "    c) Static files:  URL /static/  ->  directory ${PROJ}/staticfiles/"
echo "       Media files :  URL /media/   ->  directory ${PROJ}/media/"
echo "    d) Source code directory must be  ${PROJ}"
echo "    e) [Reload], then open  https://${DJANGO_ALLOWED_HOST}/api_root/Post/"
echo
echo "After [Reload], the site already shows the 54 seeded 5799 detections —"
echo "verify:  curl https://${DJANGO_ALLOWED_HOST}/api_root/Post/?format=json | grep 5799"
echo "Optional: add NEW detections from your own machine (real data, not bus.jpg):"
echo "    export PHOTO_BLOG_BASE=https://${DJANGO_ALLOWED_HOST}"
echo "    export DJANGO_USERNAME=${DJANGO_SUPERUSER_NAME:-admin} DJANGO_PASSWORD='<the password from ~/.finalterm_env>'"
echo "    cd YOLOv5 && .venv/Scripts/python detect.py --weights yolov5s.pt --source <your webcam clip> --publish"
echo "(WS relay stays local: PA free tier cannot hold port 8765 — see the manual.)"
