from django.conf import settings


def aloqa(request):
    """Har sahifada ishlatiladigan aloqa telefoni."""
    tel = settings.ALOQA_TELEFON
    return {"aloqa_telefon": tel, "aloqa_tel_raqam": "".join(c for c in tel if c.isdigit() or c == "+")}
