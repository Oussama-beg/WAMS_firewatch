"""Code map: Report service: fire reports, comments, voting, and report events. File: models.py."""
from django.db import models

# Class Report: A submitted wildfire incident and its current authority/status information.
class Report(models.Model):
 title=models.CharField(max_length=200); description=models.TextField(blank=True); category=models.CharField(max_length=80,default="wildfire"); latitude=models.FloatField(null=True,blank=True); longitude=models.FloatField(null=True,blank=True); location_text=models.CharField(max_length=255,blank=True); author_id=models.IntegerField(); status=models.CharField(max_length=40,default="reported"); is_official=models.BooleanField(default=False); severity=models.CharField(max_length=30,default="moderate"); estimated_area_hectares=models.FloatField(null=True,blank=True); spread_direction=models.CharField(max_length=100,blank=True); containment_progress=models.FloatField(null=True,blank=True); incident_reference=models.CharField(max_length=100,blank=True); authority_update=models.TextField(blank=True); tags=models.JSONField(default=list,blank=True); report_area=models.JSONField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)
# Class Comment: A user discussion comment or authority note attached to a report.
class Comment(models.Model):
 report=models.ForeignKey(Report,on_delete=models.CASCADE,related_name="comments"); author_id=models.IntegerField(); body=models.TextField(); is_authority_note=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
# Class ReportVote: One upvote or downvote cast by a user on a report.
class ReportVote(models.Model):
 report=models.ForeignKey(Report,on_delete=models.CASCADE,related_name="votes"); user_id=models.IntegerField(); value=models.SmallIntegerField(choices=((1,"Upvote"),(-1,"Downvote"))); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
 # Class Meta: Meta groups related data or behavior for this service.
 class Meta: unique_together=("report","user_id")
