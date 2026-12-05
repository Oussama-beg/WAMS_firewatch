"""Code map: Report service: fire reports, comments, voting, and report events. File: views.py."""
import json
from django.db import transaction
from .events import publish_report_created
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.urls import path
from .models import Report,Comment,ReportVote
# Function data: Decode a JSON request body for report-service endpoints.
def data(r):
 try:return json.loads(r.body or "{}")
 except:return {}
# Function ro: Serialize a report and include its current vote totals.
def ro(x):return {"id":x.id,"title":x.title,"description":x.description,"category":x.category,"latitude":x.latitude,"longitude":x.longitude,"location_text":x.location_text,"author_id":x.author_id,"status":x.status,"is_official":x.is_official,"severity":x.severity,"estimated_area_hectares":x.estimated_area_hectares,"spread_direction":x.spread_direction,"containment_progress":x.containment_progress,"incident_reference":x.incident_reference,"authority_update":x.authority_update,"tags":x.tags or [],"report_area":x.report_area,"created_at":x.created_at.isoformat() if x.created_at else None,"upvotes":ReportVote.objects.filter(report=x,value=1).count(),"downvotes":ReportVote.objects.filter(report=x,value=-1).count()}
# Function co: Serialize a report comment or authority note.
def co(x):return {"id":x.id,"report":x.report_id,"author":x.author_id,"author_username":f"User {x.author_id}","body":x.body,"is_authority_note":x.is_authority_note,"created_at":x.created_at.isoformat()}
# Function health: Return a small status response used by Docker health checks.
def health(r):return JsonResponse({"service":"django-report-service","status":"ok"})
@csrf_exempt
# Function reports: List reports or validate and create a new fire report.
def reports(r):
 if r.method=="GET":return JsonResponse([ro(x) for x in Report.objects.all().order_by("-created_at")],safe=False)
 if r.method=="POST":
  d=data(r)
  if not d.get("title") or not d.get("author_id"):
   return JsonResponse({"detail":"title and author_id are required"},status=400)
  allowed={k:d[k] for k in ["title","description","category","latitude","longitude","location_text","author_id","report_area"] if k in d}
  try:
   if allowed.get("latitude") is not None and not -90 <= float(allowed["latitude"]) <= 90: raise ValueError
   if allowed.get("longitude") is not None and not -180 <= float(allowed["longitude"]) <= 180: raise ValueError
   allowed["author_id"]=int(allowed["author_id"])
  except (TypeError,ValueError):
   return JsonResponse({"detail":"Invalid author_id or coordinates"},status=400)
  x=Report.objects.create(**allowed); payload=ro(x); transaction.on_commit(lambda: publish_report_created(payload)); return JsonResponse(payload,status=201)
 return JsonResponse({"detail":"Method not allowed"},status=405)
@csrf_exempt
# Function report_detail: Retrieve, update, or delete one report with author/authority permission checks.
def report_detail(r,pk):
 try:x=Report.objects.get(pk=pk)
 except Report.DoesNotExist:return JsonResponse({"detail":"Report not found"},status=404)
 if r.method=="GET":return JsonResponse(ro(x))
 if r.method=="PATCH":
  d=data(r);actor=int(d.get("actor_id") or 0);role=d.get("actor_role") or "user"
  if actor!=x.author_id and role not in ("officer","admin"):
   return JsonResponse({"detail":"You cannot edit this report"},status=403)
  allowed=["title","description","category","latitude","longitude","location_text","status","is_official","severity","estimated_area_hectares","spread_direction","containment_progress","incident_reference","authority_update","tags","report_area"]
  for k,v in d.items():
   if k in allowed:setattr(x,k,v)
  try:
   if x.latitude is not None and not -90<=float(x.latitude)<=90:raise ValueError
   if x.longitude is not None and not -180<=float(x.longitude)<=180:raise ValueError
  except (TypeError,ValueError):return JsonResponse({"detail":"Invalid report coordinates"},status=400)
  x.save();return JsonResponse(ro(x))
 if r.method=="DELETE":
  d=data(r);actor=int(d.get("actor_id") or 0);role=d.get("actor_role") or "user"
  if actor!=x.author_id and role not in ("officer","admin"):
   return JsonResponse({"detail":"You cannot delete this report"},status=403)
  x.delete();return JsonResponse({},status=204)
 return JsonResponse({"detail":"Method not allowed"},status=405)
@csrf_exempt
# Function comments: List comments for a report or add a new discussion comment/authority note.
def comments(r,pk):
 if r.method=="GET":return JsonResponse([co(x) for x in Comment.objects.filter(report_id=pk).order_by("created_at")],safe=False)
 if r.method!="POST":return JsonResponse({"detail":"Method not allowed"},status=405)
 d=data(r)
 if not d.get("author_id") or not str(d.get("body","")).strip():return JsonResponse({"detail":"author_id and body are required"},status=400)
 try:Report.objects.get(pk=pk)
 except Report.DoesNotExist:return JsonResponse({"detail":"Report not found"},status=404)
 x=Comment.objects.create(report_id=pk,author_id=int(d["author_id"]),body=d["body"],is_authority_note=bool(d.get("is_authority_note",False)));return JsonResponse(co(x),status=201)

@csrf_exempt
# Function vote_report: Create or update a user upvote/downvote and return the refreshed totals.
def vote_report(r,pk):
 if r.method!="POST":return JsonResponse({"detail":"Method not allowed"},status=405)
 d=data(r)
 try:uid=int(d.get("user_id"));value=int(d.get("value"))
 except (TypeError,ValueError):return JsonResponse({"detail":"user_id and vote value are required"},status=400)
 if value not in (-1,1):return JsonResponse({"detail":"value must be 1 or -1"},status=400)
 try:report=Report.objects.get(pk=pk)
 except Report.DoesNotExist:return JsonResponse({"detail":"Report not found"},status=404)
 vote,_=ReportVote.objects.update_or_create(report=report,user_id=uid,defaults={"value":value})
 return JsonResponse({"report_id":pk,"user_vote":vote.value,"upvotes":ReportVote.objects.filter(report=report,value=1).count(),"downvotes":ReportVote.objects.filter(report=report,value=-1).count()})

urlpatterns=[path("reports",reports),path("reports/<int:pk>",report_detail),path("reports/<int:pk>/comments",comments),path("reports/<int:pk>/vote",vote_report)]
