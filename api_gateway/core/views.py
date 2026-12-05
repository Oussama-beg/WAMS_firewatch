"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: views.py."""
import os,json,math,requests
from django.http import JsonResponse,HttpResponse
from django.http.multipartparser import MultiPartParser
from django.views.decorators.csrf import csrf_exempt
from django.urls import path
AUTH=os.getenv('AUTH_SERVICE_URL','http://auth-service:8010'); REPORTS=os.getenv('REPORT_SERVICE_URL','http://report-service:8010'); GEO=os.getenv('GEO_SERVICE_URL','http://geolocation-service:8010'); MEDIA=os.getenv('MEDIA_SERVICE_URL','http://media-service:8010'); NOTIFY=os.getenv('NOTIFICATION_SERVICE_URL','http://notification-service:8010'); MEDIA_PUBLIC=os.getenv('MEDIA_PUBLIC_URL','http://localhost:8000'); INTERNAL_TOKEN=os.getenv('NOTIFICATION_SERVICE_TOKEN','dev-notification-token'); AUTH_INTERNAL_TOKEN=os.getenv('INTERNAL_SERVICE_TOKEN','dev-internal-service-token')
# Function call: Forward an HTTP request to a domain microservice and normalize downstream errors.
def call(base,method,path,**kwargs):
 headers=kwargs.pop('headers',{}) or {}
 headers.setdefault('X-Internal-Token',AUTH_INTERNAL_TOKEN)
 kwargs['headers']=headers
 try:r=requests.request(method,base+path,timeout=180,**kwargs)
 except requests.RequestException as e:raise RuntimeError(f'Microservice unavailable: {base}: {e}')
 if r.status_code>=400:
  try:detail=r.json().get('detail',r.text)
  except Exception:detail=r.text
  raise ApiError(r.status_code,detail)
 if r.status_code==204 or not r.content:return None
 try:return r.json()
 except ValueError:raise RuntimeError(f'Microservice returned invalid JSON: {base}{path}')
# Class ApiError: ApiError groups related data or behavior for this service.
class ApiError(Exception):
 # Function __init__: __init__ handles part of this module service workflow.
 def __init__(self,status,detail):self.status=status;self.detail=detail
# Function run: Dispatch an API Gateway request to the matching route handler.
def run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)

    except ApiError as e:
        return JsonResponse({'detail': e.detail}, status=e.status)

    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=502)

    except (ValueError, KeyError, TypeError) as e:
        return JsonResponse({'detail': str(e)}, status=400)

    except Exception:
        import traceback
        traceback.print_exc()
        return JsonResponse(
            {'detail': 'Internal server error. Check API Gateway logs.'},
            status=500
        )
# Function json_body: Safely decode a request body as JSON.
def json_body(req):
 try:return json.loads(req.body or b'{}')
 except:return {}
# Function token_from: Extract an authentication token from the Authorization header.
def token_from(req):
 h=req.headers.get('Authorization','')
 if not h:raise ApiError(401,'Sign in is required')
 return h.replace('Bearer ','').replace('Token ','').strip()
# Function current_user: Fetch the current account from the Authentication service.
def current_user(req):return call(AUTH,'GET','/auth/me',headers={'Authorization':'Bearer '+token_from(req)})
# Function health: Return a small status response used by Docker health checks.
def health(req):return JsonResponse({'service':'django-api-gateway','status':'ok'})

# Function media_file: Proxy a media file through the public API Gateway.
def media_file(req,name):
 try:
  response=requests.get(MEDIA+f'/media-files/{name}',headers={'X-Internal-Token':AUTH_INTERNAL_TOKEN},timeout=30,stream=True)
  if response.status_code==404:return HttpResponse(status=404)
  if response.status_code>=400:return JsonResponse({'detail':'Media service unavailable'},status=502)
  out=HttpResponse(response.content,content_type=response.headers.get('Content-Type','application/octet-stream'))
  out['Cache-Control']='public, max-age=3600'
  return out
 except requests.RequestException:return JsonResponse({'detail':'Media service unavailable'},status=502)


