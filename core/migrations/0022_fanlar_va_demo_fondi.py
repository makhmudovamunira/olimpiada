"""Eski testlarga fan belgilanadi; rus tili demosi va 1-sinf ona tili demo fondi qo'shiladi."""
import random

from django.db import migrations

from core.demo_fondi import ONA_TILI_1, RUS_DEMO

FANLAR = {"matematika": "Matematika", "ona_tili": "Ona tili", "rus": "Rus tili", "ingliz": "Ingliz tili",
          "tabiiy": "Tabiiy fan", "informatika": "Informatika"}


def _savollar(Question, o, savollar):
    r = random.Random(o.nomi)
    harflar = list("ABCD" * (len(savollar) // 4 + 1))[:len(savollar)]
    r.shuffle(harflar)
    qatorlar = []
    for i, ((matn, togri, *v), harf) in enumerate(zip(savollar, harflar), 1):
        r.shuffle(v)
        v.insert("ABCD".index(harf), togri)
        qatorlar.append(Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                                 variant_d=v[3], togri=harf, ball=1))
    Question.objects.bulk_create(qatorlar)


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    for kod, nom in FANLAR.items():
        Olympiad.objects.filter(monitoring=True, nomi__contains=f": {nom} (").update(fan=kod)
        Olympiad.objects.filter(is_demo=True, nomi=f"Demo test: {nom}").update(fan=kod)
    if not Olympiad.objects.filter(nomi="Demo test: Rus tili").exists():
        o = Olympiad.objects.create(nomi="Demo test: Rus tili", fan="rus", davomiyligi=15, is_demo=True, elon_qilingan=True)
        _savollar(Question, o, RUS_DEMO)
    nomi = "Demo fondi: Ona tili (1-sinf)"  # e'lon qilinmagan — saytda ko'rinmaydi, faqat demoga savol beradi
    if not Olympiad.objects.filter(nomi=nomi).exists():
        o = Olympiad.objects.create(nomi=nomi, fan="ona_tili", sinf=1, davomiyligi=15, is_demo=True, elon_qilingan=False)
        _savollar(Question, o, ONA_TILI_1)
    for kod, nom in FANLAR.items():
        Olympiad.objects.filter(is_demo=True, elon_qilingan=True, fan=kod).update(
            tavsif=f"{nom} fanidan bepul sinov testi. Har safar savollar fondidan yangi 10 ta savol chiqadi — "
                   "xohlagancha qayta ishlash mumkin.")


class Migration(migrations.Migration):
    dependencies = [("core", "0021_testlar_bazasi")]
    operations = [migrations.RunPython(yarat, migrations.RunPython.noop)]
