import json, requests
from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods


def api(request, path, method='GET', data=None, files=None, auth=True):
    headers = {}
    token = request.session.get('token')
    if auth and token:
        headers['Authorization'] = f'Token {token}'
    try:
        response = requests.request(method, settings.API_BASE + path, json=data if files is None else None,
                                    data=data if files is not None else None, files=files, headers=headers, timeout=40)
        try: payload = response.json()
        except ValueError: payload = {'detail': response.text[:500]}
        if response.status_code >= 400:
            return None, payload.get('detail', 'The request failed.'), response.status_code
        return payload, None, response.status_code
    except requests.RequestException as exc:
        return None, f'Cannot reach WAMS API Gateway: {exc}', 502


def current_user(request):
    if not request.session.get('token'):
        return None
    user, error, _ = api(request, '/auth/settings/')
    if error:
        request.session.flush()
        return None
    request.session['user'] = user
    return user


def page(request, template, context=None):
    user = current_user(request)
    data = {'user': user, **(context or {})}
    return render(request, template, data)


def welcome(request):
    return page(request, 'core/welcome.html')


def home(request):
    reports, error, _ = api(request, '/reports/', auth=False)
    return page(request, 'core/home.html', {'reports': reports or [], 'error': error})


@require_http_methods(['GET','POST'])
def auth_page(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'login')
        payload = {'username': request.POST.get('username',''), 'password': request.POST.get('password','')}
        if action == 'register':
            payload['email'] = request.POST.get('email','')
            result, error, _ = api(request, '/auth/register/', 'POST', payload, auth=False)
        else:
            result, error, _ = api(request, '/auth/login/', 'POST', payload, auth=False)
        if error:
            return page(request, 'core/auth.html', {'error': error, 'mode': action})
        request.session['token'] = result['token']
        request.session['user'] = result.get('user', {})
        messages.success(request, 'Welcome to FireWatch.')
        return redirect('home')
    return page(request, 'core/auth.html', {'mode': request.GET.get('mode', 'login')})


def logout_view(request):
    request.session.flush()
    return redirect('welcome')


@require_http_methods(['GET','POST'])
def submit_report(request):
    user = current_user(request)
    if not user: return redirect('auth')
    if request.method == 'POST':
        data = {k: request.POST.get(k,'') for k in ['title','description','category','location_text','latitude','longitude']}
        raw_area = request.POST.get('report_area', '').strip()
        try: data['report_area'] = json.loads(raw_area) if raw_area else None
        except json.JSONDecodeError: data['report_area'] = None
        if data['latitude'] == '': data['latitude'] = None
        if data['longitude'] == '': data['longitude'] = None
        files = [('media_files', (f.name, f.read(), f.content_type or 'application/octet-stream')) for f in request.FILES.getlist('media_files')]
        if files and data.get('report_area') is not None: data['report_area'] = json.dumps(data['report_area'])
        # API Gateway supports multipart uploads; send form fields and optional media together.
        result, error, _ = api(request, '/reports/', 'POST', data, files=files or None)
        if error: return page(request, 'core/report_form.html', {'error': error, 'form': request.POST, 'report_area_json': json.dumps(data.get('report_area') or {}) if data.get('report_area') else ''})
        return redirect('report_detail', rid=result['id'])
    return page(request, 'core/report_form.html')


def report_detail(request, rid):
    if not request.session.get('token'):
        return redirect('auth')
    report, error, _ = api(request, f'/reports/{rid}/')
    if error: return page(request, 'core/error.html', {'error': error})
    comments, comment_error, _ = api(request, f'/reports/{rid}/comments/', auth=False)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'comment':
            _, err, _ = api(request, f'/reports/{rid}/comments/', 'POST', {'body':request.POST.get('body','')})
        elif action == 'vote':
            _, err, _ = api(request, f'/reports/{rid}/vote/', 'POST', {'value':int(request.POST.get('value','1'))})
        elif action == 'delete':
            _, err, _ = api(request, f'/reports/{rid}/', 'DELETE')
            if not err: return redirect('home')
        else: err = None
        if err: messages.error(request, str(err))
        return redirect('report_detail', rid=rid)
    user = current_user(request)
    return page(request, 'core/report_detail.html', {'report':report, 'comments':comments or [], 'error':error or comment_error,
        'can_edit': bool(user and (user.get('id') == report.get('author') or user.get('role') in ['officer','admin']))})


