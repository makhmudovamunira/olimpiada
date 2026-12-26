"""«Yosh bilimdonlar MEGM»: 1-yarim yillik monitoring savollari.

SAVOLLAR — 1-test (2–4-sinflar shu yerda, 1-sinf monitoring_savollari_2.py da), SAVOLLAR_2 — 2-test.

Har bir savol: (matn, TO'G'RI javob, xato, xato, xato). Variantlar bazaga yozishda aralashtiriladi.
Har testda: 1–7 oson, 8–14 murakkabroq, 15–20 mantiqiy; har savol 5 ball — jami 100 ball.
"""
import random

from .demo_va_informatika import INFORMATIKA_2
from .informatika_1 import INFORMATIKA_1
from .monitoring_savollari_2 import SAVOLLAR_1SINF, SAVOLLAR_2
from .rus_tili import RUS_TILI

BALLAR = [5] * 20  # har savol 5 ball — jami 100 (2026-12-26 gacha 1/2/3 ball, jami 39 edi)

# kalit: (nomi, narxi)
FANLAR = {
    "matematika": ("Matematika", 10000),
    "ingliz": ("Ingliz tili", 10000),
    "ona_tili": ("Ona tili", 10000),
    "tabiiy": ("Tabiiy fan", 10000),
    "informatika": ("Informatika", 10000),
    "rus": ("Rus tili", 10000),
}

