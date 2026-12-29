import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.functional import cached_property

SINFLAR = [(i, f"{i}-sinf") for i in range(1, 5)]
VARIANTLAR = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]
FANLAR = [
    ("matematika", "Matematika"),
    ("tanqidiy", "Tanqidiy fikrlash"),
    ("mantiqiy", "Mantiqiy matematika"),
    ("ona_tili", "Ona tili"),
    ("oqish", "O'qish savodxonligi"),
    ("tabiiy", "Tabiiy fan"),
    ("informatika", "Informatika"),
    ("suniy_intellekt", "Sun'iy intellekt"),
    ("tarbiya", "Tarbiya"),
]


# Monitoring testi sertifikatidagi darajalar: (kamida necha foiz ball, nomi)
DARAJALAR = [(85, "A'lo"), (65, "Yaxshi"), (45, "Qoniqarli")]

# Testlar bazasidagi fanlar: (kod, nomi, belgisi). Demo va monitoring testlari ham shu kodlarni ishlatadi.
BAZA_FANLARI = [
    ("matematika", "Matematika", "🧮"),
    ("ona_tili", "Ona tili", "📖"),
    ("rus", "Rus tili", "🪆"),
    ("ingliz", "Ingliz tili", "🔤"),
    ("tabiiy", "Tabiiy fan", "🌱"),
    ("informatika", "Informatika", "💻"),
]
DEMO_SAVOLLAR_SONI = 10   # demo har kirganda shuncha tasodifiy savol beradi
DEMO_FOND_HAJMI = 50      # demo savollari tanlab olinadigan fond

# Monitoring testida diplom olish uchun kamida shuncha ball kerak (100 balldan)
DIPLOM_ENG_KAM_BALL = 60

LOGIN_YORDAM = ("Kamida 6 ta belgi, lotin harfi bilan boshlansin. Keyin harf, raqam yoki @ . + - _ belgilari "
                "bo'lishi mumkin (shart emas). Masalan: ali2016")


class User(AbstractUser):
    username = models.CharField(
        "Login", max_length=150, unique=True, help_text=LOGIN_YORDAM,
        validators=[
            MinLengthValidator(6, "Login kamida 6 ta belgidan iborat bo'lishi kerak."),
            RegexValidator(r"^[A-Za-z]", "Login lotin harfi (a–z) bilan boshlanishi kerak."),
            RegexValidator(r"^[A-Za-z0-9@.+_-]+$", "Loginda faqat lotin harflari, raqamlar va @ . + - _ belgilari bo'lishi mumkin."),
        ],
        error_messages={"unique": "Bu login band. Boshqa login tanlang."},
    )

    class Rol(models.TextChoices):
        OQUVCHI = "oquvchi", "O'quvchi"
        OQITUVCHI = "oqituvchi", "O'qituvchi"

    rol = models.CharField("Rol", max_length=10, choices=Rol.choices, default=Rol.OQUVCHI)
    sinf = models.PositiveSmallIntegerField("Sinf", choices=SINFLAR, null=True, blank=True)
    maktab = models.CharField("Maktab", max_length=200, blank=True)
    hudud = models.CharField("Viloyat / tuman", max_length=200, blank=True)
    telefon = models.CharField("Telefon raqam", max_length=20, blank=True)
    fan = models.CharField("Fan (o'qituvchi uchun)", max_length=100, blank=True)
    oqituvchi = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="oquvchilar",
        limit_choices_to={"rol": "oqituvchi"}, verbose_name="O'qituvchisi",
    )

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def oqituvchimi(self):
        return self.rol == self.Rol.OQITUVCHI


