from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models, transaction
from django.utils import timezone

SINFLAR = [(i, f"{i}-sinf") for i in range(1, 5)]
VARIANTLAR = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]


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

    def html_matnmi(self):
        return "<" in self.matn and ">" in self.matn


class Video(models.Model):
    class Yonalish(models.TextChoices):
        FAN = "fan", "Fanlar bo'yicha videodarslar"
        TAYYORGARLIK = "tayyorgarlik", "Olimpiadaga tayyorgarlik"
        MASALA = "masala", "Masalalar yechish sirlari"
        MAHORAT = "mahorat", "O'qituvchilar mahorat darslari"
        PSIXOLOGIK = "psixologik", "Psixologik va tarbiyaviy videolar"

    yonalish = models.CharField("Yo'nalish", max_length=15, choices=Yonalish.choices)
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

    @property
    def youtube_id(self):
        import re
        m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})", self.youtube)
        return m.group(1) if m else ""


class Olympiad(models.Model):
    class Holat(models.TextChoices):
        TAYYORLANMOQDA = "draft", "Tayyorlanmoqda"
        BOSHLANGAN = "started", "Boshlangan"
        TUGAGAN = "finished", "Tugagan"

    nomi = models.CharField("Nomi", max_length=200)
    tavsif = models.TextField("Tavsif", blank=True)
    sinf = models.PositiveSmallIntegerField(
        "Sinf", choices=SINFLAR, null=True, blank=True,
        help_text="Bo'sh qoldirilsa, barcha sinflar qatnasha oladi.",
    )
    davomiyligi = models.PositiveIntegerField("Davomiyligi (daqiqa)", default=30)
    is_demo = models.BooleanField(
        "Demo test", default=False,
        help_text="Demo test har doim ochiq va uni qayta-qayta ishlash mumkin. Admin boshlashi shart emas.",
    )
    elon_qilingan = models.BooleanField(
        "Bosh sahifada ko'rsatish", default=False,
        help_text="Belgilansa, o'quvchilar olimpiadani bosh sahifada ko'radi (boshlanishini kutadi).",
    )
    natijani_korsatish = models.BooleanField("Natijani o'quvchiga darhol ko'rsatish", default=True)
    holat = models.CharField("Holat", max_length=10, choices=Holat.choices, default=Holat.TAYYORLANMOQDA)
    boshlangan_vaqt = models.DateTimeField("Boshlangan vaqt", null=True, blank=True)
    yaratilgan = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Olimpiada"
        verbose_name_plural = "Olimpiadalar"
        ordering = ["-yaratilgan"]
        permissions = [("boshqarish_olympiad", "Olimpiadani boshlay va tugata oladi")]

    def __str__(self):
        return self.nomi

    @property
    def tugash_vaqti(self):
        if self.boshlangan_vaqt:
            return self.boshlangan_vaqt + timedelta(minutes=self.davomiyligi)
        return None

    @property
    def joriy_holat(self):
        """Vaqt tugagan bo'lsa, admin tugatmagan bo'lsa ham 'tugagan' deb hisoblanadi."""
        if self.is_demo:
            return self.Holat.BOSHLANGAN
        if self.holat == self.Holat.BOSHLANGAN and timezone.now() >= self.tugash_vaqti:
            return self.Holat.TUGAGAN
        return self.holat

    @property
    def joriy_holat_nomi(self):
        return self.Holat(self.joriy_holat).label

    @property
    def faolmi(self):
        return self.joriy_holat == self.Holat.BOSHLANGAN

    def boshlash(self):
        self.holat = self.Holat.BOSHLANGAN
        self.boshlangan_vaqt = timezone.now()
        self.save(update_fields=["holat", "boshlangan_vaqt"])

    def tugatish(self):
        self.holat = self.Holat.TUGAGAN
        self.save(update_fields=["holat"])

    def jami_ball(self):
        return sum(s.ball for s in self.savollar.all())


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


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="urinishlar", verbose_name="O'quvchi")
    olympiad = models.ForeignKey(Olympiad, on_delete=models.CASCADE, related_name="urinishlar", verbose_name="Olimpiada")
    boshlangan = models.DateTimeField("Boshlagan", auto_now_add=True)
    yakunlangan = models.DateTimeField("Yakunlagan", null=True, blank=True)
    ball = models.PositiveIntegerField("Ball", default=0)
    togri_soni = models.PositiveIntegerField("To'g'ri javoblar", default=0)

    class Meta:
        verbose_name = "Natija"
        verbose_name_plural = "Natijalar"
        ordering = ["-ball", "yakunlangan"]
        constraints = [models.UniqueConstraint(fields=["user", "olympiad"], name="bir_olimpiadaga_bir_urinish")]

    def __str__(self):
        return f"{self.user} — {self.olympiad}"

    @property
    def tugash_vaqti(self):
        """Haqiqiy olimpiadada hamma uchun bir xil vaqtda tugaydi; demoda har kim o'z vaqtida."""
        if self.olympiad.is_demo:
            return self.boshlangan + timedelta(minutes=self.olympiad.davomiyligi)
        return self.olympiad.tugash_vaqti

    @property
    def yakunlanganmi(self):
        return self.yakunlangan is not None

    @property
    def vaqt_tugadimi(self):
        if not self.olympiad.is_demo and self.olympiad.joriy_holat == Olympiad.Holat.TUGAGAN:
            return True
        return self.tugash_vaqti is not None and timezone.now() >= self.tugash_vaqti

    @property
    def orin(self):
        """Olimpiadadagi o'rni (bir xil ball — bir xil o'rin)."""
        if not self.yakunlangan:
            return None
        return Attempt.objects.filter(olympiad_id=self.olympiad_id, yakunlangan__isnull=False,
                                      user__rol=User.Rol.OQUVCHI, ball__gt=self.ball).count() + 1

    @property
    def sertifikat_bormi(self):
        """Sertifikat/diplom faqat haqiqiy olimpiada tugagandan keyin beriladi."""
        return (self.yakunlanganmi and not self.olympiad.is_demo
                and self.olympiad.joriy_holat == Olympiad.Holat.TUGAGAN)

    @property
    def diplommi(self):
        return self.sertifikat_bormi and self.ball > 0 and self.orin <= 3

    def yakunlash(self):
        with transaction.atomic():
            urinish = Attempt.objects.select_for_update().get(pk=self.pk)
            if urinish.yakunlangan:
                self.refresh_from_db()
                return
            ball = togri = 0
            for j in urinish.javoblar.select_related("question"):
                if j.tanlangan == j.question.togri:
                    ball += j.question.ball
                    togri += 1
            urinish.ball, urinish.togri_soni, urinish.yakunlangan = ball, togri, timezone.now()
            urinish.save(update_fields=["ball", "togri_soni", "yakunlangan"])
        self.refresh_from_db()


class Answer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="javoblar", verbose_name="Urinish")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="javoblar", verbose_name="Savol")
    tanlangan = models.CharField("Tanlangan javob", max_length=1, choices=VARIANTLAR)

    class Meta:
        verbose_name = "Javob"
        verbose_name_plural = "Javoblar"
        constraints = [models.UniqueConstraint(fields=["attempt", "question"], name="har_savolga_bir_javob")]
