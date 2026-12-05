"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: urls.py."""
from django.urls import path
from core import views
urlpatterns=views.urlpatterns
