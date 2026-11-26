"""QODER-ADD (FN3 step 3): PythonAnywhere / production settings overlay.

``config/settings.py`` is deliberately left untouched (DEBUG=True, ALLOWED_HOSTS=
['*'], db.sqlite3 next to manage.py) so the local three-tier joint-debug demo keeps
behaving exactly as recorded in the demo video.  This module only *overrides* what
has to change for a hosted deployment and inherits everything else (INSTALLED_APPS,
DRF, Asia/Seoul TIME_ZONE, MEDIA_ROOT, ...).

Activate it with either

    python manage.py migrate --settings=config.settings_production
    os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings_production'   # in WSGI

Secrets are read from environment variables only — this file contains variable
NAMES, never values:

    DJANGO_SECRET_KEY             set it to a fresh `django-admin generate-secretkey`
    DJANGO_ALLOWED_HOST           comma separated, e.g. ansf.pythonanywhere.com
    DJANGO_SQLITE_PATH            absolute path of the sqlite file on PA
    DJANGO_CSRF_TRUSTED_ORIGINS   comma separated https origins, e.g.
                                  https://ansf.pythonanywhere.com
"""

import os

from .settings import BASE_DIR  # inherited paths (PhotoBlogServer/)
from .settings import *  # noqa: F401,F403  noqa: *  (overlay, not a duplicate config)

# ------------------------------------------------------------------ security
DEBUG = False

# settings.py already takes the key from DJANGO_SECRET_KEY; refuse to serve
# production traffic with the development placeholder.
_SECRET_FALLBACK = 'django-insecure-local-development-only'
if os.environ.get('DJANGO_SECRET_KEY', _SECRET_FALLBACK) == _SECRET_FALLBACK:
    # Fail loudly instead of shipping a guessable key to a public URL.
    raise RuntimeError(
        'DJANGO_SECRET_KEY is not set — export it (or source ~/.finalterm_env) '
        'before running with config.settings_production.')
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']

_allowed = os.environ.get('DJANGO_ALLOWED_HOST', '').strip()
ALLOWED_HOSTS = [h.strip() for h in _allowed.split(',') if h.strip()] or [
    '.pythonanywhere.com', 'localhost', '127.0.0.1',
]

_trusted = os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').strip()
CSRF_TRUSTED_ORIGINS = [o.strip() for o in _trusted.split(',') if o.strip()] or [
    'https://%s' % h for h in ALLOWED_HOSTS if h not in ('localhost', '127.0.0.1')
    and not h.startswith('.')
]

# PythonAnywhere terminates TLS in front of the app.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True

# ----------------------------------------------------------------- static/media
# collectstatic target; map the PA Web tab URL /static/ onto this directory.
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_ROOT = os.environ.get('DJANGO_MEDIA_ROOT') or BASE_DIR / 'media'

# ------------------------------------------------------------------- database
# Still SQLite (the assignment uses SQLite; PA free tier supports it).  The path is
# absolute so it no longer depends on the console's current working directory.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.environ.get('DJANGO_SQLITE_PATH') or str(BASE_DIR / 'db.sqlite3'),
        'ATOMIC_REQUESTS': False,
    }
}

# ---------------------------------------------------------------------- logging
# No DEBUG page in production -> keep a readable log PA can show in the Web tab.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': os.environ.get('DJANGO_LOG_LEVEL', 'INFO')},
}

# F1 note: the WebSocket relay (PhotoBlogServer/notify/ws_server.py, port 8765) is a
# separate long-lived process.  PythonAnywhere free tier cannot open extra ports and
# kills long-running consoles, so the relay stays local-only; hosted clients fall back
# to the 30-second REST polling path that MainActivity already implements.
