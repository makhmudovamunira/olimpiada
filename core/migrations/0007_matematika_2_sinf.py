"""2-sinf matematika olimpiadasini (20 savol, har biri 2 ball) yaratadi.

Ochilish: 2026-12-10 18:00, deadline: 2026-12-11 20:00 (Toshkent vaqti), ishlash vaqti 60 daqiqa.
Olimpiada allaqachon bor bo'lsa (nomi bo'yicha), qayta yaratilmaydi.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations

NOMI = "Matematika olimpiadasi (2-sinf)"
TOSHKENT = ZoneInfo("Asia/Tashkent")

KUNLAR = [
    "Dushanba – Понедельник – Monday",
    "Seshanba – Вторник – Tuesday",
    "Chorshanba – Среда – Wednesday",
    "Payshanba – Четверг – Thursday",
]

# (matn, A, B, C, D, to'g'ri javob)
SAVOLLAR = [
    ("Hisoblang:\nCalculate: / Вычислите:\n1 + 1 + 1 + 1 + 1 − 2", "3", "4", "7", "5", "A"),
    ("Hisoblang:\nCalculate: / Вычислите:\n10 − 9 + 8 − 7 + 6 − 5 + 4 − 3 + 2 − 1", "10", "6", "5", "7", "C"),
    ("Tushirib qoldirilgan sonni toping:\nFind the missed number: / Найдите пропущенную цифру:\n"
     "1  1  1  2  2  2  3  3  3  4  4  4  ___  5  5", "4", "5", "6", "3", "B"),
    ("Ketma-ketlikdagi keyingi sonni toping:\nFind the next number in sequence:\n"
     "Найдите следующее число в данной последовательности:\n2   22   222   2222   ___",
     "222", "2222", "22222", "222222", "C"),
    ("Hisoblang:\nCalculate: / Вычислите:\n1 + 2 + 3 + 4 + 5 + 6", "21", "22", "20", "19", "A"),
    ("Agar kecha haftaning Dushanba kuni bo'lgan bo'lsa, ertaga haftaning qaysi kuni bo'ladi?\n"
     "If yesterday was Monday, which day of the week will be tomorrow?\n"
     "Если вчера был Понедельник, какой день недели будет завтра?", *KUNLAR, "C"),
    ("Do'konda 25 kg sabzi bor edi. 7 kg sabzi sotildi. Do'konda necha kg sabzi qoldi?\n"
     "There was 25 kg carrot in the shop. 7 kg carrot was sold. How many kg carrot left in the shop?\n"
     "В магазине было 25 кг моркови. Продали 7 кг. Сколько кг осталось?", "20", "19", "18", "17", "C"),
    ("Hisoblang:\nCalculate: / Вычислите:\n(2 + 4 + 6 + 8) − (1 + 3 + 5 + 7)", "3", "4", "5", "2", "B"),
    ("3 ta bolada jami nechta barmoqlar bor?\nHow many fingers do 3 children have in total?\n"
     "Общее сколько пальцев у 3 детей?", "30", "40", "50", "60", "A"),
    ("Ketma-ketlikdagi keyingi shaklni toping:\nFind the next figure in this sequence:\n"
     "Найдите следующую фигуру:\n"
     "🟢 yashil oval → 🔵 ko'k uchburchak → 🔴 qizil uchburchak → 🟢 yashil oval → ___",
     "🟢 yashil oval", "🔴 qizil uchburchak", "🔵 ko'k uchburchak", "🟦 ko'k to'rtburchak", "C"),
    ("Uchburchaklar sonini toping:\nFind the number of triangles: / Найдите количество треугольников:\n"
     "(Katta uchburchakning yuqori uchidan pastki tomoniga 2 ta chiziq tortilgan — "
     "uchburchak 3 bo'lakka bo'lingan.)", "3", "4", "5", "6", "D"),
    ("Sinfda 25 ta bola bor edi. 6 ta bola ketdi, keyin 3 ta bola keldi. Sinfda nechta bola bo'ldi?\n"
     "There were 25 children in the class. 6 children left and 3 children came. "
     "How many children are in the class now?\n"
     "В классе 25 детей. 6 детей ушли и 3 детей пришли. Сколько детей стало в классе?",
     "22", "21", "23", "24", "A"),
    ("Hisoblang:\nCalculate: / Вычислите:\n487 + 285", "772", "762", "782", "773", "A"),
    ("Hisoblang:\nCalculate: / Вычислите:\n5 × 6", "25", "30", "35", "40", "B"),
    ("Kvadratlar sonini toping:\nFind the number of squares: / Найдите количество квадратов:\n"
     "⬜⬜⬜\n⬜⬜⬜\n⬜⬜⬜\n(3 × 3 katakli katta kvadrat)", "9", "10", "12", "14", "D"),
    ("Ketma-ketlikdagi keyingi sonni toping:\nFind the next number in this sequence:\n"
     "Найдите следующее число в последовательности:\n14   20   26   32   ___", "37", "38", "39", "40", "B"),
    ("A ning qiymatini toping:\nFind the value of A: / Найдите значение A:\nA + 15 = 20 + 5",
     "5", "10", "11", "20", "B"),
    ("Hisoblang:\nCalculate: / Вычислите:\n18 − 16 + 14 − 12 + 10 − 8 + 6 − 4 + 2 − 0", "10", "12", "14", "16", "A"),
    ("Ona 25 yoshda, otaning yoshi undan 6 yoshga katta. Otaning yoshini toping.\n"
     "Mother is 25 years old, Father is 6 years older than her. Find the age of Father.\n"
     "Маме 25 лет. Отец на 6 лет старше мамы. Найдите возраст папы.", "29", "30", "31", "32", "C"),
    ("IRN + 20 = 150 bo'lsa, IRN ni toping.\nIf IRN + 20 = 150, find the value of IRN.\n"
     "Если IRN + 20 = 150, найдите значение IRN.", "170", "130", "120", "140", "B"),
]


def yarat(apps, schema_editor):
    Olympiad = apps.get_model("core", "Olympiad")
    Question = apps.get_model("core", "Question")
    if Olympiad.objects.filter(nomi=NOMI).exists():
        return
    o = Olympiad.objects.create(
        nomi=NOMI,
        tavsif="2-sinf o'quvchilari uchun matematika olimpiadasi. 20 ta savol, har biri 2 ball. "
               "Savollar o'zbek, ingliz va rus tillarida.",
        sinf=2,
        davomiyligi=60,
        boshlanish=datetime(2026, 12, 10, 18, 0, tzinfo=TOSHKENT),
        deadline=datetime(2026, 12, 11, 20, 0, tzinfo=TOSHKENT),
        elon_qilingan=True,
    )
    for i, (matn, a, b, c, d, togri) in enumerate(SAVOLLAR, 1):
        Question.objects.create(olympiad=o, tartib=i, matn=matn, variant_a=a, variant_b=b,
                                variant_c=c, variant_d=d, togri=togri, ball=2)


def ochir(apps, schema_editor):
    apps.get_model("core", "Olympiad").objects.filter(nomi=NOMI).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0006_olimpiada_vaqt_rasm_fanlar")]
    operations = [migrations.RunPython(yarat, ochir)]
