"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: settings.py."""
import os
SECRET_KEY=os.getenv("DJANGO_SECRET_KEY","dev-gateway-key")
DEBUG=False
ALLOWED_HOSTS=["*"]
ROOT_URLCONF="config.urls"
INSTALLED_APPS=["django.contrib.contenttypes","core"]
MIDDLEWARE=["core.middleware.CorsMiddleware"]
DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":"/tmp/wamsfirewatch-gateway.sqlite3"}}
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
