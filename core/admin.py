from django import forms
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html

from . import telegram
from .models import Answer, Attempt, Material, Olympiad, Paket, Question, TeacherRequest, Tolov, User, Video

admin.site.site_header = "Olimpiada boshqaruvi"
admin.site.site_title = "Olimpiada admin"
admin.site.index_title = "Boshqaruv paneli"


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "first_name", "last_name", "rol", "sinf", "maktab", "oqituvchi", "is_staff", "is_superuser")
    list_filter = ("rol", "is_staff", "is_superuser", "sinf")
    search_fields = ("username", "first_name", "last_name", "maktab", "telefon")
    autocomplete_fields = ("oqituvchi",)
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("O'quvchi / o'qituvchi ma'lumotlari", {"fields": ("rol", "sinf", "maktab", "hudud", "telefon", "fan", "oqituvchi")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "description": "Yangi admin qo'shish: login va parolni kiriting, saqlagach «Xodim holati» belgisini qo'yib, "
                           "guruh (masalan «Savol tuzuvchi») yoki alohida huquqlarni tanlang.",
            "fields": ("username", "password1", "password2", "first_name", "last_name"),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # Faqat asosiy admin (superuser) boshqalarga huquq bera oladi.
        ro = list(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser:
            ro += ["is_staff", "is_superuser", "groups", "user_permissions"]
        return ro

    def has_change_permission(self, request, obj=None):
        # Oddiy admin asosiy adminning ma'lumotini (parolini) o'zgartira olmaydi.
        if obj is not None and obj.is_superuser and not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.is_superuser and not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)


RASM_TURLARI = {b"\xff\xd8\xff": "image/jpeg", b"\x89PNG": "image/png", b"GIF8": "image/gif"}
RASM_MAX = 2 * 1024 * 1024  # 2 MB


def _rasm_turi(bosh):
    for imzo, tur in RASM_TURLARI.items():
        if bosh.startswith(imzo):
            return tur
    if bosh[:4] == b"RIFF" and bosh[8:12] == b"WEBP":
        return "image/webp"
    return None


class RasmFormMixin(forms.Form):
    """Rasmni bazaga (BinaryField) yuklash: olimpiada va savol formalari uchun umumiy."""
    rasm_fayl = forms.FileField(
        label="Rasm yuklash", required=False,
        help_text="JPG, PNG, WEBP yoki GIF, 2 MB gacha. Rasm bazada saqlanadi, o'chib ketmaydi.",
    )
    rasmni_ochirish = forms.BooleanField(label="Rasmni o'chirish", required=False)

    def clean_rasm_fayl(self):
        f = self.cleaned_data.get("rasm_fayl")
        if not f:
            return f
        if f.size > RASM_MAX:
            raise forms.ValidationError("Rasm 2 MB dan katta. Kichikroq rasm tanlang.")
        bosh = f.read(16)
        f.seek(0)
        tur = _rasm_turi(bosh)
        if not tur:
            raise forms.ValidationError("Faqat JPG, PNG, WEBP yoki GIF rasm yuklash mumkin.")
        f.rasm_turi = tur
        return f

    def has_changed(self):
        # Faqat rasm tanlangan bo'lsa ham forma o'zgargan hisoblanadi
        return super().has_changed() or bool(self.files)

    def save(self, commit=True):
        o = super().save(commit=False)
        f = self.cleaned_data.get("rasm_fayl")
        if f:
            o.rasm, o.rasm_turi = f.read(), f.rasm_turi
            o.rasm_versiya += 1
        elif self.cleaned_data.get("rasmni_ochirish"):
            o.rasm, o.rasm_turi = None, ""
            o.rasm_versiya += 1
        if commit:
            o.save()
            self.save_m2m()
        return o


class OlympiadForm(RasmFormMixin, forms.ModelForm):
    class Meta:
        model = Olympiad
        fields = "__all__"


class QuestionForm(RasmFormMixin, forms.ModelForm):
    class Meta:
        model = Question
        fields = "__all__"


class QuestionInline(admin.StackedInline):
    model = Question
    form = QuestionForm
    extra = 1
    fields = ("tartib", "matn", ("rasm_korinishi", "rasm_fayl", "rasmni_ochirish"),
              ("variant_a", "variant_b"), ("variant_c", "variant_d"), "togri", "ball")

    def get_queryset(self, request):
        return super().get_queryset(request).defer("rasm")

    def get_readonly_fields(self, request, obj=None):
        ro = ("rasm_korinishi",)
        if not request.user.has_perm("core.ball_belgilash"):
            ro += ("ball",)
        return ro

    @admin.display(description="Rasm")
    def rasm_korinishi(self, obj):
        if obj and obj.pk and obj.rasm_turi:
            return format_html('<img src="{}" style="max-width:240px;max-height:160px;border-radius:6px">',
                               reverse("savol_rasm", args=[obj.pk]) + f"?v={obj.rasm_versiya}")
        return "Rasm yo'q"


@admin.register(Olympiad)
class OlympiadAdmin(admin.ModelAdmin):
    form = OlympiadForm
    list_display = ("nomi", "sinf", "narx", "holat_korinishi", "boshlanish", "deadline", "savollar_soni", "jami_ball",
                    "davomiyligi", "elon_qilingan", "is_demo")
    list_filter = ("sinf", "fan", "monitoring", "is_demo", ("paket", admin.EmptyFieldListFilter))
    search_fields = ("nomi",)
    inlines = [QuestionInline]
    actions = ["ochish", "yopish"]
    fieldsets = (
        (None, {"fields": ("nomi", "tavsif", ("sinf", "fan"), "paket", "narx", "is_demo", "monitoring", "elon_qilingan", "natijani_korsatish")}),
        ("Rasm", {"fields": ("rasm_korinishi", "rasm_fayl", "rasmni_ochirish")}),
        ("Vaqt", {
            "description": "O'quvchilar ochilish vaqti bilan deadline orasida, o'zlariga qulay paytda testni boshlaydi. "
                           "Har kimga «ishlash uchun vaqt» beriladi, lekin deadline'dan oshmaydi.",
            "fields": ("davomiyligi", ("boshlanish", "deadline")),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        ro = ["rasm_korinishi"]
        if not request.user.has_perm("core.boshqarish_olympiad"):
            ro += ["boshlanish", "deadline"]
        return ro

    def get_list_display(self, request):
        ld = list(super().get_list_display(request))
        if request.user.has_perm("core.view_attempt"):
            ld.insert(1, "statistika_havola")
        return ld

    def get_urls(self):
        return [
            path("<int:pk>/statistika/", self.admin_site.admin_view(self.statistika_view), name="core_olympiad_statistika"),
        ] + super().get_urls()

    @admin.display(description="Rasm")
    def rasm_korinishi(self, obj):
        if obj and obj.rasm:
            return format_html('<img src="{}" style="max-width:320px;max-height:200px;border-radius:8px">',
                               reverse("olimpiada_rasm", args=[obj.pk]) + f"?v={obj.rasm_versiya}")
        return "Rasm yo'q"

    @admin.display(description="Statistika")
    def statistika_havola(self, obj):
        return format_html('<a href="{}">📊 Ko\'rish</a>', reverse("admin:core_olympiad_statistika", args=[obj.pk]))

    @admin.display(description="Holat")
    def holat_korinishi(self, obj):
        return obj.joriy_holat_nomi

    @admin.display(description="Savollar soni")
    def savollar_soni(self, obj):
        return obj.savollar.count()

    @admin.display(description="Jami ball")
    def jami_ball(self, obj):
        return obj.jami_ball()

    def has_boshqarish_permission(self, request):
        return request.user.has_perm("core.boshqarish_olympiad")

    @admin.action(description="▶ Tanlangan olimpiadani hozir OCHISH", permissions=["boshqarish"])
    def ochish(self, request, queryset):
        for o in queryset:
            if o.is_demo:
                self.message_user(request, f"«{o}» demo test — u doim ochiq.", messages.WARNING)
            elif not o.savollar.exists():
                self.message_user(request, f"«{o}»da savollar yo'q, ochib bo'lmaydi.", messages.ERROR)
            elif not o.deadline or o.deadline <= timezone.now():
                self.message_user(request, f"«{o}» uchun avval kelajakdagi deadline belgilang.", messages.ERROR)
            elif o.faolmi:
                self.message_user(request, f"«{o}» allaqachon ochiq.", messages.WARNING)
            else:
                o.ochish()
                self.message_user(request, f"«{o}» ochildi! Deadline: {timezone.localtime(o.deadline):%d.%m.%Y %H:%M}.",
                                  messages.SUCCESS)

    @admin.action(description="■ Tanlangan olimpiadani hozir YOPISH", permissions=["boshqarish"])
    def yopish(self, request, queryset):
        for o in queryset.exclude(is_demo=True):
            o.yopish()
            self.message_user(request, f"«{o}» yopildi.", messages.SUCCESS)

    def statistika_view(self, request, pk):
        if not request.user.has_perm("core.view_attempt"):
            raise PermissionDenied
        o = get_object_or_404(Olympiad, pk=pk)
        o.vaqti_tugaganlarni_yakunlash()
        ctx = {**self.admin_site.each_context(request), "opts": self.model._meta, "o": o,
               "title": f"Statistika: {o.nomi}", **statistika(o)}
        return TemplateResponse(request, "admin/core/olympiad/statistika.html", ctx)


def statistika(o):
    """Admin uchun olimpiada statistikasi."""
    urinishlar = o.urinishlar.select_related("user")
    savollar = list(o.savollar.defer("rasm"))
    jami_ball = sum(s.ball for s in savollar) or 1
    yakunlangan = [u for u in urinishlar if u.yakunlangan]
    ballar = [u.ball for u in yakunlangan]

    # Ball taqsimoti (foizda)
    oraliqlar = [(0, 20), (20, 40), (40, 60), (60, 80), (80, 101)]
    taqsimot = []
    for a, b in oraliqlar:
        n = sum(1 for x in ballar if a <= x * 100 / jami_ball < b)
        taqsimot.append({"nom": f"{a}–{min(b, 100)}%", "soni": n,
                         "foiz": round(n * 100 / len(ballar)) if ballar else 0})

    # Savollar bo'yicha
    javoblar = Answer.objects.filter(attempt__olympiad=o, attempt__asosiy=True, attempt__yakunlangan__isnull=False)
    hisob = {}
    for qid, v, n in javoblar.values_list("question_id", "tanlangan").annotate(n=Count("id")):
        hisob.setdefault(qid, {})[v] = n
    savol_stat = []
    for i, s in enumerate(savollar, 1):
        h = hisob.get(s.id, {})
        togri = h.get(s.togri, 0)
        n = len(yakunlangan)
        savol_stat.append({
            "raqam": i, "savol": s, "togri": togri, "javobsiz": n - sum(h.values()),
            "foiz": round(togri * 100 / n) if n else 0,
            "variantlar": [(k, h.get(k, 0), k == s.togri) for k in "ABCD"],
        })

    sarflangan = [(u.yakunlangan - u.boshlangan).total_seconds() / 60 for u in yakunlangan]
    sinflar = (o.urinishlar.filter(yakunlangan__isnull=False)
               .values("user__sinf").annotate(soni=Count("id"), ortacha=Avg("ball")).order_by("user__sinf"))
    maktablar = (o.urinishlar.filter(yakunlangan__isnull=False).exclude(user__maktab="")
                 .values("user__maktab").annotate(soni=Count("id"), ortacha=Avg("ball")).order_by("-ortacha")[:10])
    return {
        "qatnashchilar": len(urinishlar),
        "yakunlaganlar": len(yakunlangan),
        "jarayonda": len(urinishlar) - len(yakunlangan),
        "ortacha": round(sum(ballar) / len(ballar), 1) if ballar else 0,
        "eng_yuqori": max(ballar, default=0),
        "eng_past": min(ballar, default=0),
        "jami_ball": sum(s.ball for s in savollar),
        "savollar_soni": len(savollar),
        "ortacha_vaqt": round(sum(sarflangan) / len(sarflangan), 1) if sarflangan else 0,
        "taqsimot": taqsimot,
        "savol_stat": savol_stat,
        "sinflar": sinflar,
        "maktablar": maktablar,
        "top": sorted(yakunlangan, key=lambda u: (-u.ball, u.yakunlangan - u.boshlangan))[:10],
    }


@admin.register(Paket)
class PaketAdmin(admin.ModelAdmin):
    list_display = ("__str__", "sinf", "narx", "fanlar_soni", "sotilgan")
    list_filter = ("sinf",)
    fields = (("sinf", "raqam"), ("belgi", "mavzu"), "narx")

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _fan=Count("testlar", distinct=True),
            _sotilgan=Count("tolovlar", distinct=True, filter=Q(tolovlar__holat=Tolov.Holat.TASDIQLANGAN)))

    @admin.display(description="Tayyor fanlar")
    def fanlar_soni(self, obj):
        return obj._fan

    @admin.display(description="Sotilgan")
    def sotilgan(self, obj):
        return obj._sotilgan


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    fields = ("question", "tanlangan", "togri_javob")
    readonly_fields = fields
    can_delete = False

    @admin.display(description="To'g'ri javob")
    def togri_javob(self, obj):
        return obj.question.togri

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "sinf", "maktab", "olympiad", "ball", "togri_soni", "boshlangan", "yakunlangan")
    list_filter = ("olympiad", "user__sinf")
    search_fields = ("user__first_name", "user__last_name", "user__username", "user__maktab")
    readonly_fields = ("user", "olympiad", "boshlangan", "yakunlangan", "ball", "togri_soni")
    inlines = [AnswerInline]

    @admin.display(description="Sinf")
    def sinf(self, obj):
        return obj.user.get_sinf_display()

    @admin.display(description="Maktab")
    def maktab(self, obj):
        return obj.user.maktab

    def has_add_permission(self, request):
        return False


@admin.register(TeacherRequest)
class TeacherRequestAdmin(admin.ModelAdmin):
    list_display = ("oquvchi", "oqituvchi", "holat", "yaratilgan", "javob_vaqti")
    list_filter = ("holat",)
    search_fields = ("oquvchi__first_name", "oquvchi__last_name", "oqituvchi__first_name", "oqituvchi__last_name")
    readonly_fields = ("oquvchi", "oqituvchi", "yaratilgan", "javob_vaqti")

    def has_add_permission(self, request):
        return False


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("nomi", "tur", "sinf", "fan", "faol", "yaratilgan")
    list_filter = ("tur", "sinf", "faol")
    search_fields = ("nomi", "fan", "tavsif")
    list_editable = ("faol",)
    fields = ("tur", "nomi", ("sinf", "fan"), "tavsif", "matn", "havola", "faol")


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("nomi", "yonalish", "fan", "sinf", "faol", "yaratilgan")
    list_filter = ("yonalish", "fan", "sinf", "faol")
    fields = ("yonalish", "fan", "nomi", "youtube", "tavsif", "sinf", "faol")
    search_fields = ("nomi", "tavsif")
    list_editable = ("faol",)


@admin.register(Tolov)
class TolovAdmin(admin.ModelAdmin):
    list_display = ("user", "telefon", "nima_uchun", "summa", "holat", "yuborilgan", "tekshirgan", "chek_havola")
    list_filter = ("holat", "paket", "olympiad")
    search_fields = ("user__first_name", "user__last_name", "user__username", "user__telefon")
    readonly_fields = ("user", "nima_uchun", "summa", "yuborilgan", "tekshirilgan", "tekshirgan", "chek_korinishi")
    fields = ("user", "nima_uchun", "summa", "holat", "yuborilgan", "tekshirilgan", "tekshirgan", "chek_korinishi")
    actions = ["tasdiqlash", "rad_etish", "telegramga_yuborish"]

    def get_queryset(self, request):
        return super().get_queryset(request).defer("chek").select_related("user", "olympiad", "paket")

    def has_add_permission(self, request):
        return False

    @admin.display(description="Nima uchun")
    def nima_uchun(self, obj):
        return obj.nima_uchun

    @admin.display(description="Telefon")
    def telefon(self, obj):
        return obj.user.telefon

    @admin.display(description="Chek")
    def chek_havola(self, obj):
        return format_html('<a href="{}" target="_blank">🧾 Ochish</a>', reverse("tolov_chek", args=[obj.pk]))

    @admin.display(description="Chek")
    def chek_korinishi(self, obj):
        url = reverse("tolov_chek", args=[obj.pk])
        if obj.chek_turi.startswith("image/"):
            return format_html('<a href="{0}" target="_blank"><img src="{0}" style="max-width:360px;max-height:480px;border-radius:8px"></a>', url)
        return format_html('<a href="{}" target="_blank">🧾 Chekni ochish (PDF)</a>', url)

    def save_model(self, request, obj, form, change):
        if change and "holat" in form.changed_data:
            obj.tekshirilgan, obj.tekshirgan = timezone.now(), request.user.username
        super().save_model(request, obj, form, change)
        if change and "holat" in form.changed_data:
            telegram.xabarni_yangilash(obj)

    def _belgilash(self, request, queryset, holat):
        for t in queryset:
            t.belgilash(holat, request.user.username)
            telegram.xabarni_yangilash(t)
        self.message_user(request, f"{queryset.count()} ta to'lov: {Tolov.Holat(holat).label}", messages.SUCCESS)

    @admin.action(description="✅ Tasdiqlash", permissions=["change"])
    def tasdiqlash(self, request, queryset):
        self._belgilash(request, queryset, Tolov.Holat.TASDIQLANGAN)

    @admin.action(description="❌ Rad etish", permissions=["change"])
    def rad_etish(self, request, queryset):
        self._belgilash(request, queryset, Tolov.Holat.RAD)

    @admin.action(description="📨 Telegram'ga qayta yuborish", permissions=["change"])
    def telegramga_yuborish(self, request, queryset):
        """Masalan, chat ID o'zgartirilgandan keyin cheklarni yangi chatga (guruhga) yuborish."""
        yuborildi = 0
        for t in Tolov.objects.filter(pk__in=queryset.values("pk")).select_related("user", "olympiad"):
            xato = telegram.chek_yuborish(t)
            if xato:
                self.message_user(request, f"To'lov #{t.pk} yuborilmadi: {xato}", messages.ERROR)
            else:
                yuborildi += 1
        if yuborildi:
            self.message_user(request, f"{yuborildi} ta chek Telegram'ga yuborildi.", messages.SUCCESS)
