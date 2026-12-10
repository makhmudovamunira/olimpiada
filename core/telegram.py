"""Telegram bot: cheklarni adminga yuborish va «Tasdiqlash / Rad etish» tugmalarini qabul qilish.

Bot sozlanmagan bo'lsa (token yo'q), hech narsa yuborilmaydi — to'lovni admin panelda tasdiqlash mumkin.
"""
import hashlib
import json
import logging
import uuid
import urllib.request

from django.conf import settings

log = logging.getLogger(__name__)


def sozlanganmi():
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_ADMIN_CHAT_ID)


def webhook_siri():
    """Telegram har so'rovda yuboradigan maxfiy kalit (SECRET_KEY va tokendan hosil qilinadi)."""
    xom = f"{settings.SECRET_KEY}:{settings.TELEGRAM_BOT_TOKEN}".encode()
    return hashlib.sha256(xom).hexdigest()[:48]


def api(metod, data=None, fayl=None):
    """Telegram Bot API'ga so'rov. fayl = (maydon_nomi, fayl_nomi, baytlar, turi)."""
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{metod}"
    data = {k: (json.dumps(v) if isinstance(v, (dict, list)) else str(v)) for k, v in (data or {}).items()}
    if fayl:
        chegara = uuid.uuid4().hex
        qismlar = []
        for k, v in data.items():
            qismlar.append(f'--{chegara}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        maydon, nom, baytlar, turi = fayl
        qismlar.append(f'--{chegara}\r\nContent-Disposition: form-data; name="{maydon}"; filename="{nom}"\r\n'
                       f"Content-Type: {turi}\r\n\r\n".encode() + baytlar + b"\r\n")
        qismlar.append(f"--{chegara}--\r\n".encode())
        body, sarlavha = b"".join(qismlar), f"multipart/form-data; boundary={chegara}"
    else:
        body, sarlavha = json.dumps(data).encode(), "application/json"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": sarlavha})
    with urllib.request.urlopen(req, timeout=15) as r:
        javob = json.loads(r.read())
    if not javob.get("ok"):
        raise RuntimeError(javob.get("description", "Telegram xatosi"))
    return javob["result"]


def _matn(t):
    u = t.user
    qatorlar = [
        "💳 Yangi to'lov cheki" if t.holat == t.Holat.KUTILMOQDA else f"💳 To'lov — {t.get_holat_display()}",
        "",
        f"👤 {u.get_full_name() or u.username} (login: {u.username})",
        f"🎓 {u.get_sinf_display() if u.sinf else '—'}, {u.maktab or '—'}",
        f"📍 {u.hudud or '—'}   📞 {u.telefon or '—'}",
        f"🏆 {t.olympiad.nomi}",
        f"💰 {t.summa:,} so'm".replace(",", " "),
        f"🆔 To'lov #{t.pk}",
    ]
    if t.holat == t.Holat.TASDIQLANGAN:
        qatorlar += ["", f"✅ TASDIQLANDI ({t.tekshirgan})"]
    elif t.holat == t.Holat.RAD:
        qatorlar += ["", f"❌ RAD ETILDI ({t.tekshirgan})"]
    return "\n".join(qatorlar)


def _tugmalar(t):
    if t.holat != t.Holat.KUTILMOQDA:
        return {"inline_keyboard": []}
    return {"inline_keyboard": [[
        {"text": "✅ Tasdiqlash", "callback_data": f"tolov:{t.pk}:ok"},
        {"text": "❌ Rad etish", "callback_data": f"tolov:{t.pk}:rad"},
    ]]}


def chek_yuborish(t):
    """Chekni admin chatiga yuboradi. Muvaffaqiyatli bo'lsa None, aks holda xato matnini qaytaradi
    (to'lov baribir saqlangan)."""
    if not sozlanganmi():
        return "Bot sozlanmagan: TELEGRAM_BOT_TOKEN yoki TELEGRAM_ADMIN_CHAT_ID yo'q."
    data = {"chat_id": settings.TELEGRAM_ADMIN_CHAT_ID, "caption": _matn(t), "reply_markup": _tugmalar(t)}
    rasmmi = t.chek_turi in ("image/jpeg", "image/png")
    kengaytma = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "application/pdf": "pdf"}.get(t.chek_turi, "bin")
    try:
        xabar = api("sendPhoto" if rasmmi else "sendDocument", data,
                    ("photo" if rasmmi else "document", f"chek_{t.pk}.{kengaytma}", bytes(t.chek), t.chek_turi))
    except Exception as e:
        log.exception("Chekni Telegram'ga yuborib bo'lmadi (to'lov #%s)", t.pk)
        return str(e) or e.__class__.__name__
    t.telegram_xabar = f"{xabar['chat']['id']}:{xabar['message_id']}"
    t.save(update_fields=["telegram_xabar"])
    return None


def xabarni_yangilash(t):
    """Holat o'zgargach Telegram'dagi xabarni yangilaydi (tugmalar olib tashlanadi)."""
    if not (settings.TELEGRAM_BOT_TOKEN and t.telegram_xabar):
        return
    chat_id, xabar_id = t.telegram_xabar.split(":", 1)
    try:
        api("editMessageCaption", {"chat_id": chat_id, "message_id": xabar_id,
                                   "caption": _matn(t), "reply_markup": _tugmalar(t)})
    except Exception:
        log.exception("Telegram xabarini yangilab bo'lmadi (to'lov #%s)", t.pk)
