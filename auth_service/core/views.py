"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: views.py."""
import os
import json
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework.authtoken.models import Token
from .models import User, RoleChangeLog
from django.urls import path

INTERNAL=os.getenv("INTERNAL_SERVICE_TOKEN","dev-internal-service-token")

# Function body: Parse the incoming JSON request body and return an empty object for invalid or empty input.
def body(req):
    try: return json.loads(req.body or "{}")
    except (ValueError, TypeError): return {}

# Function out: Serialize a Django model instance into the JSON shape expected by the API Gateway.
def out(u):
    return {
        "id":u.id,"username":u.username,"email":u.email,"first_name":u.first_name,"last_name":u.last_name,
        "role":"admin" if u.is_superuser else u.role,"phone_number":u.phone_number,"profile_photo_url":u.profile_photo_url,
        "is_active":u.is_active,"is_admin":u.role == "admin" or u.is_superuser,
        "is_authority":u.role in ("officer", "admin") or u.is_superuser,
        "suspended_until":u.suspended_until.isoformat() if u.suspended_until else None,
        "suspension_reason":u.suspension_reason,"date_joined":u.date_joined.isoformat() if u.date_joined else None,
        "preferred_latitude":u.preferred_latitude,"preferred_longitude":u.preferred_longitude,
        "alert_radius_km":u.alert_radius_km,"notify_nearby_fires":u.notify_nearby_fires,
        "notify_report_updates":u.notify_report_updates,"notify_authority_updates":u.notify_authority_updates,
        "alert_areas":u.alert_areas
    }

# Function get_user: Resolve the authenticated user from the supplied token header.
def get_user(req):
    h=req.headers.get("Authorization","").replace("Bearer ","").replace("Token ","").strip()
    try: return Token.objects.select_related("user").get(key=h).user
    except Exception: return None

# Function health: Return a small status response used by Docker health checks.
def health(req): return JsonResponse({"service":"django-auth-user-service","status":"ok"})

@csrf_exempt
# Function register: Validate registration details, create a normal user account, and issue an API token.
def register(req):
    if req.method!="POST": return JsonResponse({"detail":"Method not allowed"},status=405)
    d=body(req);username=d.get("username","").strip();email=d.get("email","").strip();password=d.get("password","")
    if not username or not password: return JsonResponse({"detail":"Username and password are required"},status=400)
    if User.objects.filter(username=username).exists(): return JsonResponse({"detail":"Username already exists"},status=400)
    if email and User.objects.filter(email=email).exists(): return JsonResponse({"detail":"Email already exists"},status=400)
    u=User.objects.create_user(username=username,email=email,password=password,role="user");t,_=Token.objects.get_or_create(user=u)
    return JsonResponse({**out(u),"token":t.key},status=201)

@csrf_exempt
# Function login: Authenticate credentials, enforce account suspension rules, and return an API token.
def login(req):
    if req.method!="POST": return JsonResponse({"detail":"Method not allowed"},status=405)
    d=body(req);u=authenticate(username=d.get("username",""),password=d.get("password",""))
    if not u: return JsonResponse({"detail":"Invalid username or password"},status=400)
    if not u.is_active: return JsonResponse({"detail":"This account is disabled"},status=403)
    if u.suspended_until:
        if u.suspended_until>timezone.now(): return JsonResponse({"detail":f"Account suspended until {u.suspended_until.isoformat()}"},status=403)
        u.suspended_until=None;u.suspension_reason="";u.save(update_fields=["suspended_until","suspension_reason"])
    t,_=Token.objects.get_or_create(user=u)
    return JsonResponse({"token":t.key,"user":out(u)})

# Function me: Return the currently authenticated account profile.
def me(req):
    u=get_user(req)
    if not u:return JsonResponse({"detail":"Invalid or missing token"},status=401)
    if not u.is_active:return JsonResponse({"detail":"This account is disabled"},status=403)
    if u.suspended_until and u.suspended_until>timezone.now():return JsonResponse({"detail":f"Account suspended until {u.suspended_until.isoformat()}"},status=403)
    return JsonResponse(out(u))

@csrf_exempt
# Function settings_view: Read or update the current user profile and notification/location preferences.
def settings_view(req):
    u=get_user(req)
    if not u:return JsonResponse({"detail":"Authentication required"},status=401)
    if req.method=="GET":return JsonResponse(out(u))
    if req.method not in ("PATCH","POST"):return JsonResponse({"detail":"Method not allowed"},status=405)
    d=body(req);allowed=["email","first_name","last_name","phone_number","profile_photo_url","preferred_latitude","preferred_longitude","alert_radius_km","notify_nearby_fires","notify_report_updates","notify_authority_updates","alert_areas"]
    for k,v in d.items():
        if k in allowed:setattr(u,k,v)
    u.save();return JsonResponse(out(u))

