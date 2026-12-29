#!/usr/bin/env bash
# Render har safar yangi kod kelganda shu faylni ishga tushiradi.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# Testlar bazasi: core/testlar_bazasi/ dagi yangi testlarni bazaga qo'shadi (borlariga tegmaydi)
python manage.py testlar_bazasi --kechikish 10

# Asosiy adminni yaratish yoki parolini yangilash (Render'dagi DJANGO_SUPERUSER_USERNAME / DJANGO_SUPERUSER_PASSWORD).
python manage.py asosiy_admin

# Telegram botni ulash (TELEGRAM_BOT_TOKEN bo'lsa)
python manage.py telegram_ulash
