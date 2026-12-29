"""Qo'lda to'lov: chek yuklash, Telegram orqali tasdiqlash."""
import hmac
import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import telegram
from .models import Olympiad, Paket, Tolov
from .views import _olimpiada

log = logging.getLogger(__name__)

CHEK_MAX = 5 * 1024 * 1024  # 5 MB
CHEK_TURLARI = {b"\xff\xd8\xff": "image/jpeg", b"\x89PNG": "image/png", b"%PDF": "application/pdf"}


def _chek_turi(bosh):
    for imzo, tur in CHEK_TURLARI.items():
        if bosh.startswith(imzo):
            return tur
    if bosh[:4] == b"RIFF" and bosh[8:12] == b"WEBP":
        return "image/webp"
    return None


def _chek_qabul(request, tolov, narx):
    """Yuklangan chekni tekshirib saqlaydi va botga yuboradi. Xato bo'lsa matnini, bo'lmasa None qaytaradi."""
    f = request.FILES.get("chek")
    if not f:
        return "Chek rasmini tanlang."
    if f.size > CHEK_MAX:
        return "Fayl 5 MB dan katta. Kichikroq rasm (skrinshot) yuklang."
    tur = _chek_turi(f.read(16))
    f.seek(0)
    if not tur:
        return "Faqat rasm (JPG, PNG, WEBP) yoki PDF yuklash mumkin."
    tolov.summa = narx
    tolov.chek, tolov.chek_turi = f.read(), tur
    tolov.holat = Tolov.Holat.KUTILMOQDA
    tolov.tekshirilgan, tolov.tekshirgan, tolov.telegram_xabar = None, "", ""
    tolov.save()
    telegram.chek_yuborish(tolov)
    return None


@login_required
def tolov_sahifa(request, pk):
    o = _olimpiada(pk)
    if o.paket_id:
        return redirect("paket_tolov", pk=o.paket_id)
    if not o.pullikmi:
        return redirect("olimpiada", pk=pk)
    if o.joriy_holat == Olympiad.Holat.TUGAGAN:
        messages.error(request, f"{o.tur_nomi.capitalize()} yakunlangan, endi to'lov qabul qilinmaydi.")
        return redirect("olimpiada", pk=pk)
    if o.sinf and request.user.sinf != o.sinf and not request.user.is_staff:
        messages.error(request, f"Bu {o.tur_nomi} faqat {o.get_sinf_display()} o'quvchilari uchun.")
        return redirect("olimpiada", pk=pk)
    tolov = Tolov.objects.filter(user=request.user, olympiad=o).first()
    if tolov and tolov.holat == Tolov.Holat.TASDIQLANGAN:
        return redirect("olimpiada", pk=pk)

    xato = None
    if request.method == "POST":
        xato = _chek_qabul(request, tolov or Tolov(user=request.user, olympiad=o), o.narx)
        if not xato:
            request.session["chek_yuborildi"] = o.pk  # sahifada bir marta oyna chiqadi
            return redirect("olimpiada", pk=pk)

    return render(request, "core/olimpiada_tolov.html", {
        "tolov": tolov, "xato": xato, "orqaga": reverse("olimpiada", args=[pk]), "nomi": o.nomi,
        "sarlavha": f"{o.tur_nomi.capitalize()} uchun to'lov", "narx_matn": o.narx_matn,
        "karta": settings.TOLOV_KARTA, "karta_egasi": settings.TOLOV_KARTA_EGASI,
    })


@login_required
def paket_tolov(request, pk):
    """Testlar bazasidagi test uchun to'lov: bitta chek — hamma fan."""
    p = get_object_or_404(Paket, pk=pk)
    if not p.tayyormi or p.ochiqmi(request.user):
        return redirect("paket", pk=pk)
    if request.user.sinf != p.sinf:
        messages.error(request, f"Bu test faqat {p.get_sinf_display()} o'quvchilari uchun.")
        return redirect("paket", pk=pk)
    tolov = p.tolovlar.filter(user=request.user).first()
    xato = None
    if request.method == "POST":
        xato = _chek_qabul(request, tolov or Tolov(user=request.user, paket=p), p.narx)
        if not xato:
            messages.success(request, "Chekingiz yuborildi! Admin tasdiqlagach hamma fan ochiladi. Birozdan keyin tekshiring.")
            return redirect("paket", pk=pk)
    return render(request, "core/olimpiada_tolov.html", {
        "tolov": tolov, "xato": xato, "orqaga": reverse("paket", args=[pk]), "nomi": str(p),
        "sarlavha": "Bitta to'lov — hamma fan ochiladi", "narx_matn": p.narx_matn,
        "karta": settings.TOLOV_KARTA, "karta_egasi": settings.TOLOV_KARTA_EGASI,
    })


@login_required
def chek(request, pk):
    if not request.user.has_perm("core.view_tolov"):
        raise Http404
    t = get_object_or_404(Tolov, pk=pk)
    r = HttpResponse(bytes(t.chek), content_type=t.chek_turi)
    r["Content-Disposition"] = "inline"
    return r


@csrf_exempt
@require_POST
def telegram_webhook(request):
    if not settings.TELEGRAM_BOT_TOKEN:
        raise Http404
    sir = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(sir, telegram.webhook_siri()):
        return HttpResponseForbidden()
    try:
        update = json.loads(request.body)
    except ValueError:
        return JsonResponse({"ok": True})
    try:
        _update(update)
    except Exception:
        log.exception("Telegram update xatosi")
    return JsonResponse({"ok": True})  # Telegram qayta yubormasligi uchun har doim 200


def _update(update):
    admin_chat = str(settings.TELEGRAM_ADMIN_CHAT_ID)

    xabar = update.get("message")
    if xabar and (xabar.get("text") or "").startswith(("/start", "/id")):
        chat_id = xabar["chat"]["id"]
        if str(chat_id) == admin_chat:
            matn = "✅ Bu chat cheklarni qabul qilish uchun ulangan. Yangi cheklar shu yerga keladi."
        else:
            matn = (f"Assalomu alaykum! Bu chat ID: {chat_id}\n\n"
                    "Cheklar shu chatga kelishi uchun bu raqamni Render → Environment'dagi "
                    "TELEGRAM_ADMIN_CHAT_ID ga yozing.")
        telegram.api("sendMessage", {"chat_id": chat_id, "text": matn})
        return

    cb = update.get("callback_query")
    if not cb:
        return
    chat_id = str(((cb.get("message") or {}).get("chat") or {}).get("id", ""))
    if chat_id != admin_chat:
        telegram.api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Ruxsat yo'q"})
        return
    try:
        _, tolov_id, amal = cb.get("data", "").split(":")
        t = Tolov.objects.select_related("user", "olympiad", "paket").get(pk=int(tolov_id))
    except (ValueError, Tolov.DoesNotExist):
        telegram.api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "To'lov topilmadi"})
        return
    kim = cb.get("from", {})
    kim = "@" + kim["username"] if kim.get("username") else kim.get("first_name", "Telegram")
    if t.holat == Tolov.Holat.KUTILMOQDA:
        t.belgilash(Tolov.Holat.TASDIQLANGAN if amal == "ok" else Tolov.Holat.RAD, kim)
        javob = "✅ Tasdiqlandi" if amal == "ok" else "❌ Rad etildi"
    else:
        javob = f"Bu to'lov allaqachon: {t.get_holat_display()}"
    telegram.api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": javob})
    telegram.xabarni_yangilash(t)
