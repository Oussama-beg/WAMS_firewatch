"""Code map: Geolocation service: coordinates, distance calculations, saved alert areas, and nearby matching. File: views.py."""
import os, math, json, requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.urls import path
from .models import Location

INTERNAL=os.getenv("INTERNAL_SERVICE_TOKEN","dev-internal-service-token")
AUTH=os.getenv("AUTH_SERVICE_URL","http://auth-service:8010")
REPORTS=os.getenv("REPORT_SERVICE_URL","http://report-service:8010")
# Function dist: Calculate straight-line geographic distance between two coordinate pairs.
def dist(a,b,c,d):
 r=6371; p1,p2=math.radians(a),math.radians(c); dp=math.radians(c-a); dl=math.radians(d-b); h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2; return 2*r*math.asin(math.sqrt(h))
# Function health: Return a small status response used by Docker health checks.
def health(r):return JsonResponse({"service":"django-geolocation-service","status":"ok"})
# Function out: Serialize a Django model instance into the JSON shape expected by the API Gateway.
def out(x):return {"id":x.id,"owner_id":x.owner_id,"label":x.label,"latitude":x.latitude,"longitude":x.longitude,"created_at":x.created_at.isoformat()}
# Function internal: Authorize and handle requests sent by trusted internal microservices.
def internal(req):return req.headers.get("X-Internal-Token")==INTERNAL
# Function point_in_ring: Check whether a coordinate lies inside a polygon ring.
def point_in_ring(point,ring):
 try:
  x,y=point;inside=False;j=len(ring)-1
  for i in range(len(ring)):
   xi,yi=ring[i][0],ring[i][1];xj,yj=ring[j][0],ring[j][1]
   if ((yi>y)!=(yj>y)) and x<(xj-xi)*(y-yi)/(yj-yi+1e-15)+xi:inside=not inside
   j=i
  return inside
 except (TypeError,ValueError,IndexError):return False
# Function area_centroid: Calculate a representative center point for an affected-area polygon.
def area_centroid(area):
 try:
  ring=area.get('coordinates') or area.get('geometry',{}).get('coordinates',[[]])[0]
  if ring and isinstance(ring[0][0],(list,tuple)):ring=ring[0]
  if len(ring)<3:return None
  return (sum(float(p[0]) for p in ring)/len(ring),sum(float(p[1]) for p in ring)/len(ring))
 except (TypeError,ValueError,IndexError):return None
# Function point_matches: Check whether a fire coordinate matches a saved alert point or area.
def point_matches(point,areas):
 for area in areas or []:
  try:
   if area.get('latitude') is not None and area.get('longitude') is not None:
    if dist(point[1],point[0],float(area['latitude']),float(area['longitude']))<=float(area.get('radius_km') or 5):return True
    continue
   ring=area.get('coordinates') or area.get('geometry',{}).get('coordinates',[[]])[0]
   if ring and isinstance(ring[0][0],(list,tuple)):ring=ring[0]
   if point_in_ring(point,ring):return True
  except (TypeError,ValueError,IndexError):pass
 return False
# Function get_profiles: Fetch the active user profiles needed to evaluate alert recipients.
def get_profiles():
 response=requests.get(AUTH+'/internal/users',headers={'X-Internal-Token':INTERNAL},timeout=10);response.raise_for_status();return response.json()
@csrf_exempt
# Function locations: Create, list, or remove saved geographic alert locations.
def locations(req):
 if not internal(req):return JsonResponse({'detail':'Forbidden'},status=403)
 if req.method=='POST':
  try:
   d=json.loads(req.body or b'{}');owner_id=int(d['owner_id']);lat=float(d['latitude']);lon=float(d['longitude'])
   if not -90<=lat<=90 or not -180<=lon<=180:raise ValueError
  except (ValueError,TypeError,KeyError,json.JSONDecodeError):return JsonResponse({'detail':'owner_id and valid latitude/longitude are required'},status=400)
  x=Location.objects.create(owner_id=owner_id,label=d.get('label',''),latitude=lat,longitude=lon);return JsonResponse(out(x),status=201)
 if req.method!='GET':return JsonResponse({'detail':'Method not allowed'},status=405)
 qs=Location.objects.all();owner=req.GET.get('owner_id')
 if owner:qs=qs.filter(owner_id=owner)
 return JsonResponse([out(x) for x in qs],safe=False)
