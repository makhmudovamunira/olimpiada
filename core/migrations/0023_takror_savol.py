"""14-test (4-sinf, tabiiy fan)dagi bitta savol 1-testdagini takrorlagan edi — yangisiga almashtiramiz."""
from django.db import migrations

ESKI = "Quyosh nuri Yerga taxminan qancha vaqtda yetib keladi?"
YANGI = "Yulduz bizdan 100 yorug'lik yili uzoqda. Bugun ko'rgan nurimiz undan qachon chiqqan?"
TOGRI, XATO = "100 yil oldin", ["bugun ertalab", "1 yil oldin", "100 yildan keyin"]


def almashtir(apps, schema_editor):
    Question = apps.get_model("core", "Question")
    # Javob berib bo'lingan savolga tegmaymiz — o'quvchining natijasi buzilmasin
    for s in Question.objects.filter(olympiad__paket__raqam=14, olympiad__paket__sinf=4, matn=ESKI, javoblar__isnull=True):
        xato = iter(XATO)
        for harf in "ABCD":
            setattr(s, f"variant_{harf.lower()}", TOGRI if harf == s.togri else next(xato))
        s.matn = YANGI
        s.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0022_fanlar_va_demo_fondi")]
    operations = [migrations.RunPython(almashtir, migrations.RunPython.noop)]
