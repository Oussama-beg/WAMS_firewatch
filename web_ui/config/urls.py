from django.urls import path
from core import views
urlpatterns = [
 path('', views.welcome, name='welcome'), path('welcome/', views.welcome), path('home/', views.home, name='home'),
 path('auth/', views.auth_page, name='auth'), path('logout/', views.logout_view, name='logout'),
 path('report/submit/', views.submit_report, name='submit_report'), path('reports/<int:rid>/', views.report_detail, name='report_detail'),
 path('reports/<int:rid>/edit/', views.edit_report, name='edit_report'), path('reports/history/', views.history, name='history'),
 path('map/', views.map_page, name='map'), path('nearby/', views.nearby, name='nearby'), path('notifications/', views.notifications, name='notifications'),
 path('notifications/<int:nid>/read/', views.mark_notification, name='mark_notification'), path('profile/settings/', views.settings_page, name='settings'),
 path('authority/', views.authority, name='authority'), path('authority/dashboard/', views.authority), path('authority/reports/', views.authority), path('admin/dashboard/', views.accounts), path('authority/reports/<int:rid>/', views.authority_report, name='authority_report'),
 path('authority/accounts/', views.accounts, name='accounts'), path('help/', views.help_page, name='help'),
]