class TeacherRequest(models.Model):
    class Holat(models.TextChoices):
        KUTILMOQDA = "kutilmoqda", "Kutilmoqda"
        QABUL = "qabul", "Qabul qilingan"
        RAD = "rad", "Rad etilgan"

    oquvchi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="yuborgan_sorovlar", verbose_name="O'quvchi")
    oqituvchi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="kelgan_sorovlar", verbose_name="O'qituvchi")
    holat = models.CharField("Holat", max_length=10, choices=Holat.choices, default=Holat.KUTILMOQDA)
    yaratilgan = models.DateTimeField("Yuborilgan", auto_now_add=True)
    javob_vaqti = models.DateTimeField("Javob berilgan", null=True, blank=True)

    class Meta:
        verbose_name = "O'qituvchiga so'rov"
        verbose_name_plural = "O'qituvchiga so'rovlar"
        ordering = ["-yaratilgan"]

    def __str__(self):
        return f"{self.oquvchi} → {self.oqituvchi} ({self.get_holat_display()})"

    def qabul_qilish(self):
        with transaction.atomic():
            self.holat, self.javob_vaqti = self.Holat.QABUL, timezone.now()
            self.save(update_fields=["holat", "javob_vaqti"])
            self.oquvchi.oqituvchi = self.oqituvchi
            self.oquvchi.save(update_fields=["oqituvchi"])
            # Shu o'quvchining boshqa kutilayotgan so'rovlari bekor bo'ladi
            TeacherRequest.objects.filter(oquvchi=self.oquvchi, holat=self.Holat.KUTILMOQDA).exclude(pk=self.pk) \
                .update(holat=self.Holat.RAD, javob_vaqti=timezone.now())

    def rad_etish(self):
        self.holat, self.javob_vaqti = self.Holat.RAD, timezone.now()
        self.save(update_fields=["holat", "javob_vaqti"])


class Material(models.Model):
    class Tur(models.TextChoices):
        TAQDIMOT = "taqdimot", "Taqdimotlar"
        ISH_VARAQ = "ish_varaq", "Ish varaqlari"
        MEZON = "mezon", "Baholash mezonlari"

    tur = models.CharField("Bo'lim", max_length=12, choices=Tur.choices)
    nomi = models.CharField("Nomi", max_length=200)
    sinf = models.PositiveSmallIntegerField("Sinf", choices=SINFLAR, null=True, blank=True, help_text="Bo'sh bo'lsa — barcha sinflar.")
    fan = models.CharField("Fan", max_length=100, blank=True)
    tavsif = models.CharField("Qisqa tavsif", max_length=300, blank=True)
    matn = models.TextField(
        "Chop etiladigan matn", blank=True,
        help_text="Bu matn sahifada A4 formatda, chop etishga tayyor ko'rinadi. "
                  "Oddiy matn yozish mumkin; jadval yoki qalin yozuv kerak bo'lsa HTML ishlatsa bo'ladi "
                  "(&lt;b&gt;, &lt;table&gt;, &lt;h2&gt; va h.k.).",
    )
    havola = models.URLField("Fayl havolasi", blank=True, help_text="Ixtiyoriy: Google Drive, Google Slides va h.k. havolasi.")
    faol = models.BooleanField("Saytda ko'rinadi", default=True)
    yaratilgan = models.DateTimeField("Qo'shilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiallar"
        ordering = ["-yaratilgan"]

    def __str__(self):
        return self.nomi

    @property
    def slaydmi(self):
        """Taqdimot matni <section class="slayd"> bo'laklaridan iborat bo'lsa — slayd ko'rinishida ochiladi."""
        return self.tur == self.Tur.TAQDIMOT and 'class="slayd' in self.matn

    def html_matnmi(self):
        return "<" in self.matn and ">" in self.matn


class Video(models.Model):
    class Yonalish(models.TextChoices):
        FAN = "fan", "Fanlar bo'yicha videodarslar"
        MASALA = "masala", "Masalalar yechish sirlari"
        MAHORAT = "mahorat", "O'qituvchilar mahorat darslari"
        PSIXOLOGIK = "psixologik", "Psixologik va tarbiyaviy videolar"

    yonalish = models.CharField("Yo'nalish", max_length=15, choices=Yonalish.choices)
    fan = models.CharField("Fan", max_length=20, choices=FANLAR, blank=True,
                           help_text="«Fanlar bo'yicha videodarslar» yo'nalishi uchun fanni tanlang.")
    nomi = models.CharField("Nomi", max_length=200)
    youtube = models.URLField("YouTube havolasi", help_text="Masalan: https://www.youtube.com/watch?v=XXXX yoki https://youtu.be/XXXX")
    tavsif = models.TextField("Tavsif", blank=True)
    sinf = models.PositiveSmallIntegerField("Sinf", choices=SINFLAR, null=True, blank=True)
    faol = models.BooleanField("Saytda ko'rinadi", default=True)
    yaratilgan = models.DateTimeField("Qo'shilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Video dars"
        verbose_name_plural = "Video darslar"
        ordering = ["-yaratilgan"]

    def __str__(self):
        return self.nomi

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.yonalish == self.Yonalish.FAN and not self.fan:
            raise ValidationError({"fan": "Fanlar bo'yicha video uchun fanni tanlang."})

    @property
    def youtube_id(self):
        import re
        m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})", self.youtube)
        return m.group(1) if m else ""


