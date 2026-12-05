"""Code map: Media service: validates and stores uploaded report images and videos. File: urls.py."""
from django.urls import path
from django.contrib import admin
from core import views
urlpatterns=[path("admin/",admin.site.urls),path("health",views.health)] + views.urlpatterns
