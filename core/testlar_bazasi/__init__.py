"""«Testlar bazasi» savollari: har sinfda 15 ta test, har testda 6 fan × 20 savol.

Yangi test qo'shish: `t02_s1.py` (2-test, 1-sinf) faylini yarating, ichida SAVOLLAR = {fan: [20 ta savol]}.
Savol: (matn, TO'G'RI javob, xato, xato, xato). Saytga `manage.py testlar_bazasi` qo'shadi (deployda o'zi ishlaydi).
Fayli yo'q testlar saytda «Tez orada» bo'lib turadi va sotilmaydi.
"""
import importlib
import random
from pathlib import Path

FANLAR = ("matematika", "ona_tili", "rus", "ingliz", "tabiiy", "informatika")
SAVOL_BALI = 5  # 20 × 5 = 100

MAVZULAR = {
    1: ("Koinot sayohati", "🚀"),
    2: ("Dengiz tubi sirlari", "🐬"),
    3: ("Sehrli o'rmon", "🌳"),
    4: ("Buyuk ipak yo'li", "🐫"),
    5: ("Robotlar shahri", "🤖"),
    6: ("Dinozavrlar olami", "🦕"),
    7: ("Sirli xazina", "🗺️"),
    8: ("Shirinliklar fabrikasi", "🍭"),
    9: ("Sport bayrami", "⚽"),
    10: ("Qutb sarguzashti", "🐧"),
    11: ("Izquvarlar klubi", "🔍"),
    12: ("Hayvonlar olami", "🦁"),
    13: ("Samarqand hikoyalari", "🕌"),
    14: ("Vaqt mashinasi", "⏳"),
    15: ("Bilimdonlar finali", "👑"),
}


def hammasi():
    """{(test raqami, sinf): {fan: savollar}} — papkadagi hamma fayllardan."""
    natija = {}
    for fayl in sorted(Path(__file__).parent.glob("t??_s?.py")):
        modul = importlib.import_module(f"{__name__}.{fayl.stem}")
        natija[int(fayl.stem[1:3]), int(fayl.stem[5])] = modul.SAVOLLAR
    return natija


def tayyorla(raqam, sinf, fan, savollar):
    """[(matn, [A, B, C, D], to'g'ri harf)] — to'g'ri javoblar A–D ga 5 tadan taqsimlanadi."""
    r = random.Random(f"baza-{raqam}-{sinf}-{fan}")
    harflar = list("ABCD" * 5)
    r.shuffle(harflar)
    natija = []
    for (matn, togri, *xatolar), harf in zip(savollar, harflar, strict=True):
        r.shuffle(xatolar)
        xatolar.insert("ABCD".index(harf), togri)
        natija.append((matn, xatolar, harf))
    return natija
