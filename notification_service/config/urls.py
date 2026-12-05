"""Code map: Notification service: in-app notification records and email-only notification delivery. File: urls.py."""
from django.urls import path
from django.contrib import admin
from core import views
urlpatterns=[path("admin/",admin.site.urls),path("health",views.health)] + views.urlpatterns
