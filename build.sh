#!/usr/bin/env bash
# Render har safar yangi kod kelganda shu faylni ishga tushiradi.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# Asosiy adminni yaratish (Render'da DJANGO_SUPERUSER_USERNAME va DJANGO_SUPERUSER_PASSWORD berilgan bo'lsa).
# Admin allaqachon mavjud bo'lsa, xato bermaydi.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --no-input \
    --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" 2>/dev/null || echo "Asosiy admin allaqachon mavjud."
fi