@csrf_exempt
# Function password: Verify the current password, set the new password, and rotate the API token.
def password(req):
 # Function action: action handles part of this module service workflow.
 def action():
  if req.method != 'POST':
   return JsonResponse({'detail':'Method not allowed'}, status=405)
  token = token_from(req)
  d = json_body(req)
  result = call(
   AUTH,
   'POST',
   '/auth/password',
   headers={'Authorization': 'Bearer ' + token},
   json={
    'current_password': d.get('current_password', ''),
    'new_password': d.get('new_password', '')
   }
  )
  return JsonResponse(result)
 return run(action)
@csrf_exempt
# Function register: Validate registration details, create a normal user account, and issue an API token.
def register(req):
 # Function action: action handles part of this module service workflow.
 def action():
  if req.method != 'POST': return JsonResponse({'detail':'Method not allowed'}, status=405)
  d=json_body(req)
  r=call(AUTH,'POST','/auth/register',json={'username':d.get('username',''),'email':d.get('email',''),'password':d.get('password','')})
  u={k:r[k] for k in ('id','username','email','role','is_admin') if k in r}
  u.update({'is_authority':u.get('role') in ('officer','admin'),'is_admin':u.get('role')=='admin','first_name':'','last_name':''})
  return JsonResponse({'token':r['token'],'user':u},status=201)
 return run(action)

@csrf_exempt
# Function login: Authenticate credentials, enforce account suspension rules, and return an API token.
def login(req):
 # Function action: action handles part of this module service workflow.
 def action():
  if req.method != 'POST': return JsonResponse({'detail':'Method not allowed'}, status=405)
  d=json_body(req)
  r=call(AUTH,'POST','/auth/login',json={'username':d.get('username',''),'password':d.get('password','')})
  u=r['user']
  u.update({'is_authority':u.get('role') in ('officer','admin'),'is_admin':u.get('is_admin') or u.get('role')=='admin','first_name':u.get('first_name',''),'last_name':u.get('last_name','')})
  return JsonResponse({'token':r['token'],'user':u})
 return run(action)


@csrf_exempt
# Upload a profile image to the Media service and save its public URL on the account.
def profile_photo(req):
 def action():
  if req.method != 'POST': raise ApiError(405, 'Method not allowed')
  user=current_user(req); uploaded=req.FILES.get('file')
  if not uploaded: raise ApiError(400, 'Choose an image file')
  if not (uploaded.content_type or '').startswith('image/'): raise ApiError(400, 'Only image files are supported')
  if uploaded.size > 10*1024*1024: raise ApiError(400, 'Profile images must be 10 MB or smaller')
  media=call(MEDIA,'POST','/media',data={'report_id':'0','uploader_id':str(user['id'])},files={'file':(uploaded.name,uploaded.read(),uploaded.content_type or 'application/octet-stream')})
  photo_url=MEDIA_PUBLIC+media.get('url','')
  profile=call(AUTH,'PATCH','/auth/settings',headers={'Authorization':req.headers.get('Authorization')},json={'profile_photo_url':photo_url})
  return JsonResponse({'profile_photo_url':profile.get('profile_photo_url','')},status=201)
 return run(action)

@csrf_exempt
# Function settings: Read or update the signed-in user profile through the Authentication service.
def settings(req):
 # Function action: action handles part of this module service workflow.
 def action():
  if req.method not in ('GET','PATCH','POST'):
   return JsonResponse({'detail':'Method not allowed'}, status=405)
  u=current_user(req)
  if req.method=='GET':
   s=call(AUTH,'GET','/auth/settings',headers={'Authorization':req.headers.get('Authorization')})
   s['is_authority']=s.get('role') in ('officer','admin')
   return JsonResponse(s)
  d=json_body(req)
  s=call(AUTH,'PATCH','/auth/settings',headers={'Authorization':req.headers.get('Authorization')},json={k:v for k,v in d.items() if k in ('email','first_name','last_name','phone_number','profile_photo_url','preferred_latitude','preferred_longitude','alert_radius_km','notify_nearby_fires','notify_report_updates','notify_authority_updates','alert_areas')})
  lat=s.get('preferred_latitude');lng=s.get('preferred_longitude')
  if lat is not None and lng is not None:
   call(GEO,'POST','/locations',json={'owner_id':u['id'],'label':'Alert area','latitude':float(lat),'longitude':float(lng)})
  s['is_authority']=s.get('role') in ('officer','admin')
  return JsonResponse(s)
 return run(action)

