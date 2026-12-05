"""Code map: Report service: fire reports, comments, voting, and report events. File: wsgi.py."""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
application=get_wsgi_application()