SAVOLLAR = {
    # ======================== MATEMATIKA ========================
    ("matematika", 2): [
        ("Hisoblang: 36 + 27", "63", "53", "64", "73"),
        ("Hisoblang: 80 − 34", "46", "56", "44", "54"),
        ("5 ta o'nlik va 8 ta birlikdan iborat sonni toping.", "58", "85", "13", "508"),
        ("Eng katta sonni toping.", "76", "67", "59", "71"),
        ("4 dm 5 sm necha santimetr?", "45", "9", "54", "405"),
        ("Kvadratning bir tomoni 6 sm. Uning perimetrini toping.", "24 sm", "12 sm", "18 sm", "36 sm"),
        ("Lolada 18 ta qalam bor. Anvarda undan 5 ta kam. Anvarda nechta qalam bor?", "13", "23", "12", "14"),
        ("Hisoblang: 45 − (12 + 18)", "15", "25", "51", "35"),
        ("x − 26 = 38 bo'lsa, x ni toping.", "64", "12", "54", "62"),
        ("Avtobusda 32 ta yo'lovchi bor edi. Bekatda 9 kishi avtobusdan tushdi, 14 kishi avtobusga chiqdi. "
         "Avtobusda nechta yo'lovchi bo'ldi?", "37", "27", "35", "55"),
        ("Keyingi sonni toping: 3, 6, 12, 24, ___", "48", "36", "30", "27"),
        ("Birinchi savatda 24 ta olma bor. Ikkinchi savatda undan 8 ta ko'p. Ikkala savatda jami nechta olma bor?",
         "56", "32", "40", "48"),
        ("To'g'ri to'rtburchakning bo'yi 9 sm, eni 4 sm. Perimetrini toping.", "26 sm", "13 sm", "36 sm", "22 sm"),
        ("Multfilm soat 4:00 da boshlandi va 2 soat 30 daqiqa davom etdi. U qachon tugadi?",
         "6:30", "7:00", "5:30", "6:00"),
        ("Arqonni 5 bo'lakka bo'lish uchun uni necha joyidan kesish kerak?", "4", "5", "6", "3"),
        ("Ali navbatda turibdi. Uning oldida 6 kishi, orqasida 8 kishi bor. Navbatda jami necha kishi bor?",
         "15", "14", "13", "16"),
        ("Hovlida tovuqlar va qo'ylar bor. Ularning jami 5 ta boshi va 14 ta oyog'i bor. Qo'ylar nechta?",
         "2", "3", "4", "1"),
        ("Zilola Nodiradan baland. Nodira Sevaradan baland. Sevara Loladan baland. Eng past bo'yli qiz kim?",
         "Lola", "Zilola", "Nodira", "Sevara"),
        ("Raqamlari yig'indisi 7 ga teng bo'lgan ikki xonali sonlar nechta?", "7", "5", "6", "8"),
        ("Akasida 20 ta, ukasida 12 ta konfet bor. Konfetlari teng bo'lishi uchun akasi ukasiga nechta konfet "
         "berishi kerak?", "4", "2", "6", "8"),
    ],
    ("matematika", 3): [
        ("Hisoblang: 345 + 228", "573", "563", "673", "567"),
        ("Hisoblang: 7 × 8", "56", "54", "63", "48"),
        ("Hisoblang: 72 : 9", "8", "7", "9", "6"),
        ("6 ta yuzlik va 4 ta birlikdan iborat sonni toping.", "604", "64", "640", "406"),
        ("3 metr necha santimetr?", "300", "30", "3000", "103"),
        ("Eng kichik sonni toping.", "589", "598", "895", "859"),
        ("Hisoblang: 900 − 350", "550", "650", "450", "560"),
        ("Hisoblang: 48 + 6 × 7", "90", "378", "88", "100"),
        ("x : 6 = 9 bo'lsa, x ni toping.", "54", "15", "3", "45"),
        ("Bir qutida 8 ta qalam bor. 5 ta shunday qutidan jami 12 ta qalam olindi. Nechta qalam qoldi?",
         "28", "40", "52", "25"),
        ("To'g'ri to'rtburchakning bo'yi 12 sm, eni 7 sm. Perimetrini toping.", "38 sm", "19 sm", "84 sm", "31 sm"),
        ("Kitob 240 betli. Malika birinchi kuni 80 bet, ikkinchi kuni 70 bet o'qidi. Necha bet qoldi?",
         "90", "150", "100", "80"),
        ("Dars soat 8:30 da boshlanib, 45 daqiqa davom etdi. Dars qachon tugadi?", "9:15", "9:05", "9:30", "9:20"),
        ("63 ning yettidan bir qismini toping.", "9", "8", "56", "70"),
        ("Keyingi sonni toping: 2, 5, 11, 23, ___", "47", "35", "46", "45"),
        ("Uyning har bir qavati orasidagi zinapoyalar soni teng. 1-qavatdan 3-qavatga chiqish uchun 40 ta zina bosiladi. "
         "1-qavatdan 5-qavatga chiqish uchun nechta zina bosiladi?", "80", "60", "100", "70"),
        ("Men bir son o'yladim. Uni 4 ga ko'paytirib, natijaga 8 ni qo'shsam, 40 chiqdi. Qanday son o'ylaganman?",
         "8", "12", "10", "6"),
        ("4 ta do'st uchrashib, har biri boshqasi bilan bir martadan qo'l berib ko'rishdi. "
         "Jami necha marta qo'l berib ko'rishildi?", "6", "4", "8", "12"),
        ("Ikki sonning yig'indisi 50. Biri ikkinchisidan 10 ta katta. Katta sonni toping.", "30", "20", "40", "35"),
        ("1, 2, 3 raqamlaridan ularni takrorlamasdan nechta uch xonali son tuzish mumkin?", "6", "3", "9", "4"),
    ],
    ("matematika", 4): [
        ("Hisoblang: 4 308 + 2 795", "7 103", "7 093", "6 103", "7 003"),
        ("Hisoblang: 125 × 4", "500", "400", "450", "520"),
        ("Hisoblang: 810 : 9", "90", "9", "80", "900"),
        ("«Qirq besh ming olti yuz sakkiz» soni qanday yoziladi?", "45 608", "45 680", "4 568", "45 068"),
        ("5 kilometr necha metr?", "5 000", "500", "50", "50 000"),
        ("24 387 sonida minglar xonasida qaysi raqam turibdi?", "4", "2", "3", "8"),
        ("3 soat necha daqiqa?", "180", "30", "300", "120"),
        ("Hisoblang: 1 000 − (240 + 360) : 3", "800", "880", "200", "640"),
        ("x × 7 = 4 200 bo'lsa, x ni toping.", "600", "60", "700", "29 400"),
        ("Mashina 3 soatda 210 km yo'l bosdi. Shu tezlikda 5 soatda necha kilometr yuradi?",
         "350 km", "280 km", "420 km", "630 km"),
        ("To'g'ri to'rtburchakning bo'yi 15 sm, eni 8 sm. Yuzini toping.", "120 sm²", "46 sm²", "23 sm²", "112 sm²"),
        ("3 kg 50 g necha gramm?", "3 050", "350", "3 500", "30 050"),
        ("480 ning to'rtdan uch qismini toping.", "360", "120", "160", "320"),
        ("Do'konga har biri 12 kg dan 6 quti olma va har biri 15 kg dan 4 quti nok keltirildi. "
         "Jami necha kilogramm meva keltirildi?", "132 kg", "27 kg", "120 kg", "142 kg"),
        ("Kvadratning yuzi 49 sm². Uning perimetrini toping.", "28 sm", "14 sm", "49 sm", "36 sm"),
        ("Sardor 5 yil oldin 6 yoshda edi. U 4 yildan keyin necha yoshda bo'ladi?", "15", "10", "11", "14"),
        ("100 metrli yo'lning bir tomoniga boshidan oxirigacha har 10 metrda bittadan daraxt ekildi "
         "(boshida ham, oxirida ham daraxt bor). Jami nechta daraxt ekildi?", "11", "10", "9", "12"),
        ("Uchta ketma-ket sonning yig'indisi 60. Ularning eng kattasini toping.", "21", "20", "19", "22"),
        ("1 dan 50 gacha barcha sonlar yozilganda 5 raqami necha marta yoziladi?", "6", "5", "10", "7"),
        ("2 ta ruchka va 1 ta daftar 10 000 so'm, 1 ta ruchka va 1 ta daftar 6 000 so'm turadi. "
         "Bitta daftar necha so'm?", "2 000", "4 000", "3 000", "5 000"),
    ],

    # ======================== ONA TILI ========================
    ("ona_tili", 2): [
        ("Unli tovushni toping.", "o", "b", "m", "k"),
        ("«Kitob» so'zi necha bo'g'indan iborat?", "2", "1", "3", "4"),
        ("«Kim?» so'rog'iga javob bo'ladigan so'zni toping.", "o'qituvchi", "daraxt", "qalam", "maktab"),
        ("«Katta» so'ziga zid (qarama-qarshi) ma'noli so'zni toping.", "kichik", "ulkan", "baland", "uzun"),
        ("So'roq gap oxiriga qanday belgi qo'yiladi?", "So'roq belgisi (?)", "Nuqta (.)", "Vergul (,)",
         "Undov belgisi (!)"),
        ("Qaysi so'zni doim bosh harf bilan yozish kerak?", "toshkent", "daftar", "gul", "kitob"),
        ("Qaysi so'z to'g'ri yozilgan?", "maktab", "maktap", "moktab", "maktaab"),
        ("«Shamol» so'zida nechta tovush bor?", "5", "6", "4", "3"),
        ("«Daftar» so'zi bo'g'inlarga qaysi javobda to'g'ri bo'lingan?", "daf-tar", "da-ftar", "daft-ar", "d-aftar"),
        ("«Nima qildi?» so'rog'iga javob bo'ladigan so'zni toping.", "yugurdi", "chiroyli", "daraxt", "bolalar"),
        ("So'zlar alifbo tartibida to'g'ri joylashgan qatorni toping.", "anor, behi, olma, uzum",
         "behi, anor, olma, uzum", "uzum, olma, behi, anor", "anor, olma, behi, uzum"),
        ("«Qanday?» so'rog'iga javob bo'ladigan so'zni toping.", "shirin", "asal", "yedi", "novvot"),
        ("Qaysi so'z uch bo'g'inli?", "qaldirg'och", "daftar", "gul", "olma"),
        ("Qaysi qatorda tugallangan gap berilgan?", "Bolalar bog'da o'ynadi.", "Katta va chiroyli",
         "Bog'da bolalar bilan", "Qizil olma va"),
        ("«Tosh» so'zining birinchi harfini almashtirib, odam tanasining a'zosini hosil qiling.",
         "bosh", "yosh", "tish", "qo'l"),
        ("Qaysi so'z ortiqcha?\nolma, nok, sabzi, uzum", "sabzi", "olma", "nok", "uzum"),
        ("So'zlardan to'g'ri gap tuzing: kitob, Nodira, o'qidi, qiziqarli", "Nodira qiziqarli kitob o'qidi.",
         "Kitob o'qidi qiziqarli Nodira.", "Qiziqarli o'qidi kitob Nodira.", "O'qidi Nodira kitob qiziqarli."),
        ("Topishmoqning javobini toping:\nQat-qat qatlama, aqling bo'lsa tashlama.", "kitob", "piyoz", "gilam",
         "ko'rpa"),
        ("Qaysi qatordagi so'zlarning barchasi hayvon nomi?", "ot, qo'y, sigir", "ot, gul, quyon",
         "it, olma, echki", "mushuk, stol, tulki"),
        ("Mos so'zni toping:\nPaxta – oq, ko'mir – ___", "qora", "yashil", "oq", "sariq"),
    ],
    ("ona_tili", 3): [
        ("Ot so'z turkumiga kiradigan so'zni toping.", "daraxt", "yozdi", "yashil", "besh"),
        ("Ko'plikdagi so'zni toping.", "kitoblar", "kitobim", "kitobcha", "kitobni"),
        ("Sifatni toping.", "baland", "tog'", "chiqdi", "yetti"),
        ("Son so'z turkumiga kiradigan so'zni toping.", "o'n ikki", "qizil", "uy", "keldi"),
        ("«Chiroyli» so'ziga ma'nodosh so'zni toping.", "go'zal", "xunuk", "katta", "aqlli"),
        ("«Issiq» so'ziga zid ma'noli so'zni toping.", "sovuq", "iliq", "quruq", "yorug'"),
        ("Fe'lni toping.", "o'qidi", "o'quvchi", "kitob", "qiziqarli"),
        ("«Gulchi» so'zining o'zagini toping.", "gul", "gulch", "chi", "gulchi"),
        ("«Ishchi» so'zi qaysi qo'shimcha yordamida yasalgan?", "-chi", "-i", "-lar", "-ni"),
        ("Undov gapni toping.", "Qanday go'zal bahor!", "Bahor keldimi?", "Bahor keldi.", "Bahor qachon keladi?"),
        ("Bosh harflar to'g'ri yozilgan gapni toping.", "Lola Samarqand shahrida yashaydi.",
         "lola Samarqand shahrida yashaydi.", "Lola samarqand shahrida yashaydi.",
         "Lola Samarqand Shahrida yashaydi."),
        ("«Bola kitob o'qidi» gapining egasini toping.", "bola", "kitob", "o'qidi", "kitob o'qidi"),
        ("Qaysi so'z to'g'ri yozilgan?", "do'stlar", "do'slar", "do'stilar", "dostlar"),
        ("Nuqtalar o'rniga mos qo'shimchani qo'ying:\nMen har kuni maktab... boraman.", "-ga", "-ni", "-da", "-ning"),
        ("Maqolni davom ettiring:\nMehnatning tagi – ___", "rohat", "charchoq", "uyqu", "o'yin"),
        ("Bu so'z ham sonni, ham odamning tana a'zosini bildiradi. Qaysi so'z?", "yuz", "qo'l", "o'n", "ko'z"),
        ("Qaysi so'z boshqa so'z turkumiga kiradi?\nyugurdi, sakradi, o'yinchoq, kuldi", "o'yinchoq", "yugurdi",
         "sakradi", "kuldi"),
        ("Teskarisiga o'qilganda ham o'zgarmaydigan so'zni toping.", "kiyik", "quyon", "tulki", "echki"),
        ("Mos so'zni toping:\nShifokor – kasalxona, o'qituvchi – ___", "maktab", "kitob", "o'quvchi", "do'kon"),
        ("So'zlar to'g'ri tartibda kelgan gapni toping.", "Bahorda qushlar issiq o'lkalardan qaytadi.",
         "Qushlar qaytadi bahorda o'lkalardan issiq.", "O'lkalardan bahorda issiq qaytadi qushlar.",
         "Qaytadi issiq qushlar o'lkalardan bahorda."),
    ],
    ("ona_tili", 4): [
        ("Atoqli otni toping.", "Buxoro", "shahar", "daryo", "kitob"),
        ("Olmoshni toping.", "men", "yaxshi", "uch", "keldi"),
        ("O'zbek tilida nechta kelishik bor?", "6", "5", "7", "4"),
        ("O'tgan zamondagi fe'lni toping.", "yozdim", "yozaman", "yozyapman", "yozmoqchiman"),
        ("«Do'st» so'ziga zid ma'noli so'zni toping.", "dushman", "o'rtoq", "qo'shni", "mehmon"),
        ("«Nechanchi?» so'rog'iga javob bo'ladigan so'zni toping.", "beshinchi", "beshta", "besh", "beshov"),
        ("Darak gap oxiriga qanday belgi qo'yiladi?", "Nuqta (.)", "So'roq belgisi (?)", "Vergul (,)",
         "Ikki nuqta (:)"),
        ("«Kitobni» so'zi qaysi kelishikda turibdi?", "Tushum kelishigi", "Bosh kelishik", "Jo'nalish kelishigi",
         "Chiqish kelishigi"),
        ("«-dan» qaysi kelishik qo'shimchasi?", "Chiqish kelishigi", "O'rin-payt kelishigi", "Jo'nalish kelishigi",
         "Qaratqich kelishigi"),
        ("Uyushiq bo'lakli gapni toping.", "Bog'da olma, nok va anor pishdi.", "Bog'da shirin olma pishdi.",
         "Olma bog'da tez pishdi.", "Bobom kecha bog'ga bordi."),
        ("Yasama so'zni toping.", "bilimdon", "daraxt", "kitob", "tosh"),
        ("Mos so'zni qo'ying:\nMening ___ juda qiziqarli.", "kitobim", "kitobing", "kitobi", "kitobimiz"),
        ("Qaysi so'z to'g'ri yozilgan?", "singlim", "singilim", "singlm", "siniglim"),
        ("Undalmani toping:\nAziz, eshikni yopib qo'y.", "Aziz", "eshikni", "yopib qo'y", "Gapda undalma yo'q"),
        ("Maqolni davom ettiring:\nYetti o'lchab, bir ___", "kes", "yoz", "ber", "ol"),
        ("«Og'zi qulog'ida» iborasi nimani bildiradi?", "Juda xursand", "Juda xafa", "Juda och", "Ko'p gapiradi"),
        ("Qaysi gapda «ot» so'zi hayvon nomini bildirmaydi?", "Karim, koptokni menga ot!", "Ot o'tloqda o'tlayapti.",
         "Bobom otni egarladi.", "Ot juda tez chopadi."),
        ("Faqat ma'nodosh so'zlar berilgan qatorni toping.", "botir, jasur, dovyurak", "katta, kichik, baland",
         "olma, nok, uzum", "keldi, ketdi, qoldi"),
        ("Qaysi juftlik qolganlaridan farq qiladi?", "chiroyli – go'zal", "uzun – qisqa", "kulmoq – yig'lamoq",
         "yaxshi – yomon"),
        ("Matnni o'qing: Anvar maktabga Salimdan oldin keldi. Salim esa Nodirdan oldin keldi.\n"
         "Maktabga eng oxirida kim keldi?", "Nodir", "Anvar", "Salim", "Aniqlab bo'lmaydi"),
    ],

    # ======================== INGLIZ TILI ========================
    ("ingliz", 2): [
        ("«Cat» so'zining tarjimasini toping.", "mushuk", "it", "qush", "baliq"),
        ("«Qizil» ingliz tilida qanday bo'ladi?", "red", "blue", "green", "yellow"),
        ("«Seven» qaysi son?", "7", "6", "8", "9"),
        ("«Ona» ingliz tilida qanday bo'ladi?", "mother", "father", "sister", "brother"),
        ("«Book» so'zining tarjimasini toping.", "kitob", "qalam", "sumka", "stol"),
        ("Uchrashganda qanday salomlashamiz?", "Hello!", "Goodbye!", "Thank you!", "Sorry!"),
        ("«Olma» ingliz tilida qanday bo'ladi?", "apple", "orange", "banana", "lemon"),
        ("Mos so'zni qo'ying:\nI ___ a pupil.", "am", "is", "are", "be"),
        ("Savolga mos javobni toping:\nWhat's your name?", "My name is Ali.", "I'm seven.", "It's a pen.",
         "I'm fine, thank you."),
        ("Savolga mos javobni toping:\nHow old are you?", "I'm eight.", "I'm Aziza.", "I'm fine.", "It's red."),
        ("«Uchta mushuk» ingliz tilida qanday bo'ladi?", "three cats", "three cat", "three cates", "threes cat"),
        ("Mos so'zni qo'ying:\nThis is ___ apple.", "an", "a", "am", "two"),
        ("Hisoblang: five + four = ?", "nine", "eight", "ten", "seven"),
        ("Tushib qolgan harfni toping:\nd _ g (it)", "o", "a", "i", "u"),
        ("Qaysi so'z ortiqcha?\ndog, cat, table, bird", "table", "dog", "cat", "bird"),
        ("Qatorni davom ettiring:\none, three, five, ___", "seven", "six", "eight", "nine"),
        ("Topishmoqning javobini toping:\nI am yellow. I am a fruit. Monkeys like me.", "banana", "lemon", "apple",
         "carrot"),
        ("Qatorni davom ettiring:\nA, C, E, G, ___", "I", "H", "J", "K"),
        ("Harflardan so'z tuzing: s, h, i, f", "fish", "frog", "bird", "duck"),
        ("Masalani yeching:\nTom has got three red balls and two blue balls. How many balls has he got?",
         "five", "three", "two", "six"),
    ],
    ("ingliz", 3): [
        ("«Monday» qaysi kun?", "dushanba", "seshanba", "yakshanba", "juma"),
        ("«Ko'z» ingliz tilida qanday bo'ladi?", "eye", "ear", "nose", "hand"),
        ("«Milk» so'zining tarjimasini toping.", "sut", "suv", "non", "choy"),
        ("«Shoes» so'zining tarjimasini toping.", "poyabzal", "shim", "ko'ylak", "shapka"),
        ("«Twelve» qaysi son?", "12", "20", "11", "2"),
        ("«Katta» ingliz tilida qanday bo'ladi?", "big", "small", "long", "short"),
        ("«Opa, singil» ingliz tilida qanday bo'ladi?", "sister", "brother", "mother", "aunt"),
        ("Mos so'zni qo'ying:\nShe ___ a doll.", "has got", "have got", "am", "are"),
        ("Mos so'zni qo'ying:\nBirds can ___.", "fly", "flies", "flying", "to fly"),
        ("Mos so'zni qo'ying:\nThere ___ two books on the table.", "are", "is", "am", "be"),
        ("«Child» so'zining ko'pligini toping.", "children", "childs", "childes", "childrens"),
        ("Savolga mos javobni toping:\nCan you swim?", "Yes, I can.", "Yes, I am.", "Yes, I do.", "Yes, it is."),
        ("«Mushuk quti ichida» gapiga mos so'zni qo'ying:\nThe cat is ___ the box.", "in", "on", "under", "next to"),
        ("Mos so'zni qo'ying («Men sabzini yoqtirmayman»):\nI ___ like carrots.", "don't", "doesn't", "isn't", "not"),
        ("Yesterday was Friday. What day is tomorrow?", "Sunday", "Saturday", "Thursday", "Monday"),
        ("Qaysi so'z ortiqcha?\njuice, milk, tea, bread", "bread", "juice", "milk", "tea"),
        ("Topishmoqning javobini toping:\nIt is very tall. It has got a long neck. It eats leaves.", "giraffe",
         "elephant", "monkey", "zebra"),
        ("Masalani yeching:\nI have got ten sweets. I give four sweets to my friend and eat one sweet. "
         "How many sweets have I got now?", "five", "six", "four", "seven"),
        ("Mos so'zni toping:\neye – see, ear – ___", "hear", "smell", "eat", "walk"),
        ("So'zlardan to'g'ri gap tuzing:\ncan / my / football / brother / play", "My brother can play football.",
         "My can brother play football.", "Football brother can my play.", "Can play my football brother."),
    ],
    ("ingliz", 4): [
        ("«Doctor» so'zining tarjimasini toping.", "shifokor", "o'qituvchi", "haydovchi", "oshpaz"),
        ("«Kutubxona» ingliz tilida qanday bo'ladi?", "library", "hospital", "shop", "school"),
        ("«January» qaysi oy?", "yanvar", "iyun", "iyul", "fevral"),
        ("«Yomg'irli» ingliz tilida qanday bo'ladi?", "rainy", "sunny", "windy", "snowy"),
        ("«Fifty» qaysi son?", "50", "15", "5", "500"),
        ("«Hot» so'ziga zid ma'noli so'zni toping.", "cold", "warm", "big", "new"),
        ("«Nonushta» ingliz tilida qanday bo'ladi?", "breakfast", "lunch", "dinner", "supper"),
        ("Mos so'zni qo'ying:\nHe ___ to school every day.", "goes", "go", "going", "gone"),
        ("Mos so'zni qo'ying:\nThey ___ playing football now.", "are", "is", "am", "do"),
        ("«Half past seven» soat necha?", "7:30", "7:15", "6:30", "7:45"),
        ("Mos so'zni qo'ying:\nAn elephant is ___ than a dog.", "bigger", "big", "biggest", "more big"),
        ("Mos so'zni qo'ying:\n– ___ do you live?\n– I live in Tashkent.", "Where", "What", "Who", "When"),
        ("«Mouse» (sichqon) so'zining ko'pligini toping.", "mice", "mouses", "mouse", "mices"),
        ("Mos so'zni qo'ying:\n___ she like milk?", "Does", "Do", "Is", "Are"),
        ("Ann is taller than Kate. Kate is taller than Lucy. Who is the shortest?", "Lucy", "Ann", "Kate",
         "We don't know"),
        ("Qaysi so'z ortiqcha?\nMonday, Friday, March, Sunday", "March", "Monday", "Friday", "Sunday"),
        ("The film starts at five o'clock. It is two hours long. What time does it finish?", "At seven o'clock",
         "At six o'clock", "At eight o'clock", "At three o'clock"),
        ("Gapni to'ldiring:\nMy mother's brother is my ___.", "uncle", "aunt", "grandfather", "cousin"),
        ("Which month comes between August and October?", "September", "July", "November", "June"),
        ("Matnni o'qing va savolga javob bering:\nTom doesn't like apples or bananas. He likes oranges. "
         "His sister likes apples.\nWhat fruit does Tom like?", "oranges", "apples", "bananas", "lemons"),
    ],

    # ======================== TABIIY FAN ========================
    ("tabiiy", 2): [
        ("Qaysi faslda daraxtlarning barglari sarg'ayib to'kiladi?", "kuz", "bahor", "yoz", "qish"),
        ("Tirik mavjudotni toping.", "mushuk", "tosh", "stol", "koptok"),
        ("Hidni qaysi a'zo yordamida sezamiz?", "burun", "quloq", "ko'z", "til"),
        ("O'simlikning qaysi qismi odatda tuproq ichida bo'ladi?", "ildiz", "barg", "gul", "meva"),
        ("Uy hayvonini toping.", "sigir", "bo'ri", "tulki", "ayiq"),
        ("Yerga yorug'lik va issiqlikni nima beradi?", "Quyosh", "Oy", "bulut", "shamol"),
        ("Qushni toping.", "laylak", "kapalak", "quyon", "baliq"),
        ("O'simlik o'sishi uchun nimalar kerak?", "suv, yorug'lik va havo", "faqat suv", "faqat tosh va qum",
         "muz va qorong'ilik"),
        ("Suv muzlaganda nimaga aylanadi?", "muzga", "bug'ga", "bulutga", "qumga"),
        ("Qaysi hayvon qishda uyquga ketadi?", "tipratikan", "it", "quyon", "bo'ri"),
        ("O'txo'r hayvonni toping.", "quyon", "bo'ri", "sher", "yo'lbars"),
        ("Havo harorati qaysi asbob bilan o'lchanadi?", "termometr", "soat", "tarozi", "chizg'ich"),
        ("Qaysi qush kuzda issiq o'lkalarga uchib ketadi?", "qaldirg'och", "chumchuq", "musicha", "tovuq"),
        ("Tishni kamida necha marta yuvish kerak?", "kuniga 2 marta", "haftasiga 1 marta", "oyiga 1 marta",
         "yiliga 2 marta"),
        ("Kapalakning rivojlanishi to'g'ri ko'rsatilgan qatorni toping.", "tuxum → qurt → g'umbak → kapalak",
         "qurt → tuxum → kapalak → g'umbak", "g'umbak → tuxum → qurt → kapalak",
         "tuxum → kapalak → qurt → g'umbak"),
        ("Nima uchun kunduzi yulduzlar ko'rinmaydi?", "Quyosh yorug'ligi juda kuchli bo'lgani uchun",
         "Yulduzlar kunduzi o'chib qolgani uchun", "Yulduzlar kunduzi uzoqqa ketgani uchun",
         "Yulduzlar Oyning ichiga kirgani uchun"),
        ("Qaysi biri ortiqcha?\nkapalak, asalari, chumchuq, chumoli", "chumchuq", "kapalak", "asalari", "chumoli"),
        ("Ikkita bir xil gulning biri deraza oldida, ikkinchisi xuddi shu xonadagi qorong'i shkafda turdi. "
         "Ikkalasiga bir xil suv quyildi. Shkafdagi gul so'lib qoldi. Unga nima yetishmadi?",
         "yorug'lik", "suv", "tuproq", "gultuvak"),
        ("«Kim kimni yeydi?» zanjiri to'g'ri tuzilgan qatorni toping.", "o't → quyon → tulki",
         "tulki → o't → quyon", "quyon → o't → tulki", "o't → tulki → quyon"),
        ("Qorbobo issiq xonaga olib kirilsa, nima bo'ladi?", "Erib, suvga aylanadi", "Kattalashadi",
         "Toshga aylanadi", "Hech narsa o'zgarmaydi"),
    ],
    ("tabiiy", 3): [
        ("Suvning gaz holatini toping.", "bug'", "muz", "qor", "do'l"),
        ("Qaysi a'zo butun tanaga qon haydaydi?", "yurak", "o'pka", "oshqozon", "miya"),
        ("Odam qaysi a'zo yordamida nafas oladi?", "o'pka", "yurak", "jigar", "buyrak"),
        ("O'simlik oziq moddalarni asosan qaysi qismida hosil qiladi?", "bargida", "ildizida", "gulida", "urug'ida"),
        ("Qattiq jismni toping.", "tosh", "suv", "havo", "sut"),
        ("Yer qaysi yulduz atrofida aylanadi?", "Quyosh", "Oy", "Mars", "Qutb yulduzi"),
        ("Magnit qaysi buyumni tortadi?", "temir mix", "yog'och chizg'ich", "plastik qoshiq", "qog'oz"),
        ("Suv odatda necha gradusda qaynaydi?", "100 °C", "0 °C", "50 °C", "200 °C"),
        ("Bir sutka necha soat?", "24", "12", "30", "48"),
        ("Bulutlar nimadan tashkil topgan?", "mayda suv tomchilari va muz zarralaridan", "paxtadan", "tutundan",
         "qumdan"),
        ("Baliqlar nima yordamida nafas oladi?", "jabra", "o'pka", "suzgich qanot", "dum"),
        ("Sutemizuvchi hayvonni toping.", "ko'rshapalak", "burgut", "ilon", "qurbaqa"),
        ("Qaysi buyum elektr tokini yaxshi o'tkazadi?", "mis sim", "rezina qo'lqop", "yog'och tayoq",
         "plastik qopqoq"),
        ("Vitaminlarga eng boy mahsulotlarni toping.", "meva va sabzavotlar", "konfetlar", "chipslar",
         "gazli ichimliklar"),
        ("Kun va tun nima uchun almashadi?", "Yer o'z o'qi atrofida aylangani uchun",
         "Quyosh Yer atrofida aylangani uchun", "Oy Quyoshni to'sib qo'ygani uchun",
         "Bulutlar Quyoshni yopgani uchun"),
        ("Nima uchun yog'och taxta suvda cho'kmaydi, temir mix esa cho'kadi?",
         "Bir xil hajmda yog'och suvdan yengil, temir esa og'ir", "Yog'och doim temirdan katta",
         "Temir yaltiroq bo'lgani uchun", "Yog'och quruq bo'lgani uchun"),
        ("Bog'dagi hasharotxo'r qushlar butunlay yo'qolib qolsa, nima bo'ladi?", "Zararkunanda hasharotlar ko'payadi",
         "Zararkunanda hasharotlar yo'qoladi", "Daraxtlar ikki baravar tez o'sadi", "Hech narsa o'zgarmaydi"),
        ("Quyoshli kunda soya qaysi paytda eng qisqa bo'ladi?", "tushda", "ertalab", "kechqurun",
         "Quyosh botayotganda"),
        ("Suvda erigan tuzni suvdan qanday ajratib olish mumkin?", "suvni bug'latib", "magnit yordamida",
         "qoshiq bilan aralashtirib", "suvni boshqa idishga quyib"),
        ("Yuvilgan ho'l kiyim qayerda tezroq quriydi?", "quyoshli va shamolli joyda", "sovuq va nam xonada",
         "soya va shamolsiz joyda", "yopiq sumka ichida"),
    ],
    ("tabiiy", 4): [
        ("Quyoshga eng yaqin sayyorani toping.", "Merkuriy", "Venera", "Mars", "Yer"),
        ("Yerning tabiiy yo'ldoshini toping.", "Oy", "Mars", "Quyosh", "Venera"),
        ("Yer yuzidagi eng katta okeanni toping.", "Tinch okeani", "Atlantika okeani", "Hind okeani",
         "Shimoliy Muz okeani"),
        ("Quyosh sistemasida nechta sayyora bor?", "8", "7", "9", "10"),
        ("Odam tanasiga tayanch bo'lib, uning shaklini nima saqlaydi?", "skelet", "qon", "soch", "tirnoq"),
        ("Ufq tomonlari qaysi asbob yordamida aniqlanadi?", "kompas", "termometr", "tarozi", "soat"),
        ("«Qizil kitob»ga nimalar kiritiladi?", "Yo'qolib ketish xavfi ostidagi o'simlik va hayvonlar",
         "Eng katta hayvonlar", "Barcha uy hayvonlari", "Faqat qizil rangli gullar"),
        ("Yer Quyosh atrofini taxminan qancha vaqtda bir marta aylanib chiqadi?", "365 kunda", "30 kunda",
         "24 soatda", "7 kunda"),
        ("O'simliklar yorug'likda oziq hosil qilganda havoga qaysi gazni chiqaradi?", "kislorod",
         "karbonat angidrid", "azot", "tabiiy gaz"),
        ("Qayta tiklanadigan energiya manbasini toping.", "shamol", "ko'mir", "neft", "tabiiy gaz"),
        ("Yuqoriga otilgan koptok nima uchun yerga qaytib tushadi?", "Yer uni o'ziga tortgani uchun",
         "Havo uni itargani uchun", "Koptok yumaloq bo'lgani uchun", "Koptok charchagani uchun"),
        ("Ovqatning tanadagi yo'li to'g'ri ko'rsatilgan qatorni toping.", "og'iz → qizilo'ngach → oshqozon → ichak",
         "og'iz → oshqozon → qizilo'ngach → ichak", "og'iz → ichak → oshqozon → qizilo'ngach",
         "qizilo'ngach → og'iz → ichak → oshqozon"),
        ("O'zbekiston hududida joylashgan cho'lni toping.", "Qizilqum", "Sahroi Kabir", "Gobi", "Atakama"),
        ("Tuyaning o'rkachida nima to'planadi?", "yog'", "suv", "sut", "havo"),
        ("Oziq zanjiri: bug'doy → sichqon → ilon. Ilonlar juda kamayib ketsa, avval nima bo'ladi?",
         "Sichqonlar ko'payadi, bug'doy kamayadi", "Sichqonlar kamayadi, bug'doy ko'payadi",
         "Sichqonlar ham, bug'doy ham ko'payadi", "Hech narsa o'zgarmaydi"),
        ("Yil fasllari nima uchun almashadi?", "Yer o'qi qiya bo'lib, Quyosh atrofida aylangani uchun",
         "Oy Yer atrofida aylangani uchun", "Quyosh yozda kattalashgani uchun",
         "Shamol yo'nalishi o'zgargani uchun"),
        ("Nima uchun avval chaqmoqni ko'rib, keyin momaqaldiroqni eshitamiz?",
         "Yorug'lik tovushdan tezroq tarqalgani uchun", "Tovush yorug'likdan tezroq tarqalgani uchun",
         "Momaqaldiroq chaqmoqdan ancha keyin hosil bo'lgani uchun", "Quloq ko'zdan pastda joylashgani uchun"),
        ("Nima uchun odam Oyda Yerdagidan balandroq sakray oladi?", "Oyning tortish kuchi kichikroq bo'lgani uchun",
         "Oyda shamol kuchli bo'lgani uchun", "Oy Yerdan katta bo'lgani uchun", "Oyda havo zich bo'lgani uchun"),
        ("Bir xil miqdordagi shakar issiq va sovuq suvga solindi. Nima kuzatiladi?", "Issiq suvda tezroq eriydi",
         "Sovuq suvda tezroq eriydi", "Ikkalasida bir vaqtda eriydi", "Ikkalasida ham erimaydi"),
        ("Yonib turgan sham ustiga stakan to'nkarib qo'yilsa, nima bo'ladi?", "Kislorod kamayib, sham o'chadi",
         "Sham kuchliroq yonadi", "Sham o'zgarmay yonaveradi", "Stakan suvga to'ladi"),
    ],
}


