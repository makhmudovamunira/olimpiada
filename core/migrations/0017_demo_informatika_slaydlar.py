"""Har fandan bittadan demo test (eski umumiy «Demo test» o'rniga), 1–4-sinflar uchun informatika 2-testi
(26–31-dekabr, 10 000 so'm) va har fan/sinf uchun slaydlar (Materiallar → Taqdimotlar).

Allaqachon bor narsa (nomi bo'yicha) qayta yaratilmaydi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations
from django.utils import timezone

from core.demo_va_informatika import DEMOLAR
from core.monitoring_savollari import FANLAR, TESTLAR, demo_savollar, tayyor_savollar, test_nomi
from core.slaydlar import FAN_NOMI, SLAYDLAR, slayd_html

TOSHKENT = ZoneInfo("Asia/Tashkent")
OCHILISH = datetime(2026, 12, 26, 0, 0, tzinfo=TOSHKENT)
DEADLINE = datetime(2026, 12, 31, 23, 59, tzinfo=TOSHKENT)


def _savollar(Question, o, savollar):
    Question.objects.bulk_create([
        Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                 variant_d=v[3], togri=togri, ball=ball)
        for i, (matn, v, togri, ball) in enumerate(savollar, 1)
    ])


def _demo_nomi(fan):
    return f"Demo test: {FAN_NOMI[fan][0]}"


def _slayd_nomi(fan, sinf):
    return f"{FAN_NOMI[fan][0]}: {sinf}-sinf mavzulari"


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    Material = apps.get_model("core", "Material")

    # 1) Demo testlar
    Olympiad.objects.filter(is_demo=True, nomi="Demo test").delete()
    for fan in DEMOLAR:
        nomi = _demo_nomi(fan)
        if Olympiad.objects.filter(nomi=nomi).exists():
            continue
        o = Olympiad.objects.create(
            nomi=nomi, davomiyligi=15, is_demo=True, elon_qilingan=True,
            tavsif=f"{FAN_NOMI[fan][0]} fanidan bepul sinov testi: 10 ta savol. Xohlagancha qayta ishlash mumkin.",
        )
        _savollar(Question, o, demo_savollar(fan))

    # 2) Informatika 2-testi
    for sinf in (1, 2, 3, 4):
        nomi = test_nomi("informatika", sinf, 2)
        if ("informatika", sinf) not in TESTLAR[2] or Olympiad.objects.filter(nomi=nomi).exists():
            continue
        o = Olympiad.objects.create(
            nomi=nomi, sinf=sinf, narx=FANLAR["informatika"][1], davomiyligi=45, monitoring=True,
            elon_qilingan=True, boshlanish=OCHILISH, deadline=DEADLINE,
            tavsif="Informatika fanidan 1-yarim yillik bilimni tekshirishning 2-testi. "
                   "Test tugashi bilan o'rningizni bilib, sertifikat olasiz.",
        )
        _savollar(Question, o, tayyor_savollar("informatika", sinf, 2))

    # 3) Slaydlar
    for fan, sinf in SLAYDLAR:
        nomi = _slayd_nomi(fan, sinf)
        if Material.objects.filter(nomi=nomi).exists():
            continue
        Material.objects.create(
            tur="taqdimot", nomi=nomi, sinf=sinf, fan=FAN_NOMI[fan][0],
            tavsif=f"{sinf}-sinf {FAN_NOMI[fan][0].lower()} fanidan 1-yarim yillik asosiy mavzular — slaydlar.",
            matn=slayd_html(fan, sinf),
        )


def ochir(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Olympiad.objects.filter(nomi__in=[_demo_nomi(f) for f in DEMOLAR]).delete()
    Olympiad.objects.filter(nomi__in=[test_nomi("informatika", s, 2) for s in (1, 2, 3, 4)]).delete()
    apps.get_model("core", "Material").objects.filter(nomi__in=[_slayd_nomi(f, s) for f, s in SLAYDLAR]).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0016_ikkinchi_test")]
    operations = [migrations.RunPython(yarat, ochir)]