# Function user_profiles: Fetch account display information for report and comment authors.
def user_profiles(ids):
 try:
  users=call(AUTH,'GET','/internal/users',headers={'X-Internal-Token':AUTH_INTERNAL_TOKEN})
  return {int(u['id']):{'id':u['id'],'username':u.get('username') or f"User {u['id']}",'first_name':u.get('first_name',''),'last_name':u.get('last_name',''),'display_name':(f"{u.get('first_name','')} {u.get('last_name','')}".strip() or u.get('username') or f"User {u['id']}"),'profile_photo_url':u.get('profile_photo_url') or '', 'is_admin':bool(u.get('is_admin')), 'is_authority':u.get('role') in ('officer','admin')} for u in users if int(u['id']) in ids}
 except Exception:return {}
# Function enrich_report: Attach author display name, profile photo, and authority/admin indicators to a report.
def enrich_report(r,profiles):
 author=profiles.get(int(r.get('author_id') or 0),{})
 r['author']=r.get('author_id');r['author_username']=author.get('username',f"User {r.get('author_id')}");r['author_name']=author.get('display_name',r['author_username']);r['author_photo']=author.get('profile_photo_url','');r['author_is_admin']=bool(author.get('is_admin'));r['author_is_authority']=bool(author.get('is_authority'))
 return r
# Function reports_all: Collect reports and media, then enrich each report with author and discussion metadata.
def reports_all(viewer=None):
 rows=call(REPORTS,'GET','/reports');media=call(MEDIA,'GET','/media');ids={int(r.get('author_id') or 0) for r in rows};profiles=user_profiles(ids)
 for r in rows:
  enrich_report(r,profiles);r['media']=[{**m,'media_type':'video' if str(m.get('content_type','')).startswith('video/') else 'image','url':MEDIA_PUBLIC+m.get('url','')} for m in media if m.get('report_id')==r['id']];r.setdefault('severity','moderate');r.setdefault('tags',[]);r.setdefault('containment_progress',None)
  try:
   comments=call(REPORTS,'GET',f"/reports/{r['id']}/comments");r['comment_count']=len(comments);r['commenters']=[profiles.get(int(c.get('author') or 0),{}).get('username',f"User {c.get('author')}") for c in comments]
  except Exception:r['comment_count']=0;r['commenters']=[]
  r['upvotes']=r.get('upvotes',0);r['downvotes']=r.get('downvotes',0)
 if viewer:
  points=[]
  if viewer.get('preferred_latitude') is not None and viewer.get('preferred_longitude') is not None:points.append((float(viewer['preferred_latitude']),float(viewer['preferred_longitude'])))
  for area in viewer.get('alert_areas') or []:
   if isinstance(area,dict) and area.get('latitude') is not None and area.get('longitude') is not None:points.append((float(area['latitude']),float(area['longitude'])))
  if points:
   for r in rows:
    distances=[]
    if r.get('latitude') is not None and r.get('longitude') is not None:
     for lat,lng in points:
      a=math.radians(float(r['latitude'])-lat);b=math.radians(float(r['longitude'])-lng);h=math.sin(a/2)**2+math.cos(math.radians(lat))*math.cos(math.radians(float(r['latitude'])))*math.sin(b/2)**2;distances.append(6371*2*math.asin(math.sqrt(h)))
    r['distance_km']=round(min(distances),2) if distances else None
   rows.sort(key=lambda x:(x['distance_km'] is None,x['distance_km'] if x['distance_km'] is not None else 1e9,-int(x.get('upvotes',0))))
  else:rows.sort(key=lambda x:x.get('created_at') or '',reverse=True)
 else:rows.sort(key=lambda x:x.get('created_at') or '',reverse=True)
 return rows
# Function report_detail: Retrieve, update, or delete one report with author/authority permission checks.
def report_detail(rid):
 r=call(REPORTS,'GET',f'/reports/{rid}');media=call(MEDIA,'GET',f'/media?report_id={rid}');profiles=user_profiles({int(r.get('author_id') or 0)});enrich_report(r,profiles);r['media']=[{**m,'media_type':'video' if str(m.get('content_type','')).startswith('video/') else 'image','url':MEDIA_PUBLIC+m.get('url','')} for m in media];r.setdefault('severity','moderate');r.setdefault('tags',[]);r.setdefault('containment_progress',None);r.setdefault('estimated_area_hectares',None);r.setdefault('spread_direction','');r.setdefault('incident_reference','');r.setdefault('authority_update','');return r
