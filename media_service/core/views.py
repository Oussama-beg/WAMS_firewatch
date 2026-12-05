"""Code map: Media service: validates and stores uploaded report images and videos. File: views.py."""
import os,uuid
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse,FileResponse,Http404
from django.views.decorators.csrf import csrf_exempt
from django.urls import path
from .models import Media
# Function out: Serialize a Django model instance into the JSON shape expected by the API Gateway.
def out(x):return {"id":x.id,"report_id":x.report_id,"uploader_id":x.uploader_id,"original_name":x.original_name,"content_type":x.content_type,"size_bytes":x.size_bytes,"url":f"/media-files/{x.stored_name}","created_at":x.created_at.isoformat()}
# Function health: Return a small status response used by Docker health checks.
def health(r):return JsonResponse({"service":"django-media-service","status":"ok"})
@csrf_exempt
# Function media: Validate and store uploaded images/videos or list media metadata.
def media(r):
 if r.method=="POST":
  f=r.FILES.get("file");
  if not f:return JsonResponse({"detail":"file is required"},status=400)
  if f.size>100*1024*1024:return JsonResponse({"detail":"File exceeds 100 MB"},status=400)
  if not (f.content_type or "").startswith(("image/","video/")):return JsonResponse({"detail":"Only image and video files are supported"},status=400)
  try:report_id=int(r.POST["report_id"]);uploader_id=int(r.POST["uploader_id"])
  except (KeyError,TypeError,ValueError):return JsonResponse({"detail":"report_id and uploader_id are required"},status=400)
  name=f"{uuid.uuid4().hex}{Path(f.name).suffix.lower()}";Path(settings.MEDIA_ROOT).mkdir(parents=True,exist_ok=True);dest=Path(settings.MEDIA_ROOT)/name
  with dest.open("wb") as o:
   for chunk in f.chunks():o.write(chunk)
  x=Media.objects.create(report_id=report_id,uploader_id=uploader_id,original_name=f.name,stored_name=name,content_type=f.content_type,size_bytes=f.size);return JsonResponse(out(x),status=201)
 if r.method!="GET":return JsonResponse({"detail":"Method not allowed"},status=405)
 qs=Media.objects.all();rid=r.GET.get("report_id")
 if rid:qs=qs.filter(report_id=rid)
 return JsonResponse([out(x) for x in qs],safe=False)
# Function serve: Stream a stored media file to an authorized internal caller.
def serve(r,name):
 try:record=Media.objects.get(stored_name=name)
 except Media.DoesNotExist:raise Http404
 p=Path(settings.MEDIA_ROOT)/record.stored_name
 if not p.is_file():raise Http404
 return FileResponse(p.open("rb"),content_type=record.content_type or "application/octet-stream")
urlpatterns=[path("media",media),path("media-files/<str:name>",serve)]