class Paket(models.Model):
    """«Testlar bazasi»dagi bitta test: bir marta to'lansa, ichidagi hamma fan ochiladi."""
    raqam = models.PositiveSmallIntegerField("Test raqami")
    sinf = models.PositiveSmallIntegerField("Sinf", choices=SINFLAR)
    mavzu = models.CharField("Mavzusi", max_length=100)
    belgi = models.CharField("Belgisi (emoji)", max_length=10, default="📝")
    narx = models.PositiveIntegerField("Narxi (so'm)", default=15000)

    class Meta:
        verbose_name = "Testlar bazasi: test"
        verbose_name_plural = "Testlar bazasi"
        ordering = ["sinf", "raqam"]
        constraints = [models.UniqueConstraint(fields=["sinf", "raqam"], name="paket_sinf_raqam")]

    def __str__(self):
        return f"{self.raqam}-test «{self.mavzu}» ({self.get_sinf_display()})"

    @property
    def nomi(self):
        return f"Testlar bazasi – {self}"

    @property
    def narx_matn(self):
        return f"{self.narx:,}".replace(",", " ")

    @property
    def tayyormi(self):
        """Hamma fan joylangandagina sotiladi — chala testga pul olinmaydi."""
        return self.testlar.count() == len(BAZA_FANLARI)

    def tolov(self, user):
        return self.tolovlar.filter(user=user).defer("chek").first()

    def ochiqmi(self, user):
        return not self.narx or user.is_staff or self.tolovlar.filter(user=user, holat=Tolov.Holat.TASDIQLANGAN).exists()