@csrf_exempt
# Function reports: List reports or validate and create a new fire report.
def reports(req):
 if req.method=='GET':
  # Function list_action: list_action handles part of this module service workflow.
  def list_action():
   try:u=current_user(req)
   except Exception:u=None
   return JsonResponse(reports_all(u),safe=False)
  return run(list_action)
 # Function create: create handles part of this module service workflow.
 def create():
  u=current_user(req);is_form='multipart/form-data' in req.headers.get('content-type','')
  if is_form:
   d=req.POST;files=req.FILES.getlist('media_files');raw=d.get('report_area');area=json.loads(raw) if raw else None
  else:d=json_body(req);files=[];area=d.get('report_area')
  payload={'title':d.get('title') or 'Fire report','description':d.get('description') or '', 'category':d.get('category') or 'wildfire','location_text':d.get('location_text') or '', 'author_id':u['id'],'latitude':float(d['latitude']) if d.get('latitude') not in (None,'') else None,'longitude':float(d['longitude']) if d.get('longitude') not in (None,'') else None,'report_area':area}
  r=call(REPORTS,'POST','/reports',json=payload)
  for f in files:call(MEDIA,'POST','/media',data={'report_id':str(r['id']),'uploader_id':str(u['id'])},files={'file':(f.name,f.read(),f.content_type or 'application/octet-stream')})
  return JsonResponse(report_detail(r['id']),status=201)
 return run(create)
@csrf_exempt
# Function report_item: Proxy read/update/delete operations for an individual report.
def report_item(req,rid):
 # Function action: action handles part of this module service workflow.
 def action():
  u=current_user(req);old=call(REPORTS,'GET',f'/reports/{rid}')
  if req.method=='GET':return JsonResponse(report_detail(rid))
  if req.method=='DELETE':
   if old.get('author_id')!=u['id'] and u.get('role') not in ('officer','admin'):raise ApiError(403,'You cannot delete this report')
   call(REPORTS,'DELETE',f'/reports/{rid}',json={'actor_id':u['id'],'actor_role':u.get('role','user')});return HttpResponse(status=204)
  if 'multipart/form-data' in req.headers.get('content-type',''):
   # Django only populates request.POST/request.FILES automatically for POST.
   # PATCH multipart bodies must be parsed explicitly or edits silently arrive empty.
   parsed_data, parsed_files = MultiPartParser(
    req.META, req, req.upload_handlers
   ).parse()
   data={k:parsed_data.get(k) for k in (
    'title','description','category','location_text','latitude','longitude'
   ) if k in parsed_data}
   files=parsed_files.getlist('media_files')
   for coordinate in ('latitude','longitude'):
    if coordinate in data:
     data[coordinate]=None if str(data[coordinate]).strip()=='' else float(data[coordinate])
  else:
   data=json_body(req);files=[]
  if old.get('author_id')!=u['id'] and u.get('role') not in ('officer','admin'):raise ApiError(403,'You cannot edit this report')
  updated=call(REPORTS,'PATCH',f'/reports/{rid}',json={**{k:v for k,v in data.items() if k in ('title','description','category','location_text','latitude','longitude','status','is_official','severity','estimated_area_hectares','spread_direction','containment_progress','incident_reference','authority_update','tags','report_area')},'actor_id':u['id'],'actor_role':u.get('role','user')})
  for f in files:call(MEDIA,'POST','/media',data={'report_id':str(rid),'uploader_id':str(u['id'])},files={'file':(f.name,f.read(),f.content_type or 'application/octet-stream')})
  return JsonResponse(report_detail(rid))
 return run(action)
# Function history: Return reports submitted by the currently authenticated user.
def history(req):
 # Function action: action handles part of this module service workflow.
 def action():u=current_user(req);return JsonResponse([report_detail(r['id']) for r in call(REPORTS,'GET','/reports') if r.get('author_id')==u['id']],safe=False)
 return run(action)
