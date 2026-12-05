"""Code map: Geolocation service: coordinates, distance calculations, saved alert areas, and nearby matching. File: urls.py."""
from django.urls import path
from django.contrib import admin
from core import views
urlpatterns=[path("admin/",admin.site.urls),path("health",views.health)] + views.urlpatterns
