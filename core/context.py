from django.conf import settings


def aloqa(request):
    """Har sahifada ishlatiladigan ma'lumotlar: aloqa telefoni va bildirishnomalar soni."""
    tel = settings.ALOQA_TELEFON
    # O'qilmagan bildirishnomalar soni (menyudagi 🔔)
    u = getattr(request, "user", None)
    yangi = u.bildirishnomalar.filter(oqilgan=False).count() if u and u.is_authenticated else 0
    return {"yangi_bildirishnomalar": yangi, "aloqa_telefon": tel, "aloqa_tel_raqam": "".join(c for c in tel if c.isdigit() or c == "+")}
