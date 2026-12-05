"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: urls.py."""
from django.urls import path
from django.contrib import admin
from core import views
urlpatterns=[path("admin/",admin.site.urls),path("health",views.health)] + views.urlpatterns
