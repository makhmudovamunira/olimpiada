import json
import random
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import OqituvchiRoyxatForm, OquvchiRoyxatForm
from .models import DEMO_SAVOLLAR_SONI, SINFLAR, Answer, Attempt, Olympiad, Question, Tolov, User

# Vaqt tugaganidan keyin ham oxirgi javoblarni qabul qilish uchun kichik muhlat (internet sekin bo'lsa).
MUHLAT = timedelta(seconds=30)


def home(request):
    Olympiad.diplomlarni_elon_qilish()
    olimpiadalar = Olympiad.objects.filter(is_demo=False, elon_qilingan=True, paket__isnull=True).defer("rasm") \
        .annotate(savollar_soni=Count("savollar"))
    demo = Olympiad.objects.filter(is_demo=True, elon_qilingan=True).exists()
    # O'quvchi faqat o'z sinfi testlarini ko'radi; mehmon, o'qituvchi va adminlar sinfni tugmadan tanlaydi (?sinf=3)
    u = request.user
    oz_sinfi = u.sinf if u.is_authenticated and u.rol == User.Rol.OQUVCHI and not u.is_staff else None
    sinf = oz_sinfi or next((k for k, _ in SINFLAR if str(k) == request.GET.get("sinf")), None)
    if sinf:
        olimpiadalar = olimpiadalar.filter(Q(sinf=sinf) | Q(sinf__isnull=True))
    # Tartib: 1-sinf, 2-sinf, ... (sinfsizlar oxirida); sinf ichida nomi bo'yicha — avval 1-testlar, keyin 2-testlar
    olimpiadalar = sorted(olimpiadalar, key=lambda o: (o.sinf or 99, o.nomi))
    return render(request, "core/home.html", {
        "olimpiadalar": [o for o in olimpiadalar if not o.monitoring],
        "monitoring": [o for o in olimpiadalar if o.monitoring],
        "demo": demo, "sinf": sinf, "sinflar": [] if oz_sinfi else SINFLAR,
    })


ROLLAR = {
    "oquvchi": ("O'quvchi", OquvchiRoyxatForm),
    "oqituvchi": ("O'qituvchi", OqituvchiRoyxatForm),
}


def _xavfsiz_next(request):
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return ""


def rol_tanlash(request):
    """Kirishdan oldin: 'O'quvchimisiz yoki o'qituvchimisiz?'"""
    if request.user.is_authenticated:
        return redirect("kabinet")
    return render(request, "core/rol_tanlash.html", {"next": _xavfsiz_next(request)})


def kirish(request, rol):
    if rol not in ROLLAR:
        raise Http404
    if request.user.is_authenticated:
        return redirect("kabinet")
    form = AuthenticationForm(request, data=request.POST or None)
    form.fields["username"].label = "Login"
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        if user.rol != rol and not user.is_staff:
            form.add_error(None, f"Bu login {ROLLAR[user.rol][0].lower()} akkaunti. "
                                 f"Iltimos, «{ROLLAR[user.rol][0]}» bo'limi orqali kiring.")
        else:
            login(request, user)
            return redirect(_xavfsiz_next(request) or "kabinet")
    return render(request, "core/kirish.html", {
        "form": form, "rol": rol, "rol_nomi": ROLLAR[rol][0], "next": _xavfsiz_next(request),
    })


