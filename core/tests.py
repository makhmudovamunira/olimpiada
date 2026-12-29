import json
import os
from datetime import timedelta

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Attempt, Bildirishnoma, Material, Olympiad, Paket, Question, TeacherRequest, Tolov, User, Video


def och(o, deadline_daqiqa=120):
    """Olimpiadani hozir ochadi, deadline — shuncha daqiqadan keyin."""
    o.deadline = timezone.now() + timedelta(minutes=deadline_daqiqa)
    o.save()
    o.ochish()


class OlimpiadaTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", password="parol12345", first_name="Ali", sinf=2, maktab="5-maktab")
        self.o = Olympiad.objects.create(nomi="Matematika", davomiyligi=30, elon_qilingan=True)
        self.s1 = Question.objects.create(olympiad=self.o, matn="2+2", variant_a="3", variant_b="4",
                                          variant_c="5", variant_d="6", togri="B", ball=3)
        self.s2 = Question.objects.create(olympiad=self.o, matn="3+3", variant_a="6", variant_b="7",
                                          variant_c="8", variant_d="9", togri="A", ball=2)

    def test_royxatdan_otish(self):
        r = self.client.post(reverse("royxat_rol", args=["oquvchi"]), {
            "first_name": "Vali", "last_name": "Karimov", "sinf": "3", "telefon": "+998 90 123 45 67",
            "username": "vali2016", "password1": "1234", "password2": "1234",
        })
        self.assertRedirects(r, reverse("kabinet"))
        self.assertTrue(User.objects.filter(username="vali2016", sinf=3, rol="oquvchi").exists())
        # Ro'yxatda maktab va viloyat so'ralmaydi, telefon majburiy
        self.client.logout()
        r = self.client.get(reverse("royxat_rol", args=["oquvchi"]))
        self.assertNotContains(r, 'name="maktab"')
        self.assertNotContains(r, 'name="hudud"')
        self.assertContains(r, 'name="telefon"')

    def test_login_va_parol_qoidalari(self):
        User.objects.create_user("bekzod1", password="x")
        asosiy = {"first_name": "Vali", "last_name": "K", "sinf": "3", "telefon": "+998 90 123 45 67"}
        holatlar = {
            "abc12": "kamida 6",              # qisqa
            "1bekzod": "lotin harfi",         # raqam bilan boshlangan
            "_bekzod": "lotin harfi",         # belgi bilan boshlangan
            "bek zod1": "faqat lotin",        # bo'sh joy
            "BEKZOD1": "band",                # boshqasiniki bilan bir xil (katta-kichik harf farqi yo'q)
        }
        for login, xato in holatlar.items():
            r = self.client.post(reverse("royxat_rol", args=["oquvchi"]),
                                 {**asosiy, "username": login, "password1": "1234", "password2": "1234"})
            self.assertContains(r, xato, msg_prefix=login)
            self.assertFalse(User.objects.filter(username=login).exists(), login)
        # Parol 3 ta belgi — rad etiladi
        r = self.client.post(reverse("royxat_rol", args=["oquvchi"]),
                             {**asosiy, "username": "sardor", "password1": "123", "password2": "123"})
        self.assertFalse(User.objects.filter(username="sardor").exists())
        # 6 ta faqat harf — qabul qilinadi (raqam shart emas)
        self.client.post(reverse("royxat_rol", args=["oquvchi"]),
                         {**asosiy, "username": "sardor", "password1": "abcd", "password2": "abcd"})
        self.assertTrue(User.objects.filter(username="sardor").exists())

    def test_oqituvchi_royxati(self):
        self.client.post(reverse("royxat_rol", args=["oqituvchi"]), {
            "first_name": "Nodira", "last_name": "Aliyeva", "fan": "Matematika", "telefon": "+998 90 123 45 67",
            "username": "nodira", "password1": "Kuchli-parol-77", "password2": "Kuchli-parol-77",  # 6 ta harf
        })
        self.assertEqual(User.objects.get(username="nodira").rol, "oqituvchi")

    def test_rol_tanlash_va_notogri_rol_bilan_kirish(self):
        self.assertContains(self.client.get(reverse("kirish")), "O'qituvchiman")
        r = self.client.post(reverse("kirish_rol", args=["oqituvchi"]), {"username": "ali", "password": "parol12345"})
        self.assertContains(r, "quvchi akkaunti")
        self.assertNotIn("_auth_user_id", self.client.session)
        r = self.client.post(reverse("kirish_rol", args=["oquvchi"]), {"username": "ali", "password": "parol12345"})
        self.assertRedirects(r, reverse("kabinet"))

    def test_demo_login_talab_qiladi(self):
        r = self.client.get(reverse("demo"))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("kirish"), r["Location"])

    def test_oqituvchi_bilan_boglanish(self):
        t = User.objects.create_user("ustoz", password="parol12345", first_name="Nodira", rol="oqituvchi", maktab="5-maktab")
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("kabinet")), "Nodira")
        self.client.post(reverse("oqituvchi_tanlash"), {"oqituvchi": t.pk})
        sorov = TeacherRequest.objects.get()
        self.user.refresh_from_db()
        self.assertIsNone(self.user.oqituvchi)  # hali qabul qilinmagan
        # Boshqa o'qituvchi bu so'rovga javob bera olmaydi
        boshqa = User.objects.create_user("boshqa", password="parol12345", rol="oqituvchi")
        self.client.force_login(boshqa)
        self.assertEqual(self.client.post(reverse("sorovga_javob", args=[sorov.pk, "qabul"])).status_code, 404)
        self.client.force_login(t)
        self.client.post(reverse("sorovga_javob", args=[sorov.pk, "qabul"]))
        self.user.refresh_from_db()
        self.assertEqual(self.user.oqituvchi, t)
        self.assertContains(self.client.get(reverse("kabinet")), "Ali")

    def test_bolimlar_ochiladi(self):
        Video.objects.create(yonalish="fan", nomi="Kasrlar", youtube="https://youtu.be/dQw4w9WgXcQ")
        for nom in ("materiallar", "videodarslar", "reyting", "tolov", "home"):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200, nom)
        self.assertContains(self.client.get(reverse("videodarslar")), "embed/dQw4w9WgXcQ")
        m = Material.objects.exclude(tur="taqdimot").get()  # migratsiyadagi namuna
        r = self.client.get(reverse("material", args=[m.pk]))
        self.assertContains(r, "window.print()")
        self.assertContains(r, "<table>")

    def test_reyting_va_sertifikat(self):
        och(self.o)
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.client.post(reverse("yakunlash", args=[self.o.pk]), {f"s{self.s1.id}": "B"})
        u = Attempt.objects.get()
        # Olimpiada tugamaguncha reytingda ham, sertifikat ham yo'q
        self.assertNotContains(self.client.get(reverse("reyting")), "5-maktab")
        self.assertEqual(self.client.get(reverse("sertifikat", args=[u.pk])).status_code, 302)
        self.o.yopish()
        self.assertContains(self.client.get(reverse("reyting")), "5-maktab")
        self.assertContains(self.client.get(reverse("reyting") + "?tur=maktab"), "5-maktab")
        r = self.client.get(reverse("sertifikat", args=[u.pk]))
        self.assertContains(r, "DIPLOM")  # 1-o'rin
        # Begona odam sertifikatni ko'ra olmaydi
        self.client.force_login(User.objects.create_user("begona", password="parol12345"))
        self.assertEqual(self.client.get(reverse("sertifikat", args=[u.pk])).status_code, 403)

    def test_ochilmaguncha_boshlab_bolmaydi(self):
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertFalse(Attempt.objects.exists())
        self.assertEqual(self.client.get(reverse("holat", args=[self.o.pk])).json()["holat"], "draft")

    def test_toliq_jarayon(self):
        och(self.o)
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
        och(self.o)
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        # Har kimning vaqti o'zi boshlagan paytdan hisoblanadi
        Attempt.objects.update(boshlangan=timezone.now() - timedelta(minutes=31))
        r = self.client.post(reverse("javob", args=[self.o.pk]), json.dumps({"savol": self.s1.id, "variant": "B"}),
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.client.get(reverse("natija", args=[self.o.pk]))
        self.assertIsNotNone(Attempt.objects.get().yakunlangan)

    def test_demo_qayta_ishlash(self):
        demo = Olympiad.objects.filter(is_demo=True, elon_qilingan=True).first()  # migratsiyada yaratilgan
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[demo.pk]))
        self.client.post(reverse("yakunlash", args=[demo.pk]))
        self.client.post(reverse("boshlash", args=[demo.pk]))
        self.assertIsNone(Attempt.objects.get(olympiad=demo).yakunlangan)

    def test_sinf_cheklovi(self):
        self.o.sinf = 4
        self.o.save()
        och(self.o)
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
        self.assertNotContains(r, "OCHISH")
        self.assertEqual(self.client.get(reverse("admin:core_attempt_changelist")).status_code, 403)
        # Asosiy adminda boshlash tugmasi bor
        self.client.force_login(boss)
        r = self.client.get(reverse("admin:core_olympiad_changelist"))
        self.assertContains(r, "OCHISH")

    def test_har_kim_oz_vaqtida_deadline_bilan(self):
        och(self.o, deadline_daqiqa=10)  # deadline 10 daqiqadan keyin, ishlash vaqti 30 daqiqa
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("olimpiada", args=[self.o.pk])), "Deadline'gacha <b>")
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        u = Attempt.objects.get()
        self.assertEqual(u.tugash_vaqti, self.o.deadline)  # deadline'dan oshmaydi
        # Deadline o'tgach yangi o'quvchi qatnasha olmaydi
        Olympiad.objects.filter(pk=self.o.pk).update(deadline=timezone.now() - timedelta(seconds=1))
        boshqa = User.objects.create_user("boshqa1", password="parol12345", sinf=2)
        self.client.force_login(boshqa)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertEqual(Attempt.objects.count(), 1)
        self.assertContains(self.client.get(reverse("olimpiada", args=[self.o.pk])), "qatnashib bo'lmaydi")

    def test_rasm_va_statistika(self):
        boss = User.objects.create_superuser("boss", "b@x.uz", "parol12345")
        self.client.force_login(boss)
        from django.core.files.uploadedfile import SimpleUploadedFile
        png = b"\x89PNG\r\n\x1a\n" + b"0" * 50
        r = self.client.post(reverse("admin:core_olympiad_change", args=[self.o.pk]), {
            "nomi": "Matematika", "davomiyligi": 30, "narx": 0, "elon_qilingan": "on", "natijani_korsatish": "on",
            "rasm_fayl": SimpleUploadedFile("r.png", png, "image/png"),
            "savollar-TOTAL_FORMS": 0, "savollar-INITIAL_FORMS": 0,
        })
        self.assertEqual(r.status_code, 302, getattr(r, "context", None) and r.context["adminform"].form.errors)
        r = self.client.get(reverse("olimpiada_rasm", args=[self.o.pk]))
        self.assertEqual((r["Content-Type"], r.content), ("image/png", png))
        # Statistika
        och(self.o)
        Attempt.objects.create(user=self.user, olympiad=self.o).yakunlash()
        r = self.client.get(reverse("admin:core_olympiad_statistika", args=[self.o.pk]))
        self.assertContains(r, "Qatnashchilar")
        self.assertContains(r, "Ali")
        # Savol tuzuvchi statistikani ko'ra olmaydi
        tuz = User.objects.create_user("tuzuvchi", password="parol12345", is_staff=True)
        tuz.groups.add(Group.objects.get(name="Savol tuzuvchi"))
        self.client.force_login(tuz)
        self.assertEqual(self.client.get(reverse("admin:core_olympiad_statistika", args=[self.o.pk])).status_code, 403)

    def test_savol_rasmi(self):
        boss = User.objects.create_superuser("boss", "b@x.uz", "parol12345")
        self.client.force_login(boss)
        from django.core.files.uploadedfile import SimpleUploadedFile
        png = b"\x89PNG\r\n\x1a\n" + b"1" * 50
        forma = {
            "nomi": "Matematika", "davomiyligi": 30, "narx": 0, "elon_qilingan": "on", "natijani_korsatish": "on",
            "savollar-TOTAL_FORMS": 2, "savollar-INITIAL_FORMS": 2,
            "savollar-0-rasm_fayl": SimpleUploadedFile("s.png", png, "image/png"),
        }
        for i, s in enumerate([self.s1, self.s2]):
            for f in ("id", "tartib", "matn", "variant_a", "variant_b", "variant_c", "variant_d", "togri", "ball"):
                forma[f"savollar-{i}-{f}"] = getattr(s, f)
            forma[f"savollar-{i}-olympiad"] = self.o.pk
        r = self.client.post(reverse("admin:core_olympiad_change", args=[self.o.pk]), forma)
        self.assertEqual(r.status_code, 302)
        self.s1.refresh_from_db()
        self.assertEqual((bytes(self.s1.rasm), self.s1.rasm_turi), (png, "image/png"))
        # Olimpiada ochilmaguncha o'quvchi rasmni ko'ra olmaydi
        url = reverse("savol_rasm", args=[self.s1.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 404)
        och(self.o)
        self.assertEqual(self.client.get(url).content, png)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertContains(self.client.get(reverse("test", args=[self.o.pk])), url)

    def test_video_fanlar(self):
        Video.objects.create(yonalish="fan", fan="informatika", nomi="Skretch", youtube="https://youtu.be/dQw4w9WgXcQ")
        Video.objects.create(yonalish="fan", fan="ona_tili", nomi="Unlilar", youtube="https://youtu.be/dQw4w9WgXcQ")
        r = self.client.get(reverse("videodarslar") + "?yonalish=fan&fan=informatika")
        self.assertContains(r, "Skretch")
        self.assertNotContains(r, "Unlilar")
        self.assertContains(r, "Sun&#x27;iy intellekt")
        self.assertNotContains(self.client.get(reverse("videodarslar")), "tayyorgarlik")


class TolovTest(TestCase):
    def setUp(self):
        from .models import Tolov  # noqa: F401
        self.user = User.objects.create_user("ali", password="parol12345", first_name="Ali", sinf=2)
        self.o = Olympiad.objects.create(nomi="Pullik", davomiyligi=30, elon_qilingan=True, narx=10000)
        Question.objects.create(olympiad=self.o, matn="2+2", variant_a="3", variant_b="4",
                                variant_c="5", variant_d="6", togri="B", ball=2)
        och(self.o)
        self.client.force_login(self.user)

    def _chek_yubor(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        png = b"\x89PNG\r\n\x1a\n" + b"0" * 50
        return self.client.post(reverse("olimpiada_tolov", args=[self.o.pk]),
                                {"chek": SimpleUploadedFile("chek.png", png, "image/png")})

    def test_tolovsiz_boshlab_bolmaydi(self):
        r = self.client.get(reverse("olimpiada", args=[self.o.pk]))
        self.assertContains(r, "10 000 so'm")
        self.assertNotContains(r, "Testni boshlash")
        r = self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertRedirects(r, reverse("olimpiada_tolov", args=[self.o.pk]))
        self.assertContains(self.client.get(r.url), "5614 6889 8947 7012")
        self.assertEqual(Attempt.objects.count(), 0)

    def test_chek_va_admin_tasdiqlashi(self):
        from .models import Tolov
        with self.settings(TELEGRAM_BOT_TOKEN=""):
            self.assertEqual(self._chek_yubor().status_code, 302)
        t = Tolov.objects.get()
        self.assertEqual((t.holat, t.summa), ("kutilmoqda", 10000))
        # Oyna faqat bir marta chiqadi, yozuv esa tasdiqlanguncha turadi; test hali yopiq
        r = self.client.get(reverse("olimpiada", args=[self.o.pk]))
        self.assertContains(r, 'id="chek-oyna"')
        r = self.client.get(reverse("olimpiada", args=[self.o.pk]))
        self.assertNotContains(r, 'id="chek-oyna"')
        self.assertContains(r, "Birozdan keyin tekshiring")
        self.assertNotContains(r, "Testni boshlash")
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertEqual(Attempt.objects.count(), 0)
        # Noto'g'ri fayl
        from django.core.files.uploadedfile import SimpleUploadedFile
        r = self.client.post(reverse("olimpiada_tolov", args=[self.o.pk]),
                             {"chek": SimpleUploadedFile("x.txt", b"salom", "text/plain")})
        self.assertContains(r, "Faqat rasm")
        # O'quvchi chekni ko'ra olmaydi, admin ko'radi
        self.assertEqual(self.client.get(reverse("tolov_chek", args=[t.pk])).status_code, 404)
        boss = User.objects.create_superuser("boss", "b@x.uz", "parol12345")
        self.client.force_login(boss)
        self.assertEqual(self.client.get(reverse("tolov_chek", args=[t.pk])).status_code, 200)
        self.client.post(reverse("admin:core_tolov_changelist"),
                         {"action": "tasdiqlash", "_selected_action": [t.pk]})
        t.refresh_from_db()
        self.assertEqual((t.holat, t.tekshirgan), ("tasdiqlangan", "boss"))
        # Rad etilsa — o'quvchiga xabar va telefon raqami ko'rinadi
        t.holat = "rad"
        t.save()
        self.client.force_login(self.user)
        r = self.client.get(reverse("olimpiada", args=[self.o.pk]))
        self.assertContains(r, "Chekingiz noto")
        self.assertContains(r, "+998 97 213 40 77")
        t.holat = "tasdiqlangan"
        t.save()
        self.client.force_login(boss)
        self.client.force_login(self.user)
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertEqual(Attempt.objects.count(), 1)

    def test_telegram(self):
        from unittest import mock
        from . import telegram
        from .models import Tolov
        chaqiruvlar = []

        def soxta_api(metod, data=None, fayl=None):
            chaqiruvlar.append((metod, data, fayl))
            return {"chat": {"id": -100}, "message_id": 7} if metod in ("sendPhoto", "sendDocument") else True

        with self.settings(TELEGRAM_BOT_TOKEN="123:abc", TELEGRAM_ADMIN_CHAT_ID="-100"), \
                mock.patch.object(telegram, "api", soxta_api):
            self._chek_yubor()
            t = Tolov.objects.get()
            self.assertEqual(t.telegram_xabar, "-100:7")
            metod, data, fayl = chaqiruvlar[0]
            self.assertEqual((metod, data["chat_id"], fayl[0]), ("sendPhoto", "-100", "photo"))
            self.assertIn("Ali", data["caption"])
            self.assertEqual(data["reply_markup"]["inline_keyboard"][0][0]["callback_data"], f"tolov:{t.pk}:ok")

            url = reverse("telegram_webhook")
            update = {"callback_query": {"id": "q1", "data": f"tolov:{t.pk}:ok", "from": {"username": "munira"},
                                         "message": {"chat": {"id": -100}, "message_id": 7}}}
            # Maxfiy kalitsiz — rad etiladi
            r = self.client.post(url, json.dumps(update), content_type="application/json")
            self.assertEqual(r.status_code, 403)
            sarlavha = {"HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN": telegram.webhook_siri()}
            # Boshqa chatdan bosilsa — o'zgarmaydi
            begona = json.loads(json.dumps(update))
            begona["callback_query"]["message"]["chat"]["id"] = 555
            self.client.post(url, json.dumps(begona), content_type="application/json", **sarlavha)
            t.refresh_from_db()
            self.assertEqual(t.holat, "kutilmoqda")
            # Admin chatidan — tasdiqlanadi va xabar yangilanadi
            r = self.client.post(url, json.dumps(update), content_type="application/json", **sarlavha)
            self.assertEqual(r.status_code, 200)
            t.refresh_from_db()
            self.assertEqual((t.holat, t.tekshirgan), ("tasdiqlangan", "@munira"))
            self.assertEqual(chaqiruvlar[-1][0], "editMessageCaption")
            self.assertIn("TASDIQLANDI", chaqiruvlar[-1][1]["caption"])
            # /start chat ID'ni aytadi
            self.client.post(url, json.dumps({"message": {"text": "/start", "chat": {"id": 42}}}),
                             content_type="application/json", **sarlavha)
            self.assertIn("42", chaqiruvlar[-1][1]["text"])

    def test_bepul_va_demo_tolovsiz(self):
        self.o.narx = 0
        self.o.save()
        self.client.post(reverse("boshlash", args=[self.o.pk]))
        self.assertEqual(Attempt.objects.count(), 1)

    def test_telegramga_qayta_yuborish(self):
        from unittest import mock
        from . import telegram
        from .models import Tolov
        with self.settings(TELEGRAM_BOT_TOKEN=""):
            self._chek_yubor()
        t = Tolov.objects.get()
        boss = User.objects.create_superuser("boss", "b@x.uz", "parol12345")
        self.client.force_login(boss)
        url = reverse("admin:core_tolov_changelist")
        with self.settings(TELEGRAM_BOT_TOKEN="123:abc", TELEGRAM_ADMIN_CHAT_ID="-200"):
            with mock.patch.object(telegram, "api", side_effect=RuntimeError("Bad Request: chat not found")):
                r = self.client.post(url, {"action": "telegramga_yuborish", "_selected_action": [t.pk]}, follow=True)
            self.assertContains(r, "chat not found")
            with mock.patch.object(telegram, "api", return_value={"chat": {"id": -200}, "message_id": 9}):
                r = self.client.post(url, {"action": "telegramga_yuborish", "_selected_action": [t.pk]}, follow=True)
            self.assertContains(r, "1 ta chek")
        t.refresh_from_db()
        self.assertEqual(t.telegram_xabar, "-200:9")


class MonitoringTest(TestCase):
    """«Yosh bilimdonlar MEGM» — migratsiyada yaratilgan 12 ta monitoring testi."""

    def test_savollar_togri_tuzilgan(self):
        testlar = Olympiad.objects.filter(monitoring=True)
        # 1-test: 1-sinf 3 ta fan + 2–4-sinf 4 tadan; 2-test ham shuncha + 1–4-sinf informatika;
        # keyin qo'shilgan: rus tili 1- va 2-test, informatika 1-test (har biri 1–4-sinf)
        self.assertEqual(testlar.filter(nomi__contains="1-test").count(), 23)
        self.assertEqual(testlar.filter(nomi__contains="2-test").count(), 23)
        self.assertEqual(testlar.filter(nomi__contains="Informatika").count(), 8)
        self.assertEqual(testlar.filter(nomi__contains="Rus tili").count(), 8)
        self.assertFalse(testlar.filter(sinf=1, nomi__contains="Ona tili").exists())
        # Savol takrorlanmaydi (matni bir xil bo'lsa ham, variantlari boshqa: «Eng katta sonni toping.»)
        barcha = [(s.matn, frozenset(m for _, m in s.variantlar()))
                  for s in Question.objects.filter(olympiad__monitoring=True)]
        self.assertEqual(len(barcha), 920)
        self.assertEqual(len(set(barcha)), 920, "Savollar takrorlanmasligi kerak")
        for o in testlar:
            savollar = list(o.savollar.all())
            self.assertEqual((len(savollar), o.jami_ball()), (20, 100), o.nomi)
            self.assertEqual(o.narx, 10000)
            if "2-test" in o.nomi:
                self.assertEqual(timezone.localtime(o.boshlanish).strftime("%d.%m.%Y %H:%M"), "26.12.2026 00:00")
                self.assertEqual(timezone.localtime(o.deadline).strftime("%d.%m.%Y %H:%M"), "31.12.2026 23:59")
            elif "Rus tili" in o.nomi or "Informatika" in o.nomi:
                self.assertEqual(timezone.localtime(o.boshlanish).strftime("%d.%m.%Y %H:%M"), "24.12.2026 00:00")
                self.assertEqual(timezone.localtime(o.deadline).strftime("%d.%m.%Y %H:%M"), "31.12.2026 23:59")
            else:
                self.assertEqual(timezone.localtime(o.deadline).strftime("%d.%m.%Y %H:%M"), "28.12.2026 23:59")
                self.assertTrue(o.faolmi or timezone.now() >= o.deadline)
            for s in savollar:
                self.assertEqual(len({m for _, m in s.variantlar()}), 4, s.matn)
            for harf in "ABCD":
                self.assertEqual(sum(s.togri == harf for s in savollar), 5)

    def test_sinf_boyicha_korinishi(self):
        def korinadi(url=reverse("home")):
            r = self.client.get(url)
            return r, [o.sinf for o in r.context["monitoring"]]

        # O'quvchi faqat o'z sinfini ko'radi, ?sinf= bilan ham aylanib o'tolmaydi; tugmalar yo'q
        uch = User.objects.create_user("uchinchi", password="x", sinf=3)
        self.client.force_login(uch)
        for url in (reverse("home"), reverse("home") + "?sinf=4"):
            r, sinflar = korinadi(url)
            self.assertEqual(set(sinflar), {3})
            self.assertNotContains(r, 'id="testlar"')
        # Boshqa sinf testi havola orqali ham ochilmaydi, o'zinikisi ochiladi
        for sinf, kod in ((4, 302), (3, 200)):
            o = Olympiad.objects.filter(monitoring=True, sinf=sinf).first()
            self.assertEqual(self.client.get(reverse("olimpiada", args=[o.pk])).status_code, kod)

        # O'qituvchi: hammasi 1→4 tartibda, tugma bilan bitta sinf; noto'g'ri qiymat — hammasi
        self.client.force_login(User.objects.create_user("ustoz1", password="x", rol="oqituvchi"))
        r, sinflar = korinadi()
        self.assertContains(r, 'id="testlar"')
        self.assertEqual((len(sinflar), sinflar), (46, sorted(sinflar)))
        birinchi = [o.nomi for o in r.context["monitoring"] if o.sinf == 1]
        self.assertEqual(["2-test" in n for n in birinchi], [False] * 5 + [True] * 5)
        self.assertEqual(set(korinadi("/?sinf=2")[1]), {2})
        self.assertEqual(len(korinadi("/?sinf=abc")[1]), 46)
        o = Olympiad.objects.filter(monitoring=True, sinf=4).first()
        self.assertEqual(self.client.get(reverse("olimpiada", args=[o.pk])).status_code, 200)

    def test_demolar_va_slaydlar(self):
        demolar = Olympiad.objects.filter(is_demo=True, elon_qilingan=True)
        self.assertEqual(sorted(d.nomi for d in demolar), sorted(
            f"Demo test: {f}" for f in ("Matematika", "Ona tili", "Ingliz tili", "Tabiiy fan", "Informatika", "Rus tili")))
        for d in demolar:
            self.assertEqual(d.savollar.count(), 10)
            self.assertFalse(d.pullikmi)
        u = User.objects.create_user("demochi", password="x", first_name="D", sinf=2)
        self.client.force_login(u)
        r = self.client.get(reverse("demo"))
        self.assertContains(r, "Demo test: Informatika")
        # Slaydlar: 5 fan × 4 sinf, slayd ko'rinishida ochiladi
        slaydlar = Material.objects.filter(tur="taqdimot")
        self.assertEqual(slaydlar.count(), 20)
        m = slaydlar.get(nomi="Matematika: 3-sinf mavzulari")
        self.assertTrue(m.slaydmi)
        r = self.client.get(reverse("material", args=[m.pk]))
        self.assertContains(r, 'id="oldingi"')
        self.assertContains(r, "Ko'paytirish jadvali")
        self.assertContains(self.client.get(reverse("materiallar") + "?tur=taqdimot"), "🖥 slayd")

    def test_diplom_darajalari_va_bildirishnoma(self):
        o = Olympiad.objects.create(nomi="Diplom testi", sinf=3, monitoring=True, elon_qilingan=True)
        s = [Question.objects.create(olympiad=o, matn=str(i), variant_a="1", variant_b="2", variant_c="3",
                                     variant_d="4", togri="A", ball=5) for i in range(20)]
        och(o)
        # (login, to'g'ri javoblar, kutilgan daraja): bir xil ball — bir xil daraja
        kutilgan = [("a1", 20, 1), ("a2", 20, 1), ("b1", 18, 2), ("b2", 18, 2), ("c1", 12, 3), ("d1", 11, None), ("e1", 0, None)]
        urinish = {}
        for login, togri, _ in kutilgan:
            u = User.objects.create_user(login, password="x", first_name=login, sinf=3)
            self.client.force_login(u)
            self.client.post(reverse("boshlash", args=[o.pk]))
            self.client.post(reverse("yakunlash", args=[o.pk]),
                             {f"s{q.id}": "A" if i < togri else "B" for i, q in enumerate(s)})
            a = urinish[login] = Attempt.objects.get(user=u)
            self.assertEqual((a.ball, a.diplom_darajasi), (togri * 5, None))  # deadline'gacha diplom yo'q
        xodim = User.objects.create_user("xodim1", password="x", is_staff=True)  # xodim o'rinlarga ta'sir qilmaydi
        Attempt.objects.create(user=xodim, olympiad=o, yakunlangan=timezone.now(), ball=95)
        r = self.client.get(reverse("sertifikat", args=[a.pk]))
        self.assertContains(r, "core/logo")
        self.assertEqual(Bildirishnoma.objects.count(), 0)

        def tugat():
            Olympiad.objects.filter(pk=o.pk).update(deadline=timezone.now() - timedelta(minutes=2))

        tugat()
        for _ in range(2):  # takror chaqirilsa ham bitta bildirishnoma
            self.client.get(reverse("home"))
        self.assertEqual(Bildirishnoma.objects.count(), 5)
        for login, togri, daraja in kutilgan:
            a = Attempt.objects.get(pk=urinish[login].pk)
            self.assertEqual((a.diplom_darajasi, a.diplommi), (daraja, daraja is not None), login)
            self.client.force_login(a.user)
            bosh = self.client.get(reverse("home")).content.decode()
            self.assertEqual("🔔 1" in bosh, daraja is not None)
            kab = self.client.get(reverse("kabinet"))
            sert = self.client.get(reverse("sertifikat", args=[a.pk]))
            if daraja:
                self.assertContains(kab, f"{daraja}-darajali diplom bilan taqdirlandingiz")
                self.assertContains(sert, f"{daraja}-darajali")
                self.assertContains(sert, "DIPLOM")
            else:
                self.assertNotContains(kab, "Bildirishnomalar")
                self.assertContains(sert, "SERTIFIKAT")
            self.assertNotIn("🔔 1", self.client.get(reverse("home")).content.decode())  # ko'rilgach belgi yo'qoladi
            self.assertEqual(self.client.get(reverse("natija", args=[o.pk])).status_code, 200)

        # Uchinchi eng yuqori ball bo'lsa ham, 60 dan past bo'lsa diplom berilmaydi
        c1 = Attempt.objects.get(pk=urinish["c1"].pk)
        c1.ball = 59
        self.assertIsNone(c1.diplom_darajasi)

        # Deadline uzaytirilsa diplom vaqtincha yo'q, tugagach qaytadan (takrorsiz) e'lon qilinadi
        Olympiad.objects.filter(pk=o.pk).update(deadline=timezone.now() + timedelta(days=1))
        self.assertFalse(Attempt.objects.get(pk=urinish["a1"].pk).diplommi)
        tugat()
        self.client.get(reverse("home"))
        self.assertEqual(Bildirishnoma.objects.filter(urinish__olympiad=o).count(), 5)

    def test_yuz_ballik_migratsiya(self):
        from importlib import import_module

        from django.apps import apps
        o = Olympiad.objects.filter(monitoring=True, nomi__contains="1-test: Matematika", sinf=2).get()
        boshqa = Olympiad.objects.filter(monitoring=False, is_demo=False).first()
        olimp_ball = boshqa.jami_ball()
        o.savollar.update(ball=1)
        Olympiad.objects.filter(pk=o.pk).update(deadline="2026-12-25T23:59+05:00")
        u = User.objects.create_user("eski12", password="x", sinf=2)
        a = Attempt.objects.create(user=u, olympiad=o, yakunlangan=timezone.now(), ball=30, togri_soni=16)
        import_module("core.migrations.0020_yuz_ballik_tizim").yuz_ballik(apps, None)
        a.refresh_from_db()
        o.refresh_from_db()
        self.assertEqual((a.ball, o.jami_ball(), boshqa.jami_ball()), (80, 100, olimp_ball))
        self.assertEqual(timezone.localtime(o.deadline).strftime("%d.%m %H:%M"), "28.12 23:59")

    def test_orin_va_darhol_sertifikat(self):
        o = Olympiad.objects.create(nomi="Monitoring", sinf=3, monitoring=True, elon_qilingan=True)
        s = [Question.objects.create(olympiad=o, matn=str(i), variant_a="1", variant_b="2", variant_c="3",
                                     variant_d="4", togri="A", ball=b) for i, b in enumerate((9, 1))]
        och(o)
        kutilgan = [("a", "A", "A", 1, "A'lo"), ("b", "A", "B", 2, "A'lo"), ("c", "B", "A", 3, "")]
        for login, j1, j2, orin, daraja in kutilgan:
            u = User.objects.create_user(login, password="x", first_name=login, sinf=3)
            self.client.force_login(u)
            self.client.post(reverse("boshlash", args=[o.pk]))
            self.client.post(reverse("yakunlash", args=[o.pk]), {f"s{s[0].id}": j1, f"s{s[1].id}": j2})
            a = Attempt.objects.get(user=u)
            self.assertEqual((a.orin_statistikasi()["orin"], a.daraja), (orin, daraja))
            self.assertFalse(a.diplommi)
            # Test hali ochiq, lekin o'rin va sertifikat darhol bor; to'g'ri javoblar esa yashirin
            r = self.client.get(reverse("natija", args=[o.pk]))
            self.assertContains(r, f"{orin}-o&#x27;rindasiz" if "&#x27;" in r.content.decode() else f"{orin}-o'rindasiz")
            self.assertContains(r, reverse("sertifikat", args=[a.pk]))
            self.assertNotContains(r, "Sizning javobingiz")
            r = self.client.get(reverse("sertifikat", args=[a.pk]))
            self.assertContains(r, "SERTIFIKAT")
            self.assertNotContains(r, "olimpiadasida")
        self.assertEqual(self.client.get(reverse("kabinet")).status_code, 200)
        # Umumiy olimpiada reytingiga kirmaydi
        o.yopish()
        self.assertNotContains(self.client.get(reverse("reyting")), "Monitoring")


class TestlarBazasiTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command
        call_command("testlar_bazasi", stdout=open(os.devnull, "w"))
        call_command("testlar_bazasi", stdout=open(os.devnull, "w"))  # qayta ishga tushsa takrorlanmaydi
        cls.user = User.objects.create_user("ali", password="x", first_name="Ali", sinf=2)
        cls.paket = Paket.objects.get(raqam=1, sinf=2)

    def setUp(self):
        self.client.force_login(self.user)

    def _ishla(self, o, togri):
        """Testni boshlab, `togri` ta savolga to'g'ri javob berib yakunlaydi."""
        self.client.post(reverse("boshlash", args=[o.pk]))
        a = Attempt.hammasi.filter(user=self.user, olympiad=o).order_by("asosiy").first()
        data = {f"s{s.pk}": s.togri for s in a.savollar()[:togri]}
        self.client.post(reverse("yakunlash", args=[o.pk]), data)
        a.refresh_from_db()
        return a

    def _tola(self):
        return Tolov.objects.create(user=self.user, paket=self.paket, summa=15000, chek=b"x", chek_turi="image/png",
                                    holat="tasdiqlangan")

    def test_tarkibi(self):
        self.assertEqual(Paket.objects.count(), 60)
        for sinf in (1, 2, 3, 4):
            for p in Paket.objects.filter(sinf=sinf, testlar__isnull=False).distinct():
                self.assertTrue(p.tayyormi)
                self.assertEqual(p.narx, 15000)
                for o in p.testlar.all():
                    self.assertEqual((o.savollar.count(), o.jami_ball()), (20, 100), o.nomi)
                    self.assertEqual(sorted(o.savollar.values_list("togri", flat=True)), sorted("ABCD" * 5))

    def test_savollar_takrorlanmaydi(self):
        kalitlar = [(m.lower(), *sorted([a, b, c, d]))
                    for m, a, b, c, d in Question.objects.values_list("matn", "variant_a", "variant_b", "variant_c",
                                                                      "variant_d")]
        self.assertEqual(len(kalitlar), len(set(kalitlar)))

    def test_bitta_tolov_hamma_fanni_ochadi(self):
        testlar = list(self.paket.testlar.all())
        r = self.client.get(reverse("paket", args=[self.paket.pk]))
        self.assertContains(r, "15 000 so'm")
        self.client.post(reverse("boshlash", args=[testlar[0].pk]))
        self.assertEqual(Attempt.hammasi.count(), 0)  # to'lovsiz ochilmaydi
        self.assertRedirects(self.client.get(reverse("olimpiada", args=[testlar[0].pk])),
                             reverse("paket", args=[self.paket.pk]))
        from django.core.files.uploadedfile import SimpleUploadedFile
        chek = SimpleUploadedFile("chek.png", b"\x89PNG\r\n\x1a\n" + b"0" * 50, "image/png")
        with self.settings(TELEGRAM_BOT_TOKEN=""):
            r = self.client.post(reverse("paket_tolov", args=[self.paket.pk]), {"chek": chek}, follow=True)
        self.assertContains(r, "Chekingiz tekshirilmoqda")
        t = Tolov.objects.get()
        self.assertEqual((t.paket, t.olympiad, t.summa), (self.paket, None, 15000))
        self.assertIn("Koinot sayohati", telegram_matni(t))
        self.client.post(reverse("boshlash", args=[testlar[0].pk]))
        self.assertEqual(Attempt.hammasi.count(), 0)  # tasdiqlanmaguncha yopiq
        t.belgilash("tasdiqlangan", "@admin")
        for o in testlar:
            self.client.post(reverse("boshlash", args=[o.pk]))
        self.assertEqual(Attempt.objects.count(), 6)
        # Boshqa test ochilib qolmaydi, admin sahifalari ishlaydi
        self.assertFalse(Paket.objects.get(raqam=1, sinf=3).ochiqmi(self.user))
        self.client.force_login(User.objects.create_superuser("boss", "b@x.uz", "x"))
        for nom in ("tolov", "paket", "olympiad", "attempt"):
            self.assertEqual(self.client.get(reverse(f"admin:core_{nom}_changelist")).status_code, 200, nom)
        self.assertContains(self.client.get(reverse("admin:core_tolov_change", args=[t.pk])), "Koinot sayohati")

    def test_birinchi_natija_asosiy(self):
        self._tola()
        o = self.paket.testlar.get(fan="matematika")
        birinchi = self._ishla(o, 12)
        self.assertEqual((birinchi.ball, birinchi.asosiy), (60, True))
        self.assertContains(self.client.get(reverse("natija", args=[o.pk])), "asosiy natijangiz")
        for togri in (20, 15):  # qayta ishlashlar: faqat oxirgisi saqlanadi
            mashq = self._ishla(o, togri)
            self.assertEqual((mashq.ball, mashq.asosiy), (togri * 5, False))
        self.assertEqual(Attempt.hammasi.filter(olympiad=o).count(), 2)
        birinchi.refresh_from_db()
        self.assertEqual(birinchi.ball, 60)
        r = self.client.get(reverse("natija", args=[o.pk]))
        self.assertContains(r, "60 ball")
        self.assertNotContains(r, "o'rindasiz")
        r = self.client.get(reverse("sertifikat", args=[birinchi.pk]))
        self.assertContains(r, "<b>60 ball</b>")
        self.assertNotContains(r, "monitoring testida")
        self.assertEqual(self.client.get(reverse("sertifikat", args=[mashq.pk])).status_code, 404)
        self.assertContains(self.client.get(reverse("paket", args=[self.paket.pk])), "Oxirgi mashq: 75 ball")
        self.assertContains(self.client.get(reverse("kabinet")), "60")

    def test_sahifalar(self):
        r = self.client.get(reverse("baza") + "?sinf=4")
        self.assertContains(r, "2-sinf testlari")  # o'quvchi faqat o'z sinfini ko'radi
        self.assertContains(r, "Tez orada", count=15 - Paket.objects.filter(sinf=2, testlar__isnull=False).distinct().count())
        tayyormas = Paket.objects.get(raqam=15, sinf=2)
        tayyormas.testlar.all().delete()
        self.assertRedirects(self.client.get(reverse("paket_tolov", args=[tayyormas.pk])),
                             reverse("paket", args=[tayyormas.pk]))
        boshqa = Paket.objects.get(raqam=1, sinf=4)
        self.assertContains(self.client.get(reverse("paket", args=[boshqa.pk])), "faqat 4-sinf")
        self.assertRedirects(self.client.get(reverse("paket_tolov", args=[boshqa.pk])),
                             reverse("paket", args=[boshqa.pk]))
        self.assertNotContains(self.client.get(reverse("home")), "Testlar bazasi –")
        self.client.logout()
        self.assertContains(self.client.get(reverse("baza") + "?sinf=4"), "4-sinf testlari")

    def test_demo_har_safar_tasodifiy(self):
        demo = Olympiad.objects.get(nomi="Demo test: Matematika")
        # Sotuvdagi (muddati tugamagan) testlar va testlar bazasi savollari demoga tushmaydi
        Olympiad.objects.filter(monitoring=True, paket=None).update(deadline=timezone.now() + timedelta(days=1))
        self.assertEqual(len(demo.demo_fondi(self.user)), 10)
        Olympiad.objects.filter(monitoring=True, paket=None).update(deadline=timezone.now() - timedelta(days=1))
        for fan in ("matematika", "ona_tili", "rus", "ingliz", "tabiiy", "informatika"):
            d = Olympiad.objects.get(is_demo=True, elon_qilingan=True, fan=fan)
            for sinf in (1, 2, 3, 4):
                fond = d.demo_fondi(User(sinf=sinf))
                self.assertEqual((len(fond), len(set(fond))), (50, 50), (fan, sinf))
                self.assertFalse(Question.objects.filter(pk__in=fond, olympiad__paket__isnull=False).exists())
        toplamlar = set()
        for _ in range(5):
            a = self._ishla(demo, 7)
            self.assertEqual((a.ball, a.togri_soni, len(a.savol_idlar)), (70, 7, 10))
            toplamlar.add(tuple(sorted(a.savol_idlar)))
            r = self.client.get(reverse("natija", args=[demo.pk]))
            self.assertContains(r, "/ 100 ball")
        self.assertGreater(len(toplamlar), 1)
        self.assertEqual(Attempt.hammasi.filter(olympiad=demo).count(), 1)
        self.assertNotContains(self.client.get(reverse("demo")), "Demo fondi")


def telegram_matni(t):
    from . import telegram
    return telegram._matn(t)