# Function distance: Return the distance between two submitted geographic points.
def distance(req):
 if not internal(req):return JsonResponse({'detail':'Forbidden'},status=403)
 try:
  a,b,c,d=(float(req.GET[k]) for k in ('lat1','lon1','lat2','lon2'))
  if not (-90<=a<=90 and -180<=b<=180 and -90<=c<=90 and -180<=d<=180):raise ValueError
  return JsonResponse({'distance_km':round(dist(a,b,c,d),3)})
 except (KeyError,TypeError,ValueError):return JsonResponse({'detail':'Invalid coordinates'},status=400)
@csrf_exempt
# Function matching_users: Find active users whose configured alert areas match a fire report.
def matching_users(req):
 if not internal(req):return JsonResponse({'detail':'Forbidden'},status=403)
 if req.method!='POST':return JsonResponse({'detail':'Method not allowed'},status=405)
 try:
  d=json.loads(req.body or b'{}');lat=d.get('latitude');lon=d.get('longitude');area=d.get('report_area') or {};report_id=d.get('report_id');author_id=int(d.get('author_id') or 0)
  point=(float(lon),float(lat)) if lat is not None and lon is not None else area_centroid(area)
  if not point:return JsonResponse([],safe=False)
  profiles=get_profiles();matches=[]
  for u in profiles:
   uid=int(u['id'])
   if uid==author_id or not u.get('notify_nearby_fires'):continue
   areas=u.get('alert_areas') or [];inside=point_matches(point,areas);distance=None
   if not inside and u.get('preferred_latitude') is not None and u.get('preferred_longitude') is not None:
    distance=dist(float(u['preferred_latitude']),float(u['preferred_longitude']),point[1],point[0])
   radius=float(u.get('alert_radius_km') or 10)
   if inside or (distance is not None and distance<=radius):matches.append({'recipient_id':uid,'distance_km':round(distance,2) if distance is not None else None,'matched_by':'alert_area' if inside else 'preferred_location'})
  return JsonResponse(matches,safe=False)
 except requests.RequestException:return JsonResponse({'detail':'Authentication service unavailable'},status=502)
 except (ValueError,TypeError,KeyError,json.JSONDecodeError):return JsonResponse({'detail':'Invalid report location'},status=400)
@csrf_exempt
# Function nearby_reports: Return reports near the user's configured geographic locations.
def nearby_reports(req):
 if not internal(req):return JsonResponse({'detail':'Forbidden'},status=403)
 try:
  user_id=int(req.GET['user_id'])
  profiles=get_profiles(); user=next((u for u in profiles if int(u['id'])==user_id),None)
  if not user:return JsonResponse({'detail':'User not found'},status=404)
  response=requests.get(REPORTS+'/reports',headers={'X-Internal-Token':INTERNAL},timeout=15);response.raise_for_status();reports=response.json()
  result=[];areas=user.get('alert_areas') or [];radius=float(user.get('alert_radius_km') or 10)
  for report in reports:
   lat=report.get('latitude');lon=report.get('longitude');point=(float(lon),float(lat)) if lat is not None and lon is not None else area_centroid(report.get('report_area') or {})
   if not point:continue
   inside=point_matches(point,areas);distance=None
   if user.get('preferred_latitude') is not None and user.get('preferred_longitude') is not None:
    distance=dist(float(user['preferred_latitude']),float(user['preferred_longitude']),point[1],point[0])
   point_match=inside or (distance is not None and distance<=radius)
   if not point_match:
    for a in areas:
     if isinstance(a,dict) and a.get('latitude') is not None and a.get('longitude') is not None and dist(float(a['latitude']),float(a['longitude']),point[1],point[0])<=float(a.get('radius_km') or radius):point_match=True;break
   if point_match:result.append({'report_id':report['id'],'distance_km':round(distance,2) if distance is not None else None,'inside_alert_area':inside})
  return JsonResponse(result,safe=False)
 except requests.RequestException:return JsonResponse({'detail':'A dependent service is unavailable'},status=502)
 except (KeyError,ValueError,TypeError):return JsonResponse({'detail':'Invalid user id'},status=400)
urlpatterns=[path('locations',locations),path('distance',distance),path('internal/matching-users',matching_users),path('internal/nearby-reports',nearby_reports)]
