"""Code map: Report service: fire reports, comments, voting, and report events. File: urls.py."""
from django.urls import path
from django.contrib import admin
from core import views
urlpatterns=[path("admin/",admin.site.urls),path("health",views.health)] + views.urlpatterns
