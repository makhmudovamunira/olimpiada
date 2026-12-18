"""Monitoring: hamma testlar 10 000 so'm; 1-sinf uchun 1-test (3 fan); hamma sinflar uchun 2-test.

1-test: darhol ochiladi, 2026-12-25 23:59 da yopiladi.
2-test: 2026-12-26 00:00 da ochiladi, 2026-12-31 23:59 da yopiladi (Toshkent vaqti).
Test allaqachon bor bo'lsa (nomi bo'yicha), qayta yaratilmaydi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations
from django.utils import timezone

from core.monitoring_savollari import FANLAR, TESTLAR, tayyor_savollar, test_nomi

TOSHKENT = ZoneInfo("Asia/Tashkent")
NARX = 10000
YANGI = [  # (test, sinflar, ochilish, deadline)
    (1, (1,), None, datetime(2026, 12, 25, 23, 59, tzinfo=TOSHKENT)),
    (2, (1, 2, 3, 4), datetime(2026, 12, 26, 0, 0, tzinfo=TOSHKENT), datetime(2026, 12, 31, 23, 59, tzinfo=TOSHKENT)),
]


def _testlar():
    for test, sinflar, ochilish, deadline in YANGI:
        for sinf in sinflar:
            for fan in FANLAR:
                if (fan, sinf) in TESTLAR[test]:
                    yield test, sinf, fan, ochilish, deadline


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    Olympiad.objects.filter(monitoring=True).update(narx=NARX)
    for test, sinf, fan, ochilish, deadline in _testlar():
        nomi = test_nomi(fan, sinf, test)
        if Olympiad.objects.filter(nomi=nomi).exists():
            continue
        fan_nomi = FANLAR[fan][0]
        tavsif = (f"{fan_nomi} fanidan 1-yarim yillik bilimni tekshirish testi. " if test == 1 else
                  f"{fan_nomi} fanidan 1-yarim yillik bilimni tekshirishning {test}-testi. ")
        o = Olympiad.objects.create(
            nomi=nomi, tavsif=tavsif + "Test tugashi bilan o'rningizni bilib, sertifikat olasiz.",
            sinf=sinf, narx=NARX, davomiyligi=45, monitoring=True, elon_qilingan=True,
            boshlanish=ochilish or timezone.now(), deadline=deadline,
        )
        Question.objects.bulk_create([
            Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                     variant_d=v[3], togri=togri, ball=ball)
            for i, (matn, v, togri, ball) in enumerate(tayyor_savollar(fan, sinf, test), 1)
        ])


def ochir(apps, schema_editor):
    nomlar = [test_nomi(fan, sinf, test) for test, sinf, fan, _, _ in _testlar()]
    apps.get_model("core", "Olympiad").objects.filter(nomi__in=nomlar).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0015_yosh_bilimdonlar_megm")]
    operations = [migrations.RunPython(yarat, ochir)]
