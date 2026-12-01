"""Demo test va tayyor admin guruhlarini yaratadi.

Guruhlar asosiy admin (superuser) uchun qulaylik: yangi adminni guruhga qo'shsa,
unga kerakli huquqlar birdaniga beriladi. Huquqlarni alohida belgilash ham mumkin.
"""
from django.contrib.auth.management import create_permissions
from django.db import migrations

GURUHLAR = {
    "Savol tuzuvchi": [
        "view_olympiad", "add_olympiad", "change_olympiad",
        "view_question", "add_question", "change_question", "delete_question",
    ],
    "Ball belgilovchi": ["view_olympiad", "change_olympiad", "view_question", "change_question", "ball_belgilash"],
    "Olimpiada boshqaruvchi": ["view_olympiad", "boshqarish_olympiad"],
    "Natijalarni ko'ruvchi": ["view_olympiad", "view_attempt", "view_answer", "view_user"],
}

DEMO_SAVOLLAR = [
    ("5 + 3 nechaga teng?", "7", "8", "9", "6", "B", 1),
    ("Bir haftada necha kun bor?", "5", "6", "7", "10", "C", 1),
    ("Qaysi hayvon suvda yashaydi?", "Baliq", "Mushuk", "Sigir", "Tovuq", "A", 1),
    ("12 − 4 nechaga teng?", "6", "7", "9", "8", "D", 2),
    ("O'zbekiston poytaxti qaysi shahar?", "Samarqand", "Toshkent", "Buxoro", "Xiva", "B", 1),
    ("Uchburchakning nechta burchagi bor?", "3", "4", "5", "2", "A", 2),
]


def yarat(apps, schema_editor):
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None

    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    for nom, kodlar in GURUHLAR.items():
        g, _ = Group.objects.get_or_create(name=nom)
        g.permissions.set(Permission.objects.filter(content_type__app_label="core", codename__in=kodlar))

    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    if not Olympiad.objects.filter(is_demo=True).exists():
        o = Olympiad.objects.create(
            nomi="Demo test",
            tavsif="Bu sinov testi. Savollar qanday ko'rinishini bilib oling. Uni xohlagancha qayta ishlash mumkin.",
            davomiyligi=10, is_demo=True, elon_qilingan=True,
        )
        for i, (matn, a, b, c, d, togri, ball) in enumerate(DEMO_SAVOLLAR, 1):
            Question.objects.create(olympiad=o, tartib=i, matn=matn, variant_a=a, variant_b=b,
                                    variant_c=c, variant_d=d, togri=togri, ball=ball)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]
    operations = [migrations.RunPython(yarat, migrations.RunPython.noop)]
