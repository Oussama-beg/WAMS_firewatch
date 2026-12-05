"""Code map: Geolocation service: coordinates, distance calculations, saved alert areas, and nearby matching. File: models.py."""
from django.db import models
# Class Location: Location groups related data or behavior for this service.
class Location(models.Model):
 owner_id=models.IntegerField();label=models.CharField(max_length=160,blank=True);latitude=models.FloatField();longitude=models.FloatField();created_at=models.DateTimeField(auto_now_add=True)
