"""'Kontent menejeri' guruhi va namunaviy chop etiladigan ish varaqasi."""
from django.contrib.auth.management import create_permissions
from django.db import migrations

NAMUNA_MATN = """<h2>1-topshiriq. Hisoblang</h2>
<table>
  <tr><td>5 + 4 = ____</td><td>9 − 3 = ____</td><td>7 + 2 = ____</td></tr>
  <tr><td>8 − 5 = ____</td><td>6 + 6 = ____</td><td>10 − 4 = ____</td></tr>
</table>
<h2>2-topshiriq. Masala</h2>
<p>Alida 6 ta olma bor edi. U do'stiga 2 ta olma berdi. Alida nechta olma qoldi?</p>
<p>Javob: ______________________________</p>
<h2>3-topshiriq. Taqqoslang (&gt;, &lt;, =)</h2>
<table>
  <tr><td>7 ___ 9</td><td>5 ___ 5</td><td>10 ___ 8</td></tr>
</table>
<p><b>Baholash:</b> har bir to'g'ri javob — 1 ball.</p>"""


def yarat(apps, schema_editor):
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None

    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    g, _ = Group.objects.get_or_create(name="Kontent menejeri")
    g.permissions.set(Permission.objects.filter(content_type__app_label="core", codename__in=[
        f"{amal}_{model}" for amal in ("view", "add", "change", "delete") for model in ("material", "video")
    ]))
    natija = Group.objects.filter(name="Natijalarni ko'ruvchi").first()
    if natija:
        natija.permissions.add(*Permission.objects.filter(content_type__app_label="core", codename="view_teacherrequest"))

    Material = apps.get_model("core", "Material")
    if not Material.objects.exists():
        Material.objects.create(
            tur="ish_varaq", nomi="Matematika: qo'shish va ayirish (namuna)", sinf=1, fan="Matematika",
            tavsif="Chop etishga tayyor namunaviy ish varaqasi.", matn=NAMUNA_MATN,
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0003_rollar_materiallar_videolar")]
    operations = [migrations.RunPython(yarat, migrations.RunPython.noop)]
