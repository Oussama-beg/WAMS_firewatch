"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: wsgi.py."""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
application=get_wsgi_application()
