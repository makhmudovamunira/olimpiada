"""Rus tili (1–4-sinf, 1- va 2-test) va informatika 1-testi (1–4-sinf): 12 ta monitoring testi, 10 000 so'mdan.

1-testlar: 2026-12-24 – 2026-12-31 23:59 (1 hafta). Rus tili 2-testi boshqa 2-testlar kabi 26–31-dekabr.
Test allaqachon bor bo'lsa (nomi bo'yicha), qayta yaratilmaydi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations

from core.monitoring_savollari import FANLAR, QOSHIMCHA, tayyor_savollar, test_nomi

TOSHKENT = ZoneInfo("Asia/Tashkent")
OCHILISH = {1: datetime(2026, 12, 24, 0, 0, tzinfo=TOSHKENT), 2: datetime(2026, 12, 26, 0, 0, tzinfo=TOSHKENT)}
DEADLINE = datetime(2026, 12, 31, 23, 59, tzinfo=TOSHKENT)


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    for test, savollar in QOSHIMCHA.items():
        for fan, sinf in savollar:
            nomi = test_nomi(fan, sinf, test)
            if Olympiad.objects.filter(nomi=nomi).exists():
                continue
            fan_nomi, narx = FANLAR[fan]
            o = Olympiad.objects.create(
                nomi=nomi, sinf=sinf, narx=narx, davomiyligi=45, monitoring=True, elon_qilingan=True,
                boshlanish=OCHILISH[test], deadline=DEADLINE,
                tavsif=f"{fan_nomi} fanidan 1-yarim yillik bilimni tekshirishning {test}-testi. "
                       "Test tugashi bilan o'rningizni bilib, sertifikat olasiz.",
            )
            Question.objects.bulk_create([
                Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                         variant_d=v[3], togri=togri, ball=ball)
                for i, (matn, v, togri, ball) in enumerate(tayyor_savollar(fan, sinf, test), 1)
            ])


def ochir(apps, schema_editor):
    nomlar = [test_nomi(fan, sinf, test) for test, savollar in QOSHIMCHA.items() for fan, sinf in savollar]
    apps.get_model("core", "Olympiad").objects.filter(nomi__in=nomlar).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0017_demo_informatika_slaydlar")]
    operations = [migrations.RunPython(yarat, ochir)]
