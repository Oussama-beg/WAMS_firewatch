"""Code map: Media service: validates and stores uploaded report images and videos. File: models.py."""
from django.db import models
# Class Media: Media groups related data or behavior for this service.
class Media(models.Model):
 report_id=models.IntegerField();uploader_id=models.IntegerField();original_name=models.CharField(max_length=255);stored_name=models.CharField(max_length=255,unique=True);content_type=models.CharField(max_length=120);size_bytes=models.BigIntegerField();created_at=models.DateTimeField(auto_now_add=True)
