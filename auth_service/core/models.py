"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: models.py."""
from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
# Class FireWatchUserManager: Ensures Django-created superusers receive the FireWatch administrator role.
class FireWatchUserManager(UserManager):
 # Function create_superuser: Create a privileged Django account and apply FireWatch administrator defaults.
 def create_superuser(self, username, email=None, password=None, **extra_fields):
  extra_fields.setdefault("role", "admin")
  extra_fields.setdefault("is_staff", True)
  extra_fields.setdefault("is_superuser", True)
  return super().create_superuser(username, email, password, **extra_fields)
# Class User: Custom FireWatch account model extending Django authentication.
class User(AbstractUser):
 objects=FireWatchUserManager()
 ROLE_CHOICES=[("user","User"),("officer","Authority Officer"),("admin","Administrator")]
 role=models.CharField(max_length=20,choices=ROLE_CHOICES,default="user")
 phone_number=models.CharField(max_length=32,blank=True)
 profile_photo_url=models.URLField(max_length=500,blank=True)
 preferred_latitude=models.FloatField(null=True,blank=True)
 preferred_longitude=models.FloatField(null=True,blank=True)
 alert_radius_km=models.FloatField(default=10)
 notify_nearby_fires=models.BooleanField(default=True)
 notify_report_updates=models.BooleanField(default=True)
 notify_authority_updates=models.BooleanField(default=True)
 alert_areas=models.JSONField(default=list,blank=True)
 is_active=models.BooleanField(default=True)
 suspended_until=models.DateTimeField(null=True,blank=True)
 suspension_reason=models.TextField(blank=True)

# Class RoleChangeLog: Audit record for changes to a user role.
class RoleChangeLog(models.Model):
 target_user_id=models.IntegerField()
 changed_by_username=models.CharField(max_length=150)
 old_role=models.CharField(max_length=20)
 new_role=models.CharField(max_length=20)
 reason=models.TextField(blank=True)
 created_at=models.DateTimeField(auto_now_add=True)
