"""
WSGI config — used by Gunicorn in production and Django's dev server.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "notes_project.settings")

application = get_wsgi_application()
