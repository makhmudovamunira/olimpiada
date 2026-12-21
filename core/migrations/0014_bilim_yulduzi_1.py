"""«Bilim yulduzi – 1-test»: 2–4-sinflar × 4 fan = 12 ta pullik monitoring testini yaratadi va darhol ochadi.

Tugash: 2026-12-25 23:59 (Toshkent). Test allaqachon bor bo'lsa (nomi bo'yicha), qayta yaratilmaydi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations
from django.utils import timezone

from core.monitoring_savollari import FANLAR, SAVOLLAR, tayyor_savollar, test_nomi

DEADLINE = datetime(2026, 12, 25, 23, 59, tzinfo=ZoneInfo("Asia/Tashkent"))


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    for sinf in (2, 3, 4):
        for fan, (fan_nomi, narx) in FANLAR.items():
            if (fan, sinf) not in SAVOLLAR:  # keyin qo'shilgan fanlar (informatika) 1-testda yo'q
                continue
            nomi = test_nomi(fan, sinf)
            if Olympiad.objects.filter(nomi=nomi).exists():
                continue
            o = Olympiad.objects.create(
                nomi=nomi,
                tavsif=f"{fan_nomi} fanidan 1-yarim yillik bilimni tekshirish testi. "
                       "Test tugashi bilan o'rningizni bilib, sertifikat olasiz.",
                sinf=sinf, narx=narx, davomiyligi=45, monitoring=True, elon_qilingan=True,
                boshlanish=timezone.now(), deadline=DEADLINE,
            )
            Question.objects.bulk_create([
                Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                         variant_d=v[3], togri=togri, ball=ball)
                for i, (matn, v, togri, ball) in enumerate(tayyor_savollar(fan, sinf), 1)
            ])


def ochir(apps, schema_editor):
    nomlar = [test_nomi(fan, sinf) for fan, sinf in SAVOLLAR if sinf > 1]
    apps.get_model("core", "Olympiad").objects.filter(nomi__in=nomlar).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0013_monitoring")]
    operations = [migrations.RunPython(yarat, ochir)]
