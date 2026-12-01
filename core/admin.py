from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Answer, Attempt, Material, Olympiad, Question, TeacherRequest, User, Video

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


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ("tartib", "matn", ("variant_a", "variant_b"), ("variant_c", "variant_d"), "togri", "ball")

    def get_readonly_fields(self, request, obj=None):
        if not request.user.has_perm("core.ball_belgilash"):
            return ("ball",)
        return ()


@admin.register(Olympiad)
class OlympiadAdmin(admin.ModelAdmin):
    list_display = ("nomi", "sinf", "holat_korinishi", "savollar_soni", "jami_ball", "davomiyligi", "elon_qilingan", "is_demo")
    list_filter = ("holat", "sinf", "is_demo")
    search_fields = ("nomi",)
    readonly_fields = ("holat", "boshlangan_vaqt")
    inlines = [QuestionInline]
    actions = ["boshlash", "tugatish"]

    @admin.display(description="Holat")
    def holat_korinishi(self, obj):
        return obj.Holat(obj.joriy_holat).label

    @admin.display(description="Savollar soni")
    def savollar_soni(self, obj):
        return obj.savollar.count()

    @admin.display(description="Jami ball")
    def jami_ball(self, obj):
        return obj.jami_ball()

    def has_boshqarish_permission(self, request):
        return request.user.has_perm("core.boshqarish_olympiad")

    @admin.action(description="▶ Tanlangan olimpiadani BOSHLASH (hamma uchun)", permissions=["boshqarish"])
    def boshlash(self, request, queryset):
        for o in queryset:
            if o.is_demo:
                self.message_user(request, f"«{o}» demo test — uni boshlash shart emas.", messages.WARNING)
            elif not o.savollar.exists():
                self.message_user(request, f"«{o}»da savollar yo'q, boshlab bo'lmaydi.", messages.ERROR)
            elif o.joriy_holat == Olympiad.Holat.BOSHLANGAN:
                self.message_user(request, f"«{o}» allaqachon boshlangan.", messages.WARNING)
            else:
                if not o.elon_qilingan:
                    o.elon_qilingan = True
                    o.save(update_fields=["elon_qilingan"])
                o.boshlash()
                self.message_user(request, f"«{o}» boshlandi! {o.davomiyligi} daqiqadan keyin avtomatik tugaydi.", messages.SUCCESS)

    @admin.action(description="■ Tanlangan olimpiadani TUGATISH", permissions=["boshqarish"])
    def tugatish(self, request, queryset):
        for o in queryset.exclude(is_demo=True):
            o.tugatish()
            for u in o.urinishlar.filter(yakunlangan__isnull=True):
                u.yakunlash()
            self.message_user(request, f"«{o}» tugatildi.", messages.SUCCESS)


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
    list_display = ("nomi", "yonalish", "sinf", "faol", "yaratilgan")
    list_filter = ("yonalish", "sinf", "faol")
    search_fields = ("nomi", "tavsif")
    list_editable = ("faol",)
