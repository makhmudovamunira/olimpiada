import json
from datetime import timedelta

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Attempt, Olympiad, Question, User


class OlimpiadaTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", password="parol12345", first_name="Ali", sinf=2, maktab="5-maktab")
        self.o = Olympiad.objects.create(nomi="Matematika", davomiyligi=30, elon_qilingan=True)
        self.s1 = Question.objects.create(olympiad=self.o, matn="2+2", variant_a="3", variant_b="4",
                                          variant_c="5", variant_d="6", togri="B", ball=3)
        self.s2 = Question.objects.create(olympiad=self.o, matn="3+3", variant_a="6", variant_b="7",
                                          variant_c="8", variant_d="9", togri="A", ball=2)

    def test_royxatdan_otish(self):
        r = self.client.post(reverse("royxat"), {
            "first_name": "Vali", "last_name": "Karimov", "sinf": "3", "maktab": "12-maktab",
            "username": "vali", "password1": "Kuchli-parol-77", "password2": "Kuchli-parol-77",
        })
        self.assertRedirects(r, reverse("home"))
        self.assertTrue(User.objects.filter(username="vali", sinf=3).exists())

    def test_demo_login_talab_qiladi(self):
        r = self.client.get(reverse("demo"))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("kirish"), r["Location"])

    def test_admin_boshlamaguncha_boshlab_bolmaydi(self):
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertFalse(Attempt.objects.exists())
        self.assertEqual(self.client.get(reverse("holat", args=[self.o.pk])).json()["holat"], "draft")

    def test_toliq_jarayon(self):
        self.o.boshlash()
        self.client.force_login(self.user)
        r = self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertRedirects(r, reverse("test", args=[self.o.pk]))
        r = self.client.post(reverse("javob", args=[self.o.pk]), json.dumps({"savol": self.s1.id, "variant": "B"}),
                             content_type="application/json")
        self.assertEqual(r.json(), {"ok": True})
        # s2 noto'g'ri javob — forma orqali
        self.client.post(reverse("yakunlash", args=[self.o.pk]), {f"s{self.s2.id}": "C"})
        u = Attempt.objects.get()
        self.assertEqual((u.ball, u.togri_soni), (3, 1))
        # Qayta boshlab bo'lmaydi
        r = self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertRedirects(r, reverse("natija", args=[self.o.pk]))

    def test_vaqt_tugasa_javob_qabul_qilinmaydi(self):
        self.o.boshlash()
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        Olympiad.objects.filter(pk=self.o.pk).update(boshlangan_vaqt=timezone.now() - timedelta(minutes=31))
        r = self.client.post(reverse("javob", args=[self.o.pk]), json.dumps({"savol": self.s1.id, "variant": "B"}),
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.client.get(reverse("natija", args=[self.o.pk]))
        self.assertIsNotNone(Attempt.objects.get().yakunlangan)

    def test_demo_qayta_ishlash(self):
        demo = Olympiad.objects.get(is_demo=True)  # migratsiyada yaratilgan
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[demo.pk]))
        self.client.post(reverse("yakunlash", args=[demo.pk]))
        self.client.post(reverse("boshlash", args=[demo.pk]))
        self.assertIsNone(Attempt.objects.get(olympiad=demo).yakunlangan)

    def test_sinf_cheklovi(self):
        self.o.sinf = 4
        self.o.save()
        self.o.boshlash()
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertFalse(Attempt.objects.exists())

    def test_admin_huquqlari(self):
        boss = User.objects.create_superuser("boss", "b@x.uz", "parol12345")
        tuzuvchi = User.objects.create_user("tuz", password="parol12345", is_staff=True)
        tuzuvchi.groups.add(Group.objects.get(name="Savol tuzuvchi"))
        self.client.force_login(tuzuvchi)
        # Olimpiada qo'sha oladi, lekin boshlay olmaydi, natijalarni ko'ra olmaydi
        self.assertEqual(self.client.get(reverse("admin:core_olympiad_add")).status_code, 200)
        r = self.client.get(reverse("admin:core_olympiad_changelist"))
        self.assertNotContains(r, "BOSHLASH")
        self.assertEqual(self.client.get(reverse("admin:core_attempt_changelist")).status_code, 403)
        # Asosiy adminda boshlash tugmasi bor
        self.client.force_login(boss)
        r = self.client.get(reverse("admin:core_olympiad_changelist"))
        self.assertContains(r, "BOSHLASH")
