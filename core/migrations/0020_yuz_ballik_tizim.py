"""Monitoring testlari 100 ballik tizimga o'tadi: har savol 5 ball, ishlangan testlar natijasi ham qayta hisoblanadi
(sertifikatlar natijadan chiziladi — o'zi yangilanadi). Muddati o'tgan testlar 2026-12-28 23:59 gacha qayta ochiladi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations
from django.db.models import F

TOSHKENT = ZoneInfo("Asia/Tashkent")
CHEGARA = datetime(2026, 12, 27, 0, 0, tzinfo=TOSHKENT)  # shungacha yopilganlar — «muddati o'tgan»
YANGI_DEADLINE = datetime(2026, 12, 28, 23, 59, tzinfo=TOSHKENT)


def yuz_ballik(apps, schema_editor):
    Olympiad, Question, Attempt = (apps.get_model("core", m) for m in ("Olympiad", "Question", "Attempt"))
    Question.objects.filter(olympiad__monitoring=True).update(ball=5)
    testlar = Olympiad.objects.filter(monitoring=True)
    Attempt.objects.filter(olympiad__in=testlar, yakunlangan__isnull=False).update(ball=F("togri_soni") * 5)
    testlar.filter(deadline__lt=CHEGARA).update(deadline=YANGI_DEADLINE)


class Migration(migrations.Migration):
    dependencies = [("core", "0019_diplom_va_bildirishnoma")]
    operations = [migrations.RunPython(yuz_ballik, migrations.RunPython.noop)]
