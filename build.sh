#!/usr/bin/env bash
# Render har safar yangi kod kelganda shu faylni ishga tushiradi.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# Asosiy adminni yaratish yoki parolini yangilash (Render'dagi DJANGO_SUPERUSER_USERNAME / DJANGO_SUPERUSER_PASSWORD).
python manage.py asosiy_admin

# Telegram botni ulash (TELEGRAM_BOT_TOKEN bo'lsa)
python manage.py telegram_ulash
