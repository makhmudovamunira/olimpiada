"""Monitoring testlari nomi: «Bilim yulduzi – …» → «Yosh bilimdonlar MEGM – …»."""
from django.db import migrations

ESKI, YANGI = "Bilim yulduzi", "Yosh bilimdonlar MEGM"


def _almashtir(apps, eski, yangi):
    Olympiad = apps.get_model("core", "Olympiad")
    for pk, nomi in Olympiad.objects.filter(monitoring=True, nomi__startswith=eski).values_list("pk", "nomi"):
        Olympiad.objects.filter(pk=pk).update(nomi=yangi + nomi[len(eski):])


def oldinga(apps, schema_editor):
    _almashtir(apps, ESKI, YANGI)


def orqaga(apps, schema_editor):
    _almashtir(apps, YANGI, ESKI)


class Migration(migrations.Migration):
    dependencies = [("core", "0014_bilim_yulduzi_1")]
    operations = [migrations.RunPython(oldinga, orqaga)]
