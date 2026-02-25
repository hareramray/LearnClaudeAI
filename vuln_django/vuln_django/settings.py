# ============================================================
# VULNERABLE SETTINGS - FOR EDUCATIONAL PURPOSES ONLY
# DO NOT USE IN PRODUCTION
# ============================================================

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# [VULN-01] Hardcoded weak SECRET_KEY — predictable, publicly known
SECRET_KEY = 'secret123'

# [VULN-02] DEBUG=True exposes full stack traces and settings to users
DEBUG = True

# [VULN-03] ALLOWED_HOSTS wildcard accepts requests from any host (Host header injection)
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.staticfiles',
    'django.contrib.sessions',
    'app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # [VULN-04] CsrfViewMiddleware removed — all state-changing requests are CSRF-vulnerable
    'django.middleware.common.CommonMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'vuln_django.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
            ],
        },
    },
]

WSGI_APPLICATION = 'vuln_django.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

SESSION_ENGINE = 'django.contrib.sessions.backends.file'

STATIC_URL = '/static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# [VULN-05] Sensitive credentials hardcoded directly in settings
EMAIL_HOST = 'smtp.example.com'
EMAIL_HOST_USER = 'admin@example.com'
EMAIL_HOST_PASSWORD = 'SuperSecretPassword123!'

# [VULN-06] Security headers disabled
SECURE_BROWSER_XSS_FILTER = False
SECURE_CONTENT_TYPE_NOSNIFF = False
X_FRAME_OPTIONS = 'ALLOWALL'
