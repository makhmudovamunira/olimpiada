"""Kabinet, o'qituvchi-o'quvchi bog'lanishi, materiallar, video darslar, reyting, sertifikat, to'lov."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Case, Count, F, Q, Sum, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import FANLAR, SINFLAR, Attempt, Material, Olympiad, TeacherRequest, User, Video


def _tugagan_olimpiadalar():
    """Reyting uchun faqat tugagan haqiqiy olimpiadalar hisoblanadi (monitoring testlari kirmaydi)."""
    tugaganlar = list(Olympiad.objects.filter(is_demo=False, monitoring=False, deadline__lte=timezone.now()).defer("rasm"))
    for o in tugaganlar:
        o.vaqti_tugaganlarni_yakunlash()  # deadline'da ishlab turganlarning natijasi ham hisoblansin
    return [o.id for o in tugaganlar]


# ---------------- Kabinet ----------------

@login_required
def kabinet(request):
    Olympiad.diplomlarni_elon_qilish()
    u = request.user
    ctx = {"u": u, "bildirishnomalar": list(u.bildirishnomalar.all()[:10])}
    u.bildirishnomalar.filter(oqilgan=False).update(oqilgan=True)  # ko'rildi — menyudagi 🔔 yo'qoladi
    if u.oqituvchimi:
        ctx["sorovlar"] = u.kelgan_sorovlar.filter(holat=TeacherRequest.Holat.KUTILMOQDA).select_related("oquvchi")
        tugagan = _tugagan_olimpiadalar()
        ctx["oquvchilar"] = u.oquvchilar.annotate(
            jami=Sum("urinishlar__ball", filter=Q(urinishlar__olympiad_id__in=tugagan)),
            soni=Count("urinishlar", filter=Q(urinishlar__olympiad_id__in=tugagan)),
        ).order_by("-jami", "last_name")
    else:
        ctx["kutilayotgan"] = u.yuborgan_sorovlar.filter(holat=TeacherRequest.Holat.KUTILMOQDA).select_related("oqituvchi").first()
        ctx["oxirgi_rad"] = u.yuborgan_sorovlar.filter(holat=TeacherRequest.Holat.RAD).select_related("oqituvchi").first()
        if not u.oqituvchi and not ctx["kutilayotgan"]:
            q = request.GET.get("q", "").strip()
            oqituvchilar = User.objects.filter(rol=User.Rol.OQITUVCHI, is_active=True)
            if q:
                oqituvchilar = oqituvchilar.filter(
                    Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(maktab__icontains=q) | Q(fan__icontains=q))
            elif u.maktab:
                # Avval o'z maktabidagi o'qituvchilar
                oqituvchilar = oqituvchilar.annotate(
                    ozmaktab=Case(When(maktab__iexact=u.maktab, then=Value(0)), default=Value(1))
                ).order_by("ozmaktab", "last_name")
            ctx["oqituvchilar"] = oqituvchilar[:50]
            ctx["q"] = q
    ctx["urinishlar"] = u.urinishlar.filter(olympiad__is_demo=False, yakunlangan__isnull=False).select_related("olympiad")
    return render(request, "core/kabinet.html", ctx)


@login_required
@require_POST
def oqituvchi_tanlash(request):
    u = request.user
    if u.oqituvchimi:
        raise PermissionDenied
    if u.yuborgan_sorovlar.filter(holat=TeacherRequest.Holat.KUTILMOQDA).exists():
        messages.warning(request, "Sizda javob kutilayotgan so'rov bor.")
        return redirect("kabinet")
    oqituvchi = get_object_or_404(User, pk=request.POST.get("oqituvchi"), rol=User.Rol.OQITUVCHI, is_active=True)
    TeacherRequest.objects.create(oquvchi=u, oqituvchi=oqituvchi)
    messages.success(request, f"So'rov {oqituvchi} ga yuborildi. O'qituvchi qabul qilgach, siz bog'lanasiz.")
    return redirect("kabinet")


@login_required
@require_POST
def sorovni_bekor_qilish(request):
    request.user.yuborgan_sorovlar.filter(holat=TeacherRequest.Holat.KUTILMOQDA).delete()
    messages.info(request, "So'rov bekor qilindi.")
    return redirect("kabinet")


@login_required
@require_POST
def oqituvchidan_ajralish(request):
    u = request.user
    if u.oqituvchi:
        u.oqituvchi = None
        u.save(update_fields=["oqituvchi"])
        messages.info(request, "Endi boshqa o'qituvchini tanlashingiz mumkin.")
    return redirect("kabinet")


@login_required
@require_POST
def sorovga_javob(request, pk, amal):
    sorov = get_object_or_404(TeacherRequest, pk=pk, oqituvchi=request.user, holat=TeacherRequest.Holat.KUTILMOQDA)
    if amal == "qabul":
        sorov.qabul_qilish()
        messages.success(request, f"{sorov.oquvchi} endi sizning o'quvchingiz.")
    else:
        sorov.rad_etish()
        messages.info(request, f"{sorov.oquvchi} so'rovi rad etildi.")
    return redirect("kabinet")


@login_required
@require_POST
def oquvchini_chiqarish(request, pk):
    oquvchi = get_object_or_404(User, pk=pk, oqituvchi=request.user)
    oquvchi.oqituvchi = None
    oquvchi.save(update_fields=["oqituvchi"])
    messages.info(request, f"{oquvchi} ro'yxatingizdan chiqarildi.")
    return redirect("kabinet")


# ---------------- Sertifikat / diplom ----------------

@login_required
def sertifikat(request, pk):
    Olympiad.diplomlarni_elon_qilish()
    urinish = get_object_or_404(Attempt.objects.select_related("user", "olympiad", "user__oqituvchi"), pk=pk)
    u = request.user
    if not (urinish.user_id == u.id or urinish.user.oqituvchi_id == u.id or u.is_staff):
        raise PermissionDenied
    if not urinish.sertifikat_bormi:
        messages.info(request, "Sertifikat olimpiada tugagandan keyin beriladi.")
        return redirect("kabinet")
    return render(request, "core/sertifikat.html", {"a": urinish, "jami": urinish.olympiad.jami_ball()})


# ---------------- Materiallar ----------------

def materiallar(request):
    tur = request.GET.get("tur", "")
    sinf = request.GET.get("sinf", "")
    qs = Material.objects.filter(faol=True).order_by(F("sinf").asc(nulls_first=True), "fan", "-yaratilgan")
    if tur in Material.Tur.values:
        qs = qs.filter(tur=tur)
    if sinf.isdigit():
        qs = qs.filter(Q(sinf=int(sinf)) | Q(sinf__isnull=True))
    return render(request, "core/materiallar.html", {
        "materiallar": qs, "turlar": Material.Tur.choices, "tur": tur, "sinflar": SINFLAR, "sinf": sinf,
    })


def material(request, pk):
    m = get_object_or_404(Material, pk=pk, faol=True)
    if m.slaydmi:
        return render(request, "core/slayd.html", {"m": m})
    return render(request, "core/material.html", {"m": m})


# ---------------- Video darslar ----------------

def videodarslar(request):
    yonalish = request.GET.get("yonalish", "")
    fan = request.GET.get("fan", "")
    qs = Video.objects.filter(faol=True)
    if yonalish in Video.Yonalish.values:
        qs = qs.filter(yonalish=yonalish)
    if yonalish == Video.Yonalish.FAN and fan in dict(FANLAR):
        qs = qs.filter(fan=fan)
    return render(request, "core/videodarslar.html", {
        "videolar": qs, "yonalishlar": Video.Yonalish.choices, "yonalish": yonalish,
        "fanlar": FANLAR, "fan": fan,
    })


# ---------------- Reyting ----------------

def reyting(request):
    tur = request.GET.get("tur", "oquvchi")
    sinf = request.GET.get("sinf", "")
    olimp = request.GET.get("olimpiada", "")
    tugagan = _tugagan_olimpiadalar()
    olimpiadalar = Olympiad.objects.filter(id__in=tugagan)
    ids = [int(olimp)] if olimp.isdigit() and int(olimp) in tugagan else tugagan

    urinishlar = Attempt.objects.filter(olympiad_id__in=ids, yakunlangan__isnull=False, user__rol=User.Rol.OQUVCHI)
    if sinf.isdigit():
        urinishlar = urinishlar.filter(user__sinf=int(sinf))

    if tur == "maktab":
        qatorlar = (urinishlar.exclude(user__maktab="").values("user__maktab")
                    .annotate(jami=Sum("ball"), oquvchilar=Count("user", distinct=True), ortacha=Avg("ball"))
                    .order_by("-jami")[:100])
    elif tur == "oqituvchi":
        qatorlar = (urinishlar.filter(user__oqituvchi__isnull=False)
                    .values("user__oqituvchi__first_name", "user__oqituvchi__last_name", "user__oqituvchi__maktab")
                    .annotate(jami=Sum("ball"), oquvchilar=Count("user", distinct=True), ortacha=Avg("ball"))
                    .order_by("-jami")[:100])
    else:
        tur = "oquvchi"
        qatorlar = (urinishlar.values("user__first_name", "user__last_name", "user__sinf", "user__maktab")
                    .annotate(jami=Sum("ball"), soni=Count("id"))
                    .order_by("-jami")[:100])

    return render(request, "core/reyting.html", {
        "tur": tur, "qatorlar": qatorlar, "sinflar": SINFLAR, "sinf": sinf,
        "olimpiadalar": olimpiadalar, "olimp": olimp,
    })


# ---------------- To'lov ----------------

def tolov(request):
    return render(request, "core/tolov.html")