SAVOLLAR.update(SAVOLLAR_1SINF)
SAVOLLAR_2.update(INFORMATIKA_2)
TESTLAR = {1: SAVOLLAR, 2: SAVOLLAR_2}

# 0018-migratsiyada qo'shilgan testlar. TESTLAR'ga qo'shilmaydi: aks holda toza bazada eski migratsiyalar
# (0014, 0016) ularni boshqa muddat bilan yaratib qo'yadi.
QOSHIMCHA = {
    1: {**{("rus", s): RUS_TILI[s, 1] for s in (1, 2, 3, 4)},
        **{("informatika", s): INFORMATIKA_1[s] for s in (1, 2, 3, 4)}},
    2: {("rus", s): RUS_TILI[s, 2] for s in (1, 2, 3, 4)},
}


def test_nomi(fan, sinf, test=1):
    return f"Yosh bilimdonlar MEGM – {test}-test: {FANLAR[fan][0]} ({sinf}-sinf)"


def tayyor_savollar(fan, sinf, test=1):
    """Variantlari aralashtirilgan savollar: (matn, [A, B, C, D], to'g'ri harf, ball).

    To'g'ri javoblar har testda A, B, C, D ga teng (5 tadan) taqsimlanadi.
    """
    r = random.Random(f"{fan}-{sinf}" if test == 1 else f"{fan}-{sinf}-{test}")
    harflar = list("ABCD" * 5)
    r.shuffle(harflar)
    natija = []
    savollar = TESTLAR[test].get((fan, sinf)) or QOSHIMCHA[test][fan, sinf]
    for (matn, togri, *xatolar), harf, ball in zip(savollar, harflar, BALLAR, strict=True):
        variantlar = list(xatolar)
        r.shuffle(variantlar)
        variantlar.insert("ABCD".index(harf), togri)
        natija.append((matn, variantlar, harf, ball))
    return natija


def demo_savollar(fan):
    """Demo test savollari: 10 ta, variantlari aralashtirilgan, to'g'ri javoblar A–D ga taqsimlangan."""
    from .demo_va_informatika import DEMO_BALLAR, DEMOLAR
    r = random.Random(f"demo-{fan}")
    harflar = list("ABCD" * 3)[:len(DEMOLAR[fan])]
    r.shuffle(harflar)
    natija = []
    for (matn, togri, *xatolar), harf, ball in zip(DEMOLAR[fan], harflar, DEMO_BALLAR, strict=True):
        variantlar = list(xatolar)
        r.shuffle(variantlar)
        variantlar.insert("ABCD".index(harf), togri)
        natija.append((matn, variantlar, harf, ball))
    return natija