@require_http_methods(['GET','POST'])
def edit_report(request, rid):
    user = current_user(request)
    if not user: return redirect('auth')
    report, error, _ = api(request, f'/reports/{rid}/')
    if error: return page(request, 'core/error.html', {'error':error})
    if request.method == 'POST':
        fields = ['title','description','category','location_text','latitude','longitude']
        data = {k:request.POST.get(k,'') for k in fields}
        for k in ['latitude','longitude']:
            if data[k] == '': data[k] = None
            elif data[k] is not None: data[k] = float(data[k])
        raw_area = request.POST.get('report_area', '').strip()
        try: data['report_area'] = json.loads(raw_area) if raw_area else report.get('report_area')
        except json.JSONDecodeError: data['report_area'] = report.get('report_area')
        _, error, _ = api(request, f'/reports/{rid}/', 'PATCH', data)
        if error: return page(request, 'core/report_form.html', {'error':error,'form':request.POST,'report':report, 'report_area_json':request.POST.get('report_area','')})
        return redirect('report_detail', rid=rid)
    return page(request, 'core/report_form.html', {'report':report,'form':report, 'report_area_json':json.dumps(report.get('report_area') or {}) if report.get('report_area') else ''})


def history(request):
    rows, error, _ = api(request, '/reports/history/')
    return page(request, 'core/home.html', {'reports':rows or [],'error':error,'heading':'My report history'})


def map_page(request):
    rows, error, _ = api(request, '/reports/', auth=False)
    return page(request, 'core/map.html', {'reports':rows or [],'error':error, 'settings': (request.session.get('user') or {})})


def nearby(request):
    rows, error, _ = api(request, '/reports/nearby/')
    return page(request, 'core/home.html', {'reports':rows or [],'error':error,'heading':'Nearby incidents'})


def notifications(request):
    rows, error, _ = api(request, '/notifications/')
    return page(request, 'core/notifications.html', {'items':rows or [],'error':error})


@require_http_methods(['POST'])
def mark_notification(request, nid):
    api(request, f'/notifications/{nid}/', 'PATCH', {'is_read':True})
    return redirect('notifications')


@require_http_methods(['GET','POST'])
def settings_page(request):
    user = current_user(request)
    if not user: return redirect('auth')
    if request.method == 'POST':
        if request.FILES.get('profile_photo'):
            f = request.FILES['profile_photo']
            result, error, _ = api(request, '/auth/profile-photo/', 'POST', files={'file':(f.name,f.read(),f.content_type or 'application/octet-stream')})
        else:
            data = {k:request.POST.get(k) for k in ['email','first_name','last_name','phone_number','preferred_latitude','preferred_longitude','alert_radius_km']}
            try: data['alert_areas'] = json.loads(request.POST.get('alert_areas', '[]') or '[]')
            except json.JSONDecodeError: data['alert_areas'] = user.get('alert_areas', [])
            for key in ['preferred_latitude','preferred_longitude']:
                if data[key] == '': data[key] = None
                elif data[key] is not None: data[key] = float(data[key])
            data.update({k:(request.POST.get(k) == 'on') for k in ['notify_nearby_fires','notify_report_updates','notify_authority_updates']})
            result, error, _ = api(request, '/auth/settings/', 'PATCH', data)
        if error: messages.error(request, str(error))
        else: messages.success(request, 'Settings saved.')
        return redirect('settings')
    return page(request, 'core/settings.html', {'settings':user, 'alert_areas_json':json.dumps(user.get('alert_areas') or [])})


def authority(request):
    user = current_user(request)
    if not user: return redirect('auth')
    if user.get('role') not in ['officer','admin']: return page(request,'core/error.html',{'error':'Authority access required.'})
    stats, error, _ = api(request, '/authority/dashboard/')
    reports, err2, _ = api(request, '/authority/reports/')
    return page(request, 'core/authority.html', {'stats':stats or {},'reports':reports or [],'error':error or err2})


@require_http_methods(['GET','POST'])
def authority_report(request, rid):
    user = current_user(request)
    if not user: return redirect('auth')
    report, error, _ = api(request, f'/reports/{rid}/')
    if request.method == 'POST':
        data = {k:request.POST.get(k) for k in ['status','authority_update','severity','incident_reference']}
        data['is_official'] = request.POST.get('is_official') == 'on'
        _, error, _ = api(request, f'/authority/reports/{rid}/', 'PATCH', data)
        if error: messages.error(request, str(error))
        else: messages.success(request, 'Official report status updated.')
        return redirect('authority')
    return page(request, 'core/authority_edit.html', {'report':report,'error':error})


def accounts(request):
    user = current_user(request)
    if not user: return redirect('auth')
    if user.get('role') not in ['officer','admin']: return page(request,'core/error.html',{'error':'Authority access required.'})
    users, error, _ = api(request, '/admin/users/')
    if request.method == 'POST':
        uid = request.POST.get('user_id')
        data = {'action':request.POST.get('action'), 'reason':request.POST.get('reason','')}
        if data['action'] == 'role': data['role'] = request.POST.get('role')
        if data['action'] == 'suspend': data['hours'] = request.POST.get('hours','24')
        _, error, _ = api(request, f'/admin/users/{uid}/', 'PATCH', data)
        return redirect('accounts') if not error else page(request,'core/accounts.html',{'users':users or [],'error':error})
    return page(request, 'core/accounts.html', {'users':users or [],'error':error})


def help_page(request):
    return page(request, 'core/help.html')