# Function nearby: Retrieve reports that match the user configured alert areas and radius.
def nearby(req):
 # Function action: action handles part of this module service workflow.
 def action():
  u=current_user(req)
  matches=call(GEO,'GET',f"/internal/nearby-reports?user_id={u['id']}")
  rows=[]
  for item in matches:
   rid=item.get('report_id')
   if rid:
    rows.append({**report_detail(rid),'distance_km':item.get('distance_km'),'inside_alert_area':item.get('inside_alert_area',False)})
  return JsonResponse(rows,safe=False)
 return run(action)
# Function comments: List comments for a report or add a new discussion comment/authority note.
def comments(req,rid):
 if req.method=='GET':
  # Function list_comments: list_comments handles part of this module service workflow.
  def list_comments():
   rows=call(REPORTS,'GET',f'/reports/{rid}/comments');profiles=user_profiles({int(x.get('author') or 0) for x in rows})
   for x in rows:
    u=profiles.get(int(x.get('author') or 0),{});x['author_username']=u.get('username',f"User {x.get('author')}");x['author_name']=u.get('display_name',x['author_username']);x['author_photo']=u.get('profile_photo_url','')
   return JsonResponse(rows,safe=False)
  return run(list_comments)
 # Function action: action handles part of this module service workflow.
 def action():
  u=current_user(req);d=json_body(req);comment=call(REPORTS,'POST',f'/reports/{rid}/comments',json={'author_id':u['id'],'body':d.get('body','')})
  try:
   report=call(REPORTS,'GET',f'/reports/{rid}')
   if int(report.get('author_id') or 0)!=int(u['id']):
    call(NOTIFY,'POST','/internal/notifications',headers={'X-Internal-Token':INTERNAL_TOKEN},json={'recipient_id':report['author_id'],'report_id':rid,'message':f"{u.get('username','A FireWatch user')} commented on your report '{report['title']}'.",'notification_type':'report_comment'})
  except Exception:
   # A mail/notification outage must not discard a successfully saved comment.
   pass
  return JsonResponse(comment,status=201)
 return run(action)
# Function notifications: notifications handles part of this module service workflow.
def notifications(req):
 # Function action: action handles part of this module service workflow.
 def action():u=current_user(req);items=call(NOTIFY,'GET',f"/internal/notifications?recipient_id={u['id']}",headers={'X-Internal-Token':INTERNAL_TOKEN});return JsonResponse([{'id':x['id'],'recipient':x.get('recipient'),'report':x.get('report'),'message':x.get('message'),'notification_type':x.get('notification_type'),'is_read':x.get('is_read'),'created_at':x.get('created_at')} for x in items],safe=False)
 return run(action)
@csrf_exempt
# Function notification_item: Read, update, or delete one notification owned by the current user.
def notification_item(req,nid):
 # Function action: action handles part of this module service workflow.
 def action():u=current_user(req);d=json_body(req);return JsonResponse(call(NOTIFY,'PATCH',f'/internal/notifications/{nid}',headers={'X-Internal-Token':INTERNAL_TOKEN},json={'recipient_id':u['id'],'is_read':d.get('is_read',True)}))
 return run(action)
# Function authority_check: Verify that the current account has authority-officer permissions.
def authority_check(req):
 u=current_user(req)
 if u.get('role') not in ('officer','admin'):raise ApiError(403,'Authority access required')
 return u
# Function authority_dashboard: Build the authority overview and incident statistics.
def authority_dashboard(req):
 # Function action: action handles part of this module service workflow.
 def action():authority_check(req);rows=call(REPORTS,'GET','/reports');return JsonResponse({'total_reports':len(rows),'official_reports':sum(bool(x.get('is_official')) for x in rows),'under_review':sum(x.get('status') in ('reported','under_review') for x in rows),'resolved':sum(x.get('status')=='resolved' for x in rows)})
 return run(action)
# Function authority_reports: Retrieve the reports that authorities can monitor and manage.
def authority_reports(req):
 # Function action: action handles part of this module service workflow.
 def action():authority_check(req);return JsonResponse(reports_all(),safe=False)
 return run(action)
