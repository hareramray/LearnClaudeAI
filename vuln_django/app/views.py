# ============================================================
# VULNERABLE VIEWS - FOR EDUCATIONAL PURPOSES ONLY
# Each vulnerability is labelled with [VULN-XX]
# ============================================================

import os
import pickle
import base64
import subprocess

from django.db import connection
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt

from .models import User, Post


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_session_user(request):
    uid = request.session.get('user_id')
    if uid:
        try:
            return User.objects.get(id=uid)
        except User.DoesNotExist:
            pass
    return None


# ---------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------

def index(request):
    posts = Post.objects.all().order_by('-created')
    user  = get_session_user(request)
    return render(request, 'app/index.html', {'posts': posts, 'user': user})


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

@csrf_exempt   # [VULN-04b] CSRF protection explicitly disabled on login
def login_view(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')

        # [VULN-08] SQL Injection — raw query with string interpolation
        # Payload example: username = ' OR '1'='1
        query = f"SELECT * FROM app_user WHERE username='{username}' AND password='{password}'"
        with connection.cursor() as cursor:
            cursor.execute(query)
            row = cursor.fetchone()

        if row:
            user_id = row[0]
            request.session['user_id'] = user_id
            return redirect('index')
        else:
            error = 'Invalid credentials'

    return render(request, 'app/login.html', {'error': error})


@csrf_exempt
def register_view(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')   # [VULN-07b] stored plaintext below
        email    = request.POST.get('email', '')

        if User.objects.filter(username=username).exists():
            error = 'Username taken'
        else:
            User.objects.create(username=username, password=password, email=email)
            return redirect('login')

    return render(request, 'app/register.html', {'error': error})


def logout_view(request):
    request.session.flush()
    return redirect('index')


# ---------------------------------------------------------------------------
# Profile  (IDOR)
# ---------------------------------------------------------------------------

def profile_view(request):
    # [VULN-09] Insecure Direct Object Reference — any user can view any profile
    # by supplying ?id=<any_user_id>; no ownership check performed
    uid  = request.GET.get('id')
    user = get_session_user(request)

    if uid:
        try:
            target = User.objects.get(id=uid)
        except User.DoesNotExist:
            raise Http404
    elif user:
        target = user
    else:
        return redirect('login')

    return render(request, 'app/profile.html', {'target': target, 'user': user})


# ---------------------------------------------------------------------------
# Search  (XSS + SQL Injection)
# ---------------------------------------------------------------------------

def search_view(request):
    results = []
    query   = request.GET.get('q', '')

    if query:
        # [VULN-10] SQL Injection via raw LIKE query
        sql = f"SELECT id, title, content FROM app_post WHERE title LIKE '%{query}%'"
        with connection.cursor() as cursor:
            cursor.execute(sql)
            results = cursor.fetchall()

    # [VULN-11] Reflected XSS — `query` echoed directly into template with |safe
    return render(request, 'app/search.html', {'query': query, 'results': results})


# ---------------------------------------------------------------------------
# File read  (Path Traversal)
# ---------------------------------------------------------------------------

def file_view(request):
    # [VULN-12] Path Traversal — filename comes directly from user input
    # Payload example: ?name=../../../../etc/passwd
    filename = request.GET.get('name', 'welcome.txt')
    base_dir = os.path.join(os.path.dirname(__file__), 'files')
    filepath  = os.path.join(base_dir, filename)   # no normalisation / containment

    try:
        with open(filepath, 'r') as f:
            content = f.read()
    except Exception as e:
        content = f'Error: {e}'   # [VULN-13] Verbose error leaks internal path

    return HttpResponse(f'<pre>{content}</pre>')


# ---------------------------------------------------------------------------
# Ping  (Command Injection)
# ---------------------------------------------------------------------------

@csrf_exempt
def ping_view(request):
    # [VULN-14] OS Command Injection — user-controlled input passed to shell
    # Payload example: host = "127.0.0.1; cat /etc/passwd"
    host   = request.GET.get('host', '127.0.0.1')
    result = ''
    try:
        result = subprocess.check_output(
            f'ping -c 1 {host}',   # shell=True below makes injection trivial
            shell=True,
            stderr=subprocess.STDOUT,
            timeout=5,
        ).decode()
    except Exception as e:
        result = str(e)

    return render(request, 'app/ping.html', {'host': host, 'result': result})


# ---------------------------------------------------------------------------
# Notes  (Insecure Deserialization)
# ---------------------------------------------------------------------------

@csrf_exempt
def save_note(request):
    """Serialise an arbitrary dict from POST data and store in session."""
    note = {'text': request.POST.get('text', ''), 'color': request.POST.get('color', 'yellow')}
    # [VULN-15] pickle used to serialise user-controlled data
    serialised = base64.b64encode(pickle.dumps(note)).decode()
    request.session['note'] = serialised
    return HttpResponse('Note saved. <a href="/note/load/">Load it</a>')


@csrf_exempt
def load_note(request):
    # [VULN-16] Deserialising untrusted pickle data from session/cookie
    # An attacker who can write to the session store can achieve RCE
    serialised = request.session.get('note', '')
    if serialised:
        note = pickle.loads(base64.b64decode(serialised))   # dangerous
        return HttpResponse(f'<pre>{note}</pre>')
    return HttpResponse('No note found.')


# ---------------------------------------------------------------------------
# Admin panel  (Broken Access Control)
# ---------------------------------------------------------------------------

def admin_panel(request):
    # [VULN-17] Broken Access Control — relies only on a client-supplied GET param,
    # no server-side role check against the authenticated session
    role = request.GET.get('role', 'user')
    if role != 'admin':
        return HttpResponse('Access denied', status=403)

    users = User.objects.all().values('id', 'username', 'email', 'password', 'is_admin')
    # [VULN-18] Sensitive data exposure — passwords (plaintext) returned to browser
    return render(request, 'app/admin.html', {'users': users})
