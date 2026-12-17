"""Qo'lda to'lov: chek yuklash, Telegram orqali tasdiqlash."""
import hmac
import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import telegram
from .models import Olympiad, Tolov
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


@login_required
def tolov_sahifa(request, pk):
    o = _olimpiada(pk)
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
        f = request.FILES.get("chek")
        tur = None
        if not f:
            xato = "Chek rasmini tanlang."
        elif f.size > CHEK_MAX:
            xato = "Fayl 5 MB dan katta. Kichikroq rasm (skrinshot) yuklang."
        else:
            tur = _chek_turi(f.read(16))
            f.seek(0)
            if not tur:
                xato = "Faqat rasm (JPG, PNG, WEBP) yoki PDF yuklash mumkin."
        if not xato:
            if tolov is None:
                tolov = Tolov(user=request.user, olympiad=o)
            tolov.summa = o.narx
            tolov.chek, tolov.chek_turi = f.read(), tur
            tolov.holat = Tolov.Holat.KUTILMOQDA
            tolov.tekshirilgan, tolov.tekshirgan, tolov.telegram_xabar = None, "", ""
            tolov.save()
            telegram.chek_yuborish(tolov)
            messages.success(request, "Chek yuborildi! Admin tekshirib tasdiqlagach, test ochiladi.")
            return redirect("olimpiada", pk=pk)

    return render(request, "core/olimpiada_tolov.html", {
        "o": o, "tolov": tolov, "xato": xato,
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
        t = Tolov.objects.select_related("user", "olympiad").get(pk=int(tolov_id))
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
