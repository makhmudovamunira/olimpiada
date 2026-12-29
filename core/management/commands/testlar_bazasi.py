from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core import testlar_bazasi as baza
from core.models import BAZA_FANLARI, SINFLAR, Olympiad, Paket, Question


class Command(BaseCommand):
    help = "«Testlar bazasi»dagi yangi testlarni bazaga qo'shadi. Borlariga tegmaydi — qayta ishga tushirish xavfsiz."

    def add_arguments(self, parser):
        parser.add_argument("--kechikish", type=int, default=0,
                            help="Yangi testlar necha daqiqadan keyin ochiladi (deploy paytida eski kod ularni tekin ko'rsatmasligi uchun)")

    def handle(self, *args, **options):
        nomlar = {kod: nom for kod, nom, _ in BAZA_FANLARI}
        for raqam, (mavzu, belgi) in baza.MAVZULAR.items():
            for sinf, _ in SINFLAR:
                Paket.objects.get_or_create(raqam=raqam, sinf=sinf, defaults={"mavzu": mavzu, "belgi": belgi})
        boshlanish = timezone.now() + timedelta(minutes=options["kechikish"])
        yangi = 0
        for (raqam, sinf), fanlar in baza.hammasi().items():
            paket = Paket.objects.get(raqam=raqam, sinf=sinf)
            bor = set(paket.testlar.values_list("fan", flat=True))
            with transaction.atomic():  # test yo to'liq qo'shiladi, yo umuman qo'shilmaydi
                for fan, savollar in fanlar.items():
                    if fan in bor:
                        continue
                    o = Olympiad.objects.create(
                        nomi=f"Testlar bazasi – {raqam}-test: {nomlar[fan]} ({sinf}-sinf)", paket=paket, fan=fan, sinf=sinf,
                        davomiyligi=45, monitoring=True, elon_qilingan=True, natijani_korsatish=True, boshlanish=boshlanish,
                        tavsif=f"«{paket.mavzu}» mavzusida 20 ta savol, har biri 5 ball — jami 100 ball.",
                    )
                    Question.objects.bulk_create([
                        Question(olympiad=o, tartib=i, matn=matn, variant_a=v[0], variant_b=v[1], variant_c=v[2],
                                 variant_d=v[3], togri=harf, ball=baza.SAVOL_BALI)
                        for i, (matn, v, harf) in enumerate(baza.tayyorla(raqam, sinf, fan, savollar), 1)
                    ])
                    yangi += 1
        self.stdout.write(f"Testlar bazasi: {yangi} ta yangi fan testi qo'shildi, jami {Olympiad.objects.filter(paket__isnull=False).count()} ta")
