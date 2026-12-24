"""Olimpiada platformasi sozlamalari.

Lokal kompyuterda SQLite ishlatiladi. Render'da DATABASE_URL (Neon) orqali PostgreSQL.
"""
import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Render o'zi RENDER=true o'zgaruvchisini qo'yadi — u yerda DEBUG avtomatik o'chadi.
NA_RENDER = "RENDER" in os.environ
DEBUG = os.environ.get("DEBUG", "0" if NA_RENDER else "1") == "1"

SECRET_KEY = os.environ.get("SECRET_KEY", "lokal-ishlab-chiqish-uchun-kalit-serverda-ishlatilmaydi")
if NA_RENDER and "SECRET_KEY" not in os.environ:
    raise RuntimeError("Render'da SECRET_KEY o'zgaruvchisi o'rnatilishi kerak")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
CSRF_TRUSTED_ORIGINS = []
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_HOST}")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context.aloqa",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        # Neon 5 daqiqa bo'sh tursa ulanishni uzadi — har so'rovda ulanish tirikligi tekshiriladi (aks holda 500 xato).
        conn_health_checks=True,
    )
}

AUTH_USER_MODEL = "core.User"

# Foydalanuvchi talabi: parol kamida 4 ta belgi (boshqa cheklov yo'q — kichik o'quvchilar uchun qulay).
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 4}},
]

LOGIN_URL = "kirish"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

LANGUAGE_CODE = "uz"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if NA_RENDER else "django.contrib.staticfiles.storage.StaticFilesStorage"
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# --- Qo'lda to'lov va Telegram bot ---
# O'quvchi pulni shu kartaga o'tkazadi (to'lov sahifasida ko'rsatiladi).
# Tushunmovchiliklar uchun telefon (saytda ko'rsatiladi)
ALOQA_TELEFON = os.environ.get("ALOQA_TELEFON", "+998 97 213 40 77")
TOLOV_KARTA = os.environ.get("TOLOV_KARTA", "5614 6889 8947 7012")
TOLOV_KARTA_EGASI = os.environ.get("TOLOV_KARTA_EGASI", "")
# @BotFather bergan token va cheklar keladigan chat ID (Render → Environment'da kiritiladi).
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ADMIN_CHAT_ID = os.environ.get("TELEGRAM_ADMIN_CHAT_ID", "")