@csrf_exempt
# Function password: Verify the current password, set the new password, and rotate the API token.
def password(req):
    u=get_user(req);d=body(req)
    if not u:return JsonResponse({"detail":"Authentication required"},status=401)
    if not u.check_password(d.get("current_password","")):return JsonResponse({"detail":"Current password is incorrect"},status=400)
    u.set_password(d.get("new_password",""));u.save();Token.objects.filter(user=u).delete();t=Token.objects.create(user=u)
    return JsonResponse({"detail":"Password changed","token":t.key})

@csrf_exempt
# Function admin_users: List user accounts for an authenticated FireWatch administrator.
def admin_users(req):
    viewer=get_user(req)
    if not viewer or viewer.role not in ("officer", "admin") and not viewer.is_superuser:
        return JsonResponse({"detail":"Authority officer access required"},status=403)
    if req.method=="GET":return JsonResponse([out(u) for u in User.objects.all().order_by("-date_joined")],safe=False)
    return JsonResponse({"detail":"Method not allowed"},status=405)

@csrf_exempt
# Function admin_user_action: Forward an authorized suspend, ban, or restore action to Authentication.

@csrf_exempt
def admin_user_action(req, uid):
    admin = get_user(req)
    d = body(req)

    # Both authority officers and administrators can moderate accounts.
    if not admin or not (
        admin.role in ("officer", "admin") or admin.is_superuser
    ):
        return JsonResponse(
            {"detail": "Authority officer access required"},
            status=403
        )

    if req.method != "PATCH":
        return JsonResponse(
            {"detail": "Method not allowed"},
            status=405
        )

    try:
        u = User.objects.get(pk=uid)
    except User.DoesNotExist:
        return JsonResponse(
            {"detail": "User not found"},
            status=404
        )

    action = d.get("action")
    is_admin = admin.role == "admin" or admin.is_superuser

    # Only administrators can change roles.
    if action == "role" and not is_admin:
        return JsonResponse(
            {"detail": "Only administrators can change account roles"},
            status=403
        )

    # Officers cannot moderate administrator accounts.
    if not is_admin and (u.role == "admin" or u.is_superuser):
        return JsonResponse(
            {"detail": "Authority officers cannot moderate administrator accounts"},
            status=403
        )

    # Prevent self-moderation.
    if u.pk == admin.pk and action in ("ban", "suspend", "role"):
        return JsonResponse(
            {"detail": "You cannot moderate or change your own account"},
            status=400
        )

    moderation_note = str(d.get("reason", "")).strip()

    # Require a note for suspension and permanent bans.
    if action in ("suspend", "ban") and not moderation_note:
        return JsonResponse(
            {"detail": "Add a moderation note before suspending or banning this account"},
            status=400
        )

    if action == "role":
        new_role = str(d.get("role", "")).strip()
        valid_roles = {value for value, _label in User.ROLE_CHOICES}

        if new_role not in valid_roles:
            return JsonResponse(
                {"detail": "Role must be user, officer, or admin"},
                status=400
            )

        if u.is_superuser and new_role != "admin":
            return JsonResponse(
                {"detail": "A Django superuser must remain an administrator"},
                status=400
            )

        old_role = u.role
        u.role = new_role
        u.is_staff = new_role == "admin"
        u.is_superuser = new_role == "admin"
        u.save(update_fields=["role", "is_staff", "is_superuser"])

        if old_role != new_role:
            RoleChangeLog.objects.create(
                target_user_id=u.pk,
                changed_by_username=admin.get_username(),
                old_role=old_role,
                new_role=new_role,
                reason=moderation_note[:2000]
            )

        return JsonResponse(out(u))

    if action == "suspend":
        try:
            hours = max(1, min(int(d.get("hours", 24)), 8760))
        except (TypeError, ValueError):
            return JsonResponse(
                {"detail": "hours must be a positive number"},
                status=400
            )

        u.suspended_until = timezone.now() + timedelta(hours=hours)
        u.suspension_reason = moderation_note[:2000]

    elif action == "ban":
        u.is_active = False
        u.suspended_until = None
        u.suspension_reason = moderation_note[:2000]

    elif action == "unsuspend":
        u.is_active = True
        u.suspended_until = None
        u.suspension_reason = ""

    else:
        return JsonResponse(
            {"detail": "Unknown moderation action"},
            status=400
        )

    u.save()

    if action in ("suspend", "ban"):
        Token.objects.filter(user=u).delete()

    return JsonResponse(out(u))
  

# Function internal_users: Return active account data only to trusted internal services.
def internal_users(req):
    if req.headers.get("X-Internal-Token")!=INTERNAL:return JsonResponse({"detail":"Forbidden"},status=403)
    return JsonResponse([out(u) for u in User.objects.filter(is_active=True)],safe=False)

urlpatterns=[path("auth/register",register),path("auth/login",login),path("auth/me",me),path("auth/settings",settings_view),path("auth/password",password),path("internal/users",internal_users),path("internal/admin/users",admin_users),path("internal/admin/users/<int:uid>",admin_user_action)]