@csrf_exempt
# Function authority_update: Update report status, official designation, tags, and incident details.
def authority_update(req,rid):
 # Function action: action handles part of this module service workflow.
 def action():
  u=authority_check(req);d=json_body(req);updated=call(REPORTS,'PATCH',f'/reports/{rid}',json={**d,'actor_id':u['id'],'actor_role':u.get('role','user')})
  if int(updated.get('author_id') or 0)!=int(u['id']):call(NOTIFY,'POST','/internal/notifications',headers={'X-Internal-Token':INTERNAL_TOKEN},json={'recipient_id':updated['author_id'],'report_id':rid,'message':f"An authority edited your report '{updated['title']}'. Status: {updated['status']}.",'notification_type':'authority_update'})
  return JsonResponse(updated)
 return run(action)
@csrf_exempt
# Function authority_note: Add an authority note to a report discussion.
def authority_note(req,rid):
 # Function action: action handles part of this module service workflow.
 def action():
  u=authority_check(req);d=json_body(req);note=call(REPORTS,'POST',f'/reports/{rid}/comments',json={'author_id':u['id'],'body':d.get('body',''),'is_authority_note':True})
  report=call(REPORTS,'GET',f'/reports/{rid}')
  if int(report.get('author_id') or 0)!=int(u['id']):
   call(NOTIFY,'POST','/internal/notifications',headers={'X-Internal-Token':INTERNAL_TOKEN},json={'recipient_id':report['author_id'],'report_id':rid,'message':f"An authority added an update to your report '{report['title']}'.",'notification_type':'authority_update'})
  return JsonResponse(note,status=201)
 return run(action)

# Function admin_check: Verify administrator privileges before exposing account moderation tools.
def admin_check(req):
 u=current_user(req)
 if u.get('role')!='admin' and not u.get('is_admin'):raise ApiError(403,'Administrator access required')
 return u

# Function admin_users: List user accounts for an authenticated FireWatch administrator.
def admin_users(req):
 # Function action: action handles part of this module service workflow.
 def action():
  authority_check(req);rows=call(AUTH,'GET','/internal/admin/users',headers={'Authorization':req.headers.get('Authorization')});posts=call(REPORTS,'GET','/reports');history={}
  for post in posts:history.setdefault(int(post['author_id']),[]).append({'id':post['id'],'title':post['title'],'status':post.get('status','reported'),'created_at':post.get('created_at')})
  for x in rows:
   x['post_history']=history.get(int(x['id']),[]);x['post_count']=len(x['post_history'])
  return JsonResponse(rows,safe=False)
 return run(action)

@csrf_exempt
# Function admin_user_action: Forward an authorized suspend, ban, or restore action to Authentication.

def admin_user_action(req, uid):
    def action():
        # Both officers and administrators may access account moderation.
        u = authority_check(req)
        d = json_body(req)

        # Role changes remain administrator-only.
        if d.get("action") == "role" and u.get("role") != "admin":
            raise ApiError(
                403,
                "Only administrators can change account roles"
            )

        return JsonResponse(
            call(
                AUTH,
                "PATCH",
                f"/internal/admin/users/{uid}",
                headers={
                    "Authorization": req.headers.get("Authorization")
                },
                json=d
            )
        )

    return run(action)

@csrf_exempt
# Function vote: Forward a report upvote/downvote and return updated vote counts.
def vote(req,rid):
 # Function action: action handles part of this module service workflow.
 def action():
  u=current_user(req);d=json_body(req);return JsonResponse(call(REPORTS,'POST',f'/reports/{rid}/vote',json={'user_id':u['id'],'value':d.get('value')}))
 return run(action)


urlpatterns=[path('media-files/<str:name>',media_file),path('health',health),path('api/health',health),path('api/auth/register/',register),path('api/auth/login/',login),path('api/auth/settings/',settings),path('api/auth/profile-photo/',profile_photo),path('api/auth/password/',password),path('api/reports/',reports),path('api/reports/history/',history),path('api/reports/nearby/',nearby),path('api/reports/<int:rid>/',report_item),path('api/reports/<int:rid>/comments/',comments),path('api/notifications/',notifications),path('api/notifications/<int:nid>/',notification_item),path('api/authority/dashboard/',authority_dashboard),path('api/authority/reports/',authority_reports),path('api/authority/reports/<int:rid>/',authority_update),path('api/authority/reports/<int:rid>/notes/',authority_note),path('api/admin/users/',admin_users),path('api/admin/users/<int:uid>/',admin_user_action),path('api/reports/<int:rid>/vote/',vote)]
