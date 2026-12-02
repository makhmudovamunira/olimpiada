"""Asosiy adminni (superuser) Render o'zgaruvchilaridan yaratadi yoki parolini yangilaydi.

Har deployda ishlaydi. Parolni unutsangiz: Render → Environment → DJANGO_SUPERUSER_PASSWORD ni
o'zgartiring va saqlang — yangi deploydan keyin yangi parol bilan kirasiz.
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Asosiy adminni yaratadi yoki parolini yangilaydi (DJANGO_SUPERUSER_USERNAME/PASSWORD)."

    def handle(self, *args, **options):
        login = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        parol = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
        if not login or not parol:
            self.stdout.write(self.style.WARNING(
                "DJANGO_SUPERUSER_USERNAME yoki DJANGO_SUPERUSER_PASSWORD berilmagan — asosiy admin yaratilmadi."))
            return

        User = get_user_model()
        user, yangi = User.objects.get_or_create(username=login)
        user.set_password(parol)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.save()
        holat = "yaratildi" if yangi else "paroli yangilandi"
        self.stdout.write(self.style.SUCCESS(f"Asosiy admin «{login}» {holat}."))