class Olympiad(models.Model):
    class Holat(models.TextChoices):
        TAYYORLANMOQDA = "draft", "Hali ochilmagan"
        BOSHLANGAN = "started", "Ochiq"
        TUGAGAN = "finished", "Yakunlangan"

    nomi = models.CharField("Nomi", max_length=200)
    tavsif = models.TextField("Tavsif", blank=True)
    sinf = models.PositiveSmallIntegerField(
        "Sinf", choices=SINFLAR, null=True, blank=True,
        help_text="Bo'sh qoldirilsa, barcha sinflar qatnasha oladi.",
    )
    davomiyligi = models.PositiveIntegerField(
        "Ishlash uchun vaqt (daqiqa)", default=30,
        help_text="Har bir o'quvchi testni boshlagan paytidan shuncha daqiqa ishlaydi.",
    )
    boshlanish = models.DateTimeField(
        "Ochilish vaqti", null=True, blank=True,
        help_text="Shu vaqtdan boshlab o'quvchilar o'zlariga qulay paytda testni boshlay oladi. "
                  "Bo'sh bo'lsa — olimpiada hali ochilmagan.",
    )
    deadline = models.DateTimeField(
        "Deadline (yopilish vaqti)", null=True, blank=True,
        help_text="Shu vaqtdan keyin qatnashib bo'lmaydi. Ishlayotganlarning vaqti ham shu paytda tugaydi.",
    )
    rasm = models.BinaryField("Rasm", null=True, blank=True, editable=False)
    rasm_turi = models.CharField(max_length=30, blank=True, editable=False)
    rasm_versiya = models.PositiveIntegerField(default=0, editable=False)
    is_demo = models.BooleanField(
        "Demo test", default=False,
        help_text="Demo test har doim ochiq va uni qayta-qayta ishlash mumkin.",
    )
    elon_qilingan = models.BooleanField(
        "Bosh sahifada ko'rsatish", default=False,
        help_text="Belgilansa, o'quvchilar olimpiadani bosh sahifada ko'radi.",
    )
    natijani_korsatish = models.BooleanField("Natijani o'quvchiga darhol ko'rsatish", default=True)
    narx = models.PositiveIntegerField(
        "Qatnashish narxi (so'm)", default=0,
        help_text="0 bo'lsa — bepul. Narx bo'lsa, o'quvchi chek yuboradi va admin tasdiqlagach test ochiladi.",
    )
    monitoring = models.BooleanField(
        "Monitoring testi", default=False,
        help_text="Olimpiada emas, bilimni tekshirish testi: o'quvchi testni tugatishi bilan o'rnini ko'radi va "
                  "baliga qarab sertifikat oladi. Diplom berilmaydi, umumiy reytingga qo'shilmaydi.",
    )
    fan = models.CharField("Fan", max_length=20, blank=True, choices=[(k, n) for k, n, _ in BAZA_FANLARI])
    paket = models.ForeignKey(
        Paket, on_delete=models.CASCADE, null=True, blank=True, related_name="testlar", verbose_name="Testlar bazasi",
        help_text="Testlar bazasidagi test: to'lov paket bo'yicha olinadi, muddati yo'q, qayta ishlash mumkin.",
    )
    yaratilgan = models.DateTimeField("Yaratilgan", auto_now_add=True)
    # Qaysi deadline bo'yicha diplomlar e'lon qilingan (deadline uzaytirilsa, tugagach qaytadan e'lon qilinadi)
    diplom_deadline = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        verbose_name = "Olimpiada"
        verbose_name_plural = "Olimpiadalar"
        ordering = ["-yaratilgan"]
        permissions = [("boshqarish_olympiad", "Olimpiadani ocha va yopa oladi")]

    def __str__(self):
        return self.nomi

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.boshlanish and self.deadline and self.deadline <= self.boshlanish:
            raise ValidationError({"deadline": "Deadline ochilish vaqtidan keyin bo'lishi kerak."})
        if self.boshlanish and not self.deadline and not self.is_demo and not self.paket_id:
            raise ValidationError({"deadline": "Ochilish vaqti belgilangan bo'lsa, deadline ham kerak."})

    @property
    def joriy_holat(self):
        if self.is_demo:
            return self.Holat.BOSHLANGAN
        now = timezone.now()
        if not self.boshlanish or now < self.boshlanish:
            return self.Holat.TAYYORLANMOQDA
        if self.deadline and now >= self.deadline:
            return self.Holat.TUGAGAN
        return self.Holat.BOSHLANGAN

    @property
    def joriy_holat_nomi(self):
        return self.Holat(self.joriy_holat).label

    @property
    def faolmi(self):
        return self.joriy_holat == self.Holat.BOSHLANGAN

    @property
    def deadlinegacha_daqiqa(self):
        """Deadline'gacha qolgan to'liq daqiqalar (ochiq olimpiada uchun)."""
        if self.is_demo or not self.deadline:
            return None
        return max(0, int((self.deadline - timezone.now()).total_seconds() // 60))

    def ochish(self):
        """Admin «hozir ochish» bosganda."""
        now = timezone.now()
        if not self.boshlanish or self.boshlanish > now:
            self.boshlanish = now
        self.elon_qilingan = True
        self.save(update_fields=["boshlanish", "elon_qilingan"])

    def yopish(self):
        """Admin «hozir yopish» bosganda: deadline hozirga suriladi, ishlayotganlar yakunlanadi."""
        self.deadline = timezone.now()
        if not self.boshlanish:
            self.boshlanish = self.deadline
        self.save(update_fields=["boshlanish", "deadline"])
        self.vaqti_tugaganlarni_yakunlash()

    def vaqti_tugaganlarni_yakunlash(self):
        for u in self.urinishlar.filter(yakunlangan__isnull=True).select_related("olympiad"):
            if u.vaqt_tugadimi:
                u.yakunlash()

    @classmethod
    def diplomlarni_elon_qilish(cls):
        """Deadline'i tugagan monitoring testlarining diplom egalariga bildirishnoma yuboradi (har testga bir marta).

        Alohida jadval (cron) yo'q: kabinet, bosh sahifa, natija va sertifikat ochilganda chaqiriladi.
        """
        # Vaqt tugaganda avtomatik yuborilgan oxirgi formalar ham ulgurishi uchun 1 daqiqa kutamiz
        kutayotganlar = cls.objects.filter(monitoring=True, deadline__lte=timezone.now() - timedelta(minutes=1)) \
            .filter(models.Q(diplom_deadline__isnull=True) | ~models.Q(diplom_deadline=models.F("deadline")))
        for o in kutayotganlar.defer("rasm"):
            with transaction.atomic():
                # Ikki so'rov bir vaqtda kelsa, faqat bittasi e'lon qiladi
                if not cls.objects.filter(pk=o.pk).filter(
                    models.Q(diplom_deadline__isnull=True) | ~models.Q(diplom_deadline=o.deadline)
                ).update(diplom_deadline=o.deadline):
                    continue
                o.vaqti_tugaganlarni_yakunlash()
                Bildirishnoma.objects.filter(urinish__olympiad=o).delete()
                urinishlar = o.urinishlar.filter(yakunlangan__isnull=False).select_related("user", "olympiad")
                Bildirishnoma.objects.bulk_create([
                    Bildirishnoma(user=a.user, urinish=a, matn=(
                        f"Tabriklaymiz! Siz «{o.nomi}» testida {a.ball} ball to'plab, "
                        f"{a.diplom_darajasi}-darajali diplom bilan taqdirlandingiz."))
                    for a in urinishlar if a.diplom_darajasi
                ])

    @property
    def tur_nomi(self):
        """Matnlarda ishlatiladi: «olimpiada»da / «test»da."""
        return "test" if self.monitoring else "olimpiada"

    @property
    def pullikmi(self):
        return self.narx > 0 and not self.is_demo

    @property
    def narx_matn(self):
        return f"{self.narx:,}".replace(",", " ")

    def sinfi_mosmi(self, user):
        """Shu sinf o'quvchisi qatnasha oladimi (sinfsiz olimpiada — hammaga, adminlarga cheklov yo'q)."""
        return not self.sinf or user.is_staff or user.sinf == self.sinf

    def tolov_qilganmi(self, user):
        if self.paket_id:
            return self.paket.ochiqmi(user)
        if not self.pullikmi or user.is_staff:
            return True
        return self.tolovlar.filter(user=user, holat=Tolov.Holat.TASDIQLANGAN).exists()

    def demo_fondi(self, user):
        """Demo savollari fondi (50 tagacha): demoning o'z savollari + shu fandan muddati tugagan testlar savollari.
        O'quvchiga o'z sinfiniki chiqadi. Hali sotilayotgan testlarning savollari fondga tushmaydi."""
        oz = list(self.savollar.values_list("pk", flat=True))
        if not self.fan:
            return oz
        eski = Question.objects.filter(
            Q(olympiad__monitoring=True, olympiad__paket__isnull=True, olympiad__deadline__lte=timezone.now())
            | Q(olympiad__is_demo=True, olympiad__elon_qilingan=False),  # yashirin «Demo fondi» savollari
            olympiad__fan=self.fan,
        )
        if user.sinf:
            eski = eski.filter(olympiad__sinf=user.sinf)
        ids = sorted(eski.values_list("pk", flat=True))
        random.Random(self.pk).shuffle(ids)  # fond tarkibi doimiy, faqat undan tanlash tasodifiy
        return oz + ids[:max(0, DEMO_FOND_HAJMI - len(oz))]

    def jami_ball(self):
        return self.savollar.aggregate(j=models.Sum("ball"))["j"] or 0


class Question(models.Model):
    olympiad = models.ForeignKey(Olympiad, on_delete=models.CASCADE, related_name="savollar", verbose_name="Olimpiada")
    tartib = models.PositiveIntegerField("Tartib raqami", default=0)
    matn = models.TextField("Savol matni")
    variant_a = models.CharField("A variant", max_length=300)
    variant_b = models.CharField("B variant", max_length=300)
    variant_c = models.CharField("C variant", max_length=300)
    variant_d = models.CharField("D variant", max_length=300)
    togri = models.CharField("To'g'ri javob", max_length=1, choices=VARIANTLAR)
    ball = models.PositiveIntegerField("Ball", default=1)
    rasm = models.BinaryField("Rasm", null=True, blank=True, editable=False)
    rasm_turi = models.CharField(max_length=30, blank=True, editable=False)
    rasm_versiya = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"
        ordering = ["tartib", "id"]
        permissions = [("ball_belgilash", "Savollarga ball belgilay oladi")]

    def __str__(self):
        return self.matn[:60]

    def variantlar(self):
        return [("A", self.variant_a), ("B", self.variant_b), ("C", self.variant_c), ("D", self.variant_d)]

    def variant_matni(self, harf):
        return dict(self.variantlar()).get(harf, "")


class AsosiyManager(models.Manager):
    """Faqat asosiy (1-) urinishlar: reyting, o'rin, sertifikat va statistikaga qayta ishlashlar aralashmaydi."""
    def get_queryset(self):
        return super().get_queryset().filter(asosiy=True)


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="urinishlar", verbose_name="O'quvchi")
    olympiad = models.ForeignKey(Olympiad, on_delete=models.CASCADE, related_name="urinishlar", verbose_name="Olimpiada")
    boshlangan = models.DateTimeField("Boshlagan", auto_now_add=True)
    yakunlangan = models.DateTimeField("Yakunlagan", null=True, blank=True)
    ball = models.PositiveIntegerField("Ball", default=0)
    togri_soni = models.PositiveIntegerField("To'g'ri javoblar", default=0)
    asosiy = models.BooleanField("Asosiy (1-) natija", default=True, db_default=True, editable=False)
    savol_idlar = models.JSONField(null=True, blank=True, editable=False)  # demo: shu urinishga tushgan savollar

    objects = AsosiyManager()
    hammasi = models.Manager()  # qayta ishlashlar bilan birga

    class Meta:
        verbose_name = "Natija"
        verbose_name_plural = "Natijalar"
        ordering = ["-ball", "yakunlangan"]
        # Bitta asosiy urinish va (testlar bazasida) ko'pi bilan bitta qayta ishlash saqlanadi
        constraints = [models.UniqueConstraint(fields=["user", "olympiad", "asosiy"], name="bir_olimpiadaga_bir_urinish")]

    def __str__(self):
        return f"{self.user} — {self.olympiad}"

    @property
    def tugash_vaqti(self):
        """Har kim o'zi boshlagan paytdan hisoblanadi, lekin deadline'dan oshmaydi."""
        tugash = self.boshlangan + timedelta(minutes=self.olympiad.davomiyligi)
        deadline = self.olympiad.deadline
        if not self.olympiad.is_demo and deadline and deadline < tugash:
            return deadline
        return tugash

    def savollar(self):
        """Shu urinishning savollari: demoda tasodifiy tanlanganlari, qolganlarida testning hamma savoli."""
        if not self.savol_idlar:
            return list(self.olympiad.savollar.defer("rasm"))
        topilgan = Question.objects.defer("rasm").in_bulk(self.savol_idlar)
        savollar = [topilgan[pk] for pk in self.savol_idlar if pk in topilgan]
        for s in savollar:
            s.ball = 100 // len(savollar)  # demo ham 100 ballik
        return savollar

    @property
    def yakunlanganmi(self):
        return self.yakunlangan is not None

    @property
    def vaqt_tugadimi(self):
        return timezone.now() >= self.tugash_vaqti

    @property
    def orin(self):
        """Olimpiadadagi o'rni (bir xil ball — bir xil o'rin)."""
        if not self.yakunlangan:
            return None
        return Attempt.objects.filter(olympiad_id=self.olympiad_id, yakunlangan__isnull=False,
                                      user__rol=User.Rol.OQUVCHI, ball__gt=self.ball).count() + 1

    @property
    def sertifikat_bormi(self):
        """Olimpiadada — deadline'dan keyin, monitoring testida — test tugashi bilanoq beriladi.
        Testlar bazasida faqat 1-natijaga beriladi."""
        if not self.asosiy:
            return False
        if self.olympiad.monitoring:
            return self.yakunlanganmi and self.olympiad.natijani_korsatish
        return (self.yakunlanganmi and not self.olympiad.is_demo
                and self.olympiad.joriy_holat == Olympiad.Holat.TUGAGAN)

    @property
    def diplommi(self):
        if self.olympiad.monitoring:
            return self.diplom_darajasi is not None
        return self.sertifikat_bormi and self.ball > 0 and self.orin <= 3

    @cached_property
    def diplom_darajasi(self):
        """Monitoring testida deadline'dan keyin: eng yuqori ball — 1, undan keyingi ball — 2, keyingisi — 3-daraja.
        Bir xil ball olganlarning hammasi bir xil darajali diplom oladi. DIPLOM_ENG_KAM_BALL dan past ballga diplom yo'q."""
        if not (self.olympiad.monitoring and self.sertifikat_bormi and self.ball > 0
                and self.olympiad.joriy_holat == Olympiad.Holat.TUGAGAN
                and self.user.rol == User.Rol.OQUVCHI and not self.user.is_staff):
            return None
        if self.ball * 100 < DIPLOM_ENG_KAM_BALL * self.olympiad.jami_ball():
            return None
        yuqori_ballar = Attempt.objects.filter(
            olympiad_id=self.olympiad_id, yakunlangan__isnull=False, ball__gt=self.ball,
            user__rol=User.Rol.OQUVCHI, user__is_staff=False,
        ).order_by().values("ball").distinct().count()
        return yuqori_ballar + 1 if yuqori_ballar < 3 else None

    @property
    def daraja(self):
        """Monitoring sertifikatidagi daraja — to'plangan ball foiziga qarab (past ballda bo'sh)."""
        foiz = self.ball * 100 / (self.olympiad.jami_ball() or 1)
        for chegara, nom in DARAJALAR:
            if foiz >= chegara:
                return nom
        return ""

    def orin_statistikasi(self):
        """Faqat shu testni yakunlagan o'quvchilar orasidagi o'rni (bir xil ball — bir xil o'rin)."""
        self.olympiad.vaqti_tugaganlarni_yakunlash()
        boshqalar = Attempt.objects.filter(
            olympiad_id=self.olympiad_id, yakunlangan__isnull=False,
            user__rol=User.Rol.OQUVCHI, user__is_staff=False,
        ).exclude(pk=self.pk)
        ballar = [*boshqalar.values_list("ball", flat=True), self.ball]
        return {
            "orin": sum(b > self.ball for b in ballar) + 1,
            "jami": len(ballar),
            "ortda": sum(b < self.ball for b in ballar),
            "ortacha": round(sum(ballar) / len(ballar), 1),
            "eng_yuqori": max(ballar),
        }

    def yakunlash(self):
        with transaction.atomic():
            urinish = Attempt.hammasi.select_for_update().get(pk=self.pk)
            if urinish.yakunlangan:
                self.refresh_from_db()
                return
            ball = togri = 0
            javoblar = dict(urinish.javoblar.values_list("question_id", "tanlangan"))
            for s in urinish.savollar():
                if javoblar.get(s.pk) == s.togri:
                    ball += s.ball
                    togri += 1
            urinish.ball, urinish.togri_soni, urinish.yakunlangan = ball, togri, timezone.now()
            urinish.save(update_fields=["ball", "togri_soni", "yakunlangan"])
        self.refresh_from_db()


class Bildirishnoma(models.Model):
    """O'quvchining kabinetida ko'rinadigan xabar (hozircha faqat diplom haqida)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bildirishnomalar", verbose_name="Kimga")
    urinish = models.ForeignKey(Attempt, on_delete=models.CASCADE, null=True, blank=True, related_name="bildirishnomalar", verbose_name="Natija")
    matn = models.CharField("Matn", max_length=500)
    oqilgan = models.BooleanField("O'qilgan", default=False)
    yaratilgan = models.DateTimeField("Yuborilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Bildirishnoma"
        verbose_name_plural = "Bildirishnomalar"
        ordering = ["-yaratilgan", "-id"]

    def __str__(self):
        return self.matn[:60]


class Answer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="javoblar", verbose_name="Urinish")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="javoblar", verbose_name="Savol")
    tanlangan = models.CharField("Tanlangan javob", max_length=1, choices=VARIANTLAR)

    class Meta:
        verbose_name = "Javob"
        verbose_name_plural = "Javoblar"
        constraints = [models.UniqueConstraint(fields=["attempt", "question"], name="har_savolga_bir_javob")]


class Tolov(models.Model):
    """Qo'lda to'lov: o'quvchi kartaga pul o'tkazib, chek rasmini yuklaydi, admin tasdiqlaydi."""
    class Holat(models.TextChoices):
        KUTILMOQDA = "kutilmoqda", "Tekshirilmoqda"
        TASDIQLANGAN = "tasdiqlangan", "Tasdiqlangan"
        RAD = "rad", "Rad etilgan"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tolovlar", verbose_name="O'quvchi")
    olympiad = models.ForeignKey(Olympiad, on_delete=models.CASCADE, related_name="tolovlar", verbose_name="Olimpiada",
                                 null=True, blank=True)
    paket = models.ForeignKey(Paket, on_delete=models.CASCADE, related_name="tolovlar", verbose_name="Testlar bazasi",
                              null=True, blank=True)
    summa = models.PositiveIntegerField("Summa (so'm)")
    chek = models.BinaryField("Chek", editable=False)
    chek_turi = models.CharField(max_length=30, editable=False)
    holat = models.CharField("Holat", max_length=12, choices=Holat.choices, default=Holat.KUTILMOQDA)
    yuborilgan = models.DateTimeField("Yuborilgan", auto_now_add=True)
    tekshirilgan = models.DateTimeField("Tekshirilgan", null=True, blank=True)
    tekshirgan = models.CharField("Kim tekshirdi", max_length=150, blank=True)
    telegram_xabar = models.CharField(max_length=60, blank=True, editable=False)

    class Meta:
        verbose_name = "To'lov"
        verbose_name_plural = "To'lovlar"
        ordering = ["-yuborilgan"]
        constraints = [
            models.UniqueConstraint(fields=["user", "olympiad"], name="bir_olimpiadaga_bir_tolov"),
            models.UniqueConstraint(fields=["user", "paket"], name="bir_paketga_bir_tolov"),
        ]

    def __str__(self):
        return f"{self.user} — {self.nima_uchun} ({self.get_holat_display()})"

    @property
    def nima_uchun(self):
        return self.paket.nomi if self.paket_id else str(self.olympiad)

    def belgilash(self, holat, kim):
        """Tasdiqlash yoki rad etish. Allaqachon tekshirilgan bo'lsa ham holatni almashtirish mumkin."""
        self.holat = holat
        self.tekshirilgan = timezone.now()
        self.tekshirgan = kim[:150]
        self.save(update_fields=["holat", "tekshirilgan", "tekshirgan"])
