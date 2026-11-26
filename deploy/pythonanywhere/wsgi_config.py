# QODER-ADD (FN3 step 3): content for the PythonAnywhere WSGI file.
#
# PA -> Web tab -> "WSGI configuration file" -> open the editor for
#   /var/www/<your-username>_pythonanywhere_com_wsgi.py
# replace the whole file with this, fix PA_USER/path once, [Save], then [Reload].
#
# It loads config.settings_production (DEBUG=False, real secret key, host pinning);
# the local demo keeps using config.settings because manage.py is unchanged.

import os
import sys

# --- 3 things to check if you copy this verbatim -------------------------------
PA_USER = "ansf"                                     # your PythonAnywhere username
PROJECT_DIR = "/home/%s/FinalTerm/PhotoBlogServer" % PA_USER   # dir containing manage.py
SECRETS_FILE = "/home/%s/.finalterm_env" % PA_USER   # created by pa_deploy.sh, mode 600

if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

# Secrets are kept outside the git checkout; only variable names are in the repo.
if os.path.exists(SECRETS_FILE):
    with open(SECRETS_FILE, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("export "):
                key, _, value = line[len("export "):].partition("=")
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings_production")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