def royxatdan_otish(request, rol):
    if rol not in ROLLAR:
        raise Http404
    if request.user.is_authenticated:
        return redirect("kabinet")
    rol_nomi, FormCls = ROLLAR[rol]
    form = FormCls(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Xush kelibsiz, {user.first_name}! Siz muvaffaqiyatli ro'yxatdan o'tdingiz.")
        if rol == "oquvchi":
            messages.info(request, "Endi o'qituvchingizni tanlab, unga so'rov yuborishingiz mumkin.")
        return redirect(_xavfsiz_next(request) or "kabinet")
    return render(request, "core/royxat.html", {"form": form, "rol": rol, "rol_nomi": rol_nomi, "next": _xavfsiz_next(request)})


def _olimpiada(pk):
    o = get_object_or_404(Olympiad, pk=pk)
    if not (o.is_demo or o.elon_qilingan):
        raise Http404
    return o


def _urinish(request, pk):
    """Oxirgi urinish: testlar bazasida qayta ishlash bo'lsa — o'sha, bo'lmasa asosiysi."""
    return (Attempt.hammasi.select_related("olympiad", "olympiad__paket").filter(user=request.user, olympiad_id=pk)
            .order_by("asosiy").first())


def _asosiy_natija(request, o):
    """Testlar bazasida 1-natija (sertifikat shunga beriladi)."""
    if not o.paket_id:
        return None
    return Attempt.objects.select_related("olympiad").filter(user=request.user, olympiad=o, yakunlangan__isnull=False).first()


@login_required
def demo(request):
    """Har fandan bittadan bepul demo test — ro'yxatdan tanlanadi."""
    demolar = list(Olympiad.objects.filter(is_demo=True, elon_qilingan=True).defer("rasm").annotate(savollar_soni=Count("savollar"))
                   .order_by("pk"))
    if not demolar:
        messages.info(request, "Demo test hali tayyorlanmagan.")
        return redirect("home")
    if len(demolar) == 1:
        return redirect("olimpiada", pk=demolar[0].pk)
    return render(request, "core/demolar.html", {"demolar": demolar})


@login_required
def olimpiada(request, pk):
    o = _olimpiada(pk)
    urinish = _urinish(request, pk)
    if urinish and not urinish.yakunlanganmi and urinish.vaqt_tugadimi:
        urinish.yakunlash()
    holat_ = o.joriy_holat
    qolgan = o.deadlinegacha_daqiqa
    if o.paket_id and not o.tolov_qilganmi(request.user):
        return redirect("paket", pk=o.paket_id)
    tolov = Tolov.objects.filter(user=request.user, olympiad=o).defer("chek").first() if o.pullikmi else None
    # Boshqa sinf testi havola orqali ham ochilmaydi (oldin ishlagan yoki to'lagan bo'lsa — ochiladi)
    if request.user.rol == User.Rol.OQUVCHI and not o.sinfi_mosmi(request.user) and not urinish and not tolov:
        messages.error(request, f"Bu {o.tur_nomi} faqat {o.get_sinf_display()} o'quvchilari uchun.")
        return redirect("home")
    chek_yuborildi = request.session.get("chek_yuborildi") == o.pk
    if chek_yuborildi:
        del request.session["chek_yuborildi"]
    return render(request, "core/olimpiada.html", {
        "o": o,
        "chek_yuborildi": chek_yuborildi,
        "urinish": urinish,
        "tolov": tolov,
        "tolandi": o.tolov_qilganmi(request.user),
        "holat": holat_,
        "savollar_soni": DEMO_SAVOLLAR_SONI if o.is_demo else o.savollar.count(),
        "asosiy_natija": _asosiy_natija(request, o),
        # Deadline yaqin bo'lsa ogohlantiramiz: vaqt to'liq berilmaydi
        "vaqt_kam": holat_ == "started" and not urinish and qolgan is not None and qolgan < o.davomiyligi,
        "deadlinegacha": qolgan,
    })


def olimpiada_rasm(request, pk):
    o = get_object_or_404(Olympiad, pk=pk)
    if not o.rasm or not (o.is_demo or o.elon_qilingan or request.user.is_staff):
        raise Http404
    r = HttpResponse(bytes(o.rasm), content_type=o.rasm_turi or "image/jpeg")
    r["Cache-Control"] = "public, max-age=86400"
    return r


def savol_rasm(request, pk):
    s = get_object_or_404(Question.objects.select_related("olympiad"), pk=pk)
    o = s.olympiad
    # Olimpiada ochilmaguncha savol rasmini faqat adminlar ko'radi
    ruxsat = request.user.is_staff or o.is_demo or o.joriy_holat != Olympiad.Holat.TAYYORLANMOQDA
    if not s.rasm or not ruxsat:
        raise Http404
    r = HttpResponse(bytes(s.rasm), content_type=s.rasm_turi or "image/png")
    r["Cache-Control"] = "public, max-age=86400"
    return r


@login_required
def holat(request, pk):
    o = _olimpiada(pk)
    tolov = Tolov.objects.filter(user=request.user, olympiad=o).values_list("holat", flat=True).first()
    return JsonResponse({"holat": o.joriy_holat, "tolov": tolov})


@login_required
@require_POST
def boshlash(request, pk):
    o = _olimpiada(pk)
    urinish = _urinish(request, pk)
    if not o.faolmi and not (urinish and urinish.yakunlanganmi):
        if o.joriy_holat == Olympiad.Holat.TUGAGAN:
            messages.error(request, f"{o.tur_nomi.capitalize()} muddati tugagan, endi qatnashib bo'lmaydi.")
        else:
            messages.error(request, f"{o.tur_nomi.capitalize()} hali ochilmagan.")
        return redirect("olimpiada", pk=pk)
    if not o.savollar.exists():
        messages.error(request, "Bu testda hali savollar yo'q.")
        return redirect("olimpiada", pk=pk)
    if not o.sinfi_mosmi(request.user):
        messages.error(request, f"Bu {o.tur_nomi} faqat {o.get_sinf_display()} o'quvchilari uchun.")
        return redirect("olimpiada", pk=pk)
    if not urinish and not o.tolov_qilganmi(request.user):
        messages.info(request, f"{o.tur_nomi.capitalize()}da qatnashish narxi {o.narx_matn} so'm. Avval to'lovni amalga oshiring.")
        return redirect("olimpiada_tolov", pk=pk)

    if urinish and not urinish.yakunlanganmi and urinish.vaqt_tugadimi:
        urinish.yakunlash()
    asosiy = True
    if urinish and urinish.yakunlanganmi and (o.is_demo or o.paket_id):
        # Demo va testlar bazasini qaytadan ishlash mumkin; bazada 1-natija (asosiy) o'chmaydi
        if o.paket_id and urinish.asosiy:
            asosiy = False
        else:
            asosiy = urinish.asosiy
            urinish.delete()
        urinish = None
    if urinish is None:
        savol_idlar = None
        if o.is_demo:
            fond = o.demo_fondi(request.user)
            savol_idlar = random.sample(fond, min(DEMO_SAVOLLAR_SONI, len(fond)))
        urinish = Attempt.hammasi.create(user=request.user, olympiad=o, asosiy=asosiy, savol_idlar=savol_idlar)
    if urinish.yakunlanganmi:
        return redirect("natija", pk=pk)
    return redirect("test", pk=pk)


@login_required
def test(request, pk):
    urinish = _urinish(request, pk)
    if not urinish:
        return redirect("olimpiada", pk=pk)
    if not urinish.yakunlanganmi and urinish.vaqt_tugadimi:
        urinish.yakunlash()
    if urinish.yakunlanganmi:
        return redirect("natija", pk=pk)

    o = urinish.olympiad
    javoblar = dict(urinish.javoblar.values_list("question_id", "tanlangan"))
    savollar = urinish.savollar()
    for s in savollar:
        s.tanlangan = javoblar.get(s.id)
    qolgan = max(0, int((urinish.tugash_vaqti - timezone.now()).total_seconds()))
    return render(request, "core/test.html", {
        "o": o,
        "savollar": savollar,
        "qolgan": qolgan,
        "javob_berilgan": len(javoblar),
    })


@login_required
@require_POST
def javob(request, pk):
    """Har bir variant bosilganda javob darhol saqlanadi (sahifa yangilansa ham yo'qolmaydi)."""
    urinish = _urinish(request, pk)
    if not urinish or urinish.yakunlanganmi or urinish.vaqt_tugadimi:
        return JsonResponse({"ok": False, "xato": "Vaqt tugagan"}, status=400)
    try:
        data = json.loads(request.body)
        savol = next(s for s in urinish.savollar() if s.pk == int(data["savol"]))
        variant = str(data["variant"])
        if variant not in ("A", "B", "C", "D"):
            raise ValueError
    except (ValueError, KeyError, TypeError, StopIteration):
        return JsonResponse({"ok": False, "xato": "Noto'g'ri so'rov"}, status=400)
    Answer.objects.update_or_create(attempt=urinish, question=savol, defaults={"tanlangan": variant})
    return JsonResponse({"ok": True})


@login_required
@require_POST
def yakunlash(request, pk):
    urinish = _urinish(request, pk)
    if not urinish:
        return redirect("olimpiada", pk=pk)
    if not urinish.yakunlanganmi:
        # Formadagi javoblarni ham saqlaymiz (agar biror javob internet sababli saqlanmay qolgan bo'lsa).
        tugash = urinish.tugash_vaqti
        if tugash and timezone.now() <= tugash + MUHLAT:
            for savol in urinish.savollar():
                v = request.POST.get(f"s{savol.id}")
                if v in ("A", "B", "C", "D"):
                    Answer.objects.update_or_create(attempt=urinish, question=savol, defaults={"tanlangan": v})
        urinish.yakunlash()
    return redirect("natija", pk=pk)


@login_required
def natija(request, pk):
    Olympiad.diplomlarni_elon_qilish()
    urinish = _urinish(request, pk)
    if not urinish:
        return redirect("olimpiada", pk=pk)
    if not urinish.yakunlanganmi:
        if urinish.vaqt_tugadimi:
            urinish.yakunlash()
        else:
            return redirect("test", pk=pk)

    o = urinish.olympiad
    korsatish = o.is_demo or o.natijani_korsatish
    savollar = urinish.savollar()
    batafsil = korsatish and (o.is_demo or o.paket_id or o.joriy_holat == Olympiad.Holat.TUGAGAN)
    qatorlar = []
    if batafsil:
        javoblar = dict(urinish.javoblar.values_list("question_id", "tanlangan"))
        for s in savollar:
            t = javoblar.get(s.id)
            qatorlar.append({
                "savol": s,
                "tanlangan": t,
                "tanlangan_matn": s.variant_matni(t) if t else "",
                "togri_matn": s.variant_matni(s.togri),
                "togrimi": t == s.togri,
            })
    return render(request, "core/natija.html", {
        "o": o,
        "urinish": urinish,
        "jami": sum(s.ball for s in savollar),
        "savollar_soni": len(savollar),
        "asosiy_natija": _asosiy_natija(request, o),
        "korsatish": korsatish,
        "batafsil": batafsil,
        "qatorlar": qatorlar,
        "orin": urinish.orin_statistikasi() if o.monitoring and korsatish and urinish.asosiy else None,
    })
