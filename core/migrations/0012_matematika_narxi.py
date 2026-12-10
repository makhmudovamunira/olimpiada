"""2-sinf matematika olimpiadasi narxi: 10 000 so'm."""
from django.db import migrations


def qoy(apps, schema_editor):
    apps.get_model("core", "Olympiad").objects.filter(nomi="Matematika olimpiadasi (2-sinf)").update(narx=10000)


class Migration(migrations.Migration):
    dependencies = [("core", "0011_tolov")]
    operations = [migrations.RunPython(qoy, migrations.RunPython.noop)]
