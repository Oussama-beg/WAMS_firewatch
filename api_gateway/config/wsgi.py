"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: wsgi.py."""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
application=get_wsgi_application()
