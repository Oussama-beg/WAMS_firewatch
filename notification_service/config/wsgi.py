"""Code map: Notification service: in-app notification records and email-only notification delivery. File: wsgi.py."""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
application=get_wsgi_application()
