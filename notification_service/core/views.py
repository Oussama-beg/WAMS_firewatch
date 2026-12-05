"""Code map: Notification service: in-app notification records and email-only notification delivery. File: views.py."""
import os,json,requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.urls import path
from django.core.mail import send_mail
from .models import Notification
INTERNAL=os.getenv("NOTIFICATION_SERVICE_TOKEN","dev-notification-token");AUTH=os.getenv("AUTH_SERVICE_URL","http://auth-service:8011");AUTH_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN","dev-internal-service-token")
# Function health: Return a small status response used by Docker health checks.
def health(r):return JsonResponse({"service":"django-notification-service","status":"ok"})
# Function out: Serialize a Django model instance into the JSON shape expected by the API Gateway.
def out(x):return {"id":x.id,"recipient":x.recipient_id,"report":x.report_id,"message":x.message,"notification_type":x.notification_type,"is_read":x.is_read,"created_at":x.created_at.isoformat()}
# Function internal: Authorize and handle requests sent by trusted internal microservices.
def internal(req):return req.headers.get("X-Internal-Token")==INTERNAL
# Function send_channels: Send eligible FireWatch events by email only.
def send_channels(n):
 try:
  users=requests.get(AUTH+"/internal/users",headers={"X-Internal-Token":AUTH_TOKEN},timeout=5).json();u=next((x for x in users if x["id"]==n.recipient_id),None)
 except Exception:
  u=None
 if not u or not u.get("email") or not os.getenv("EMAIL_HOST"):
  return
 kind=n.notification_type
 if kind=="nearby_fire" and not u.get("notify_nearby_fires"):
  return
 if kind in ("authority_update","official_update","incident_update") and not u.get("notify_authority_updates"):
  return
 if kind=="report_comment" and not u.get("notify_report_updates"):
  return
 # Only the three user-selected alert categories are sent by email.
 if kind not in ("nearby_fire","authority_update","official_update","incident_update","report_comment"):
  return
 try:
  send_mail("FireWatch notification",n.message,os.getenv("DEFAULT_FROM_EMAIL","FireWatch"),[u["email"]],fail_silently=False)
 except Exception:
  import logging
  logging.getLogger("firewatch.notifications").exception("Email delivery failed for notification %s",n.pk)
@csrf_exempt
# Function notifications: notifications handles part of this module service workflow.
def notifications(req):
 if not internal(req):return JsonResponse({"detail":"Forbidden"},status=403)
 if req.method=="POST":
  try:d=json.loads(req.body or b"{}")
  except (TypeError,ValueError):return JsonResponse({"detail":"Invalid JSON body"},status=400)
  if not d.get("recipient_id") or not str(d.get("message","")).strip():return JsonResponse({"detail":"recipient_id and message are required"},status=400)
  kind=d.get("notification_type","general")
  try:
   users=requests.get(AUTH+"/internal/users",headers={"X-Internal-Token":AUTH_TOKEN},timeout=5).json();recipient=next((x for x in users if int(x.get("id",-1))==int(d["recipient_id"])),None)
  except Exception:recipient=None
  if recipient:
   if kind=='nearby_fire' and not recipient.get('notify_nearby_fires'):return JsonResponse({"detail":"Nearby alerts are disabled for this user","skipped":True})
   if kind in ('authority_update','official_update','incident_update') and not recipient.get('notify_authority_updates'):return JsonResponse({"detail":"Authority updates are disabled for this user","skipped":True})
   if kind=='report_comment' and not recipient.get('notify_report_updates'):return JsonResponse({"detail":"Comment emails are disabled for this user","skipped":True})
  n=Notification.objects.create(recipient_id=int(d["recipient_id"]),report_id=d.get("report_id"),message=d["message"],notification_type=kind);send_channels(n);return JsonResponse(out(n),status=201)
 if req.method!="GET":return JsonResponse({"detail":"Method not allowed"},status=405)
 rid=req.GET.get("recipient_id")
 if not rid:return JsonResponse({"detail":"recipient_id is required"},status=400)
 return JsonResponse([out(x) for x in Notification.objects.filter(recipient_id=rid).order_by("-created_at")],safe=False)
@csrf_exempt
# Function notification_detail: Mark a notification as read or remove it for its owner.
def notification_detail(req,pk):
 if not internal(req):return JsonResponse({"detail":"Forbidden"},status=403)
 if req.method!="PATCH":return JsonResponse({"detail":"Method not allowed"},status=405)
 try:n=Notification.objects.get(pk=pk)
 except Notification.DoesNotExist:return JsonResponse({"detail":"Not found"},status=404)
 try:d=json.loads(req.body or b"{}")
 except (TypeError,ValueError):return JsonResponse({"detail":"Invalid JSON body"},status=400)
 if str(d.get("recipient_id"))!=str(n.recipient_id):return JsonResponse({"detail":"Forbidden"},status=403)
 n.is_read=bool(d.get("is_read",True));n.save();return JsonResponse(out(n))
urlpatterns=[path("internal/notifications",notifications),path("internal/notifications/<int:pk>",notification_detail)]
