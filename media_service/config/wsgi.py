"""Code map: Media service: validates and stores uploaded report images and videos. File: wsgi.py."""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
application=get_wsgi_application()
