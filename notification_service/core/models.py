"""Code map: Notification service: in-app notification records and email-only notification records. File: models.py."""
from django.db import models
# Class Notification: Notification groups related data or behavior for this service.
class Notification(models.Model):
 recipient_id=models.IntegerField();report_id=models.IntegerField(null=True,blank=True);message=models.TextField();notification_type=models.CharField(max_length=80,default="general");is_read=models.BooleanField(default=False);created_at=models.DateTimeField(auto_now_add=True)
