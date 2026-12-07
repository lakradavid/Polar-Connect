"""
PolarConnect – Production Settings for Vercel
Extends the base settings.py and overrides for production.
"""

from .settings import *   # noqa: F401, F403
import os
import dj_database_url

# ── Security ────────────────────────────────────────────────────────────────
SECRET_KEY = os.environ.get('SECRET_KEY', SECRET_KEY)   # noqa: F405 — override from env
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = [
    '.vercel.app',
    '.now.sh',
    'localhost',
    '127.0.0.1',
]

# Allow any custom domain set in ALLOWED_HOST env var
_extra_host = os.environ.get('ALLOWED_HOST', '')
if _extra_host:
    ALLOWED_HOSTS.append(_extra_host)

# ── Database ─────────────────────────────────────────────────────────────────
# Vercel provides DATABASE_URL automatically when you add a Postgres integration.
# Falls back to SQLite for local testing.
_db_url = os.environ.get('DATABASE_URL', '')
if _db_url:
    DATABASES = {
        'default': dj_database_url.config(
            default=_db_url,
            conn_max_age=600,
            conn_health_checks=True,
        )
    }

# ── Static files via WhiteNoise ───────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',   # <-- right after SecurityMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

STATIC_URL  = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'   # noqa: F405

# WhiteNoise: compress and cache-bust static files automatically
STATICFILES_STORAGE = (
    'whitenoise.storage.CompressedManifestStaticFilesStorage'
)

# ── Media files ───────────────────────────────────────────────────────────────
# Vercel has no persistent filesystem — media uploads won't persist between
# deployments.  For production use, plug in Cloudinary or AWS S3.
# For the SIH demo, media is served from the /media/ path as normal.
MEDIA_URL  = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'   # noqa: F405

# ── Security headers (safe to enable on HTTPS) ───────────────────────────────
SECURE_BROWSER_XSS_FILTER    = True
SECURE_CONTENT_TYPE_NOSNIFF  = True
X_FRAME_OPTIONS              = 'DENY'

# HTTPS-only settings — Vercel always serves HTTPS
SECURE_SSL_REDIRECT          = True
SESSION_COOKIE_SECURE        = True
CSRF_COOKIE_SECURE           = True
SECURE_HSTS_SECONDS          = 60          # start low; raise after confirming
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# ── CSRF trusted origins ──────────────────────────────────────────────────────
CSRF_TRUSTED_ORIGINS = [
    'https://*.vercel.app',
    'https://*.now.sh',
]
_origin = os.environ.get('ALLOWED_HOST', '')
if _origin:
    CSRF_TRUSTED_ORIGINS.append(f'https://{_origin}')

# ── Email ─────────────────────────────────────────────────────────────────────
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
