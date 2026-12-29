"""«Testlar bazasi»: har sinfda 15 ta test, bitta to'lov bilan testning hamma fani ochiladi, qayta ishlash mumkin."""
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import BAZA_FANLARI, SINFLAR, Attempt, Paket, Tolov, User


def _oz_sinfi(u):
    """O'quvchi faqat o'z sinfini ko'radi; mehmon, o'qituvchi va admin — hammasini (None)."""
    return u.sinf if u.is_authenticated and u.rol == User.Rol.OQUVCHI and not u.is_staff else None


def baza(request):
    u = request.user
    oz = _oz_sinfi(u)
    sinf = oz or next((k for k, _ in SINFLAR if str(k) == request.GET.get("sinf")), 1)
    paketlar = list(Paket.objects.filter(sinf=sinf).annotate(fanlar=Count("testlar")).order_by("raqam"))
    tolovlar, natijalar = {}, {}
    if u.is_authenticated:
        tolovlar = dict(Tolov.objects.filter(user=u, paket__in=paketlar).values_list("paket_id", "holat"))
        for pid in Attempt.objects.filter(user=u, olympiad__paket__in=paketlar, yakunlangan__isnull=False) \
                .values_list("olympiad__paket_id", flat=True):
            natijalar[pid] = natijalar.get(pid, 0) + 1
    for p in paketlar:
        p.holati = tolovlar.get(p.pk, "")
        p.ishlangan = natijalar.get(p.pk, 0)
        p.sotuvda = p.fanlar == len(BAZA_FANLARI)
        p.rang = p.raqam % 5
        p.foiz = round(p.ishlangan * 100 / p.fanlar) if p.fanlar else 0
    return render(request, "core/baza.html", {
        "paketlar": paketlar, "sinf": sinf, "sinflar": [] if oz else SINFLAR, "fanlar": BAZA_FANLARI,
    })


@login_required
def paket(request, pk):
    p = get_object_or_404(Paket, pk=pk)
    u = request.user
    urinishlar = {}
    for a in Attempt.hammasi.filter(user=u, olympiad__paket=p).select_related("olympiad"):
        if not a.yakunlanganmi and a.vaqt_tugadimi:
            a.yakunlash()
        urinishlar.setdefault(a.olympiad_id, {})[a.asosiy] = a
    testlar = {o.fan: o for o in p.testlar.defer("rasm").annotate(savollar_soni=Count("savollar"))}
    fanlar = []
    for kod, nom, belgi in BAZA_FANLARI:
        if o := testlar.get(kod):
            juft = urinishlar.get(o.pk, {})
            fanlar.append({"o": o, "kod": kod, "nom": nom, "belgi": belgi, "asosiy": juft.get(True), "qayta": juft.get(False)})
    return render(request, "core/paket.html", {
        "tayyor": p.tayyormi, "rang": p.raqam % 5,
        "p": p, "fanlar": fanlar, "ochiq": p.ochiqmi(u), "tolov": p.tolov(u),
        "ozga_sinf": bool(_oz_sinfi(u)) and u.sinf != p.sinf,
        "sotib_oladi": u.rol == User.Rol.OQUVCHI,
        "ishlangan": sum(1 for f in fanlar if f["asosiy"] and f["asosiy"].yakunlanganmi),
    })


@login_required
def paket_holat(request, pk):
    """Chek tasdiqlandimi — paket sahifasi har 5 soniyada so'raydi."""
    t = Tolov.objects.filter(user=request.user, paket_id=pk).values_list("holat", flat=True).first()
    return JsonResponse({"tolov": t or ""})
