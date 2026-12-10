"""Telegram botni saytga ulaydi (webhook). build.sh har deployda ishga tushiradi.

TELEGRAM_BOT_TOKEN bo'lmasa — hech narsa qilmaydi.
"""
import os

from django.conf import settings
from django.core.management.base import BaseCommand
from django.urls import reverse

from core import telegram


class Command(BaseCommand):
    help = "Telegram bot webhook'ini o'rnatadi"

    def add_arguments(self, parser):
        parser.add_argument("--url", help="Sayt manzili, masalan https://olimpiada-x3j1.onrender.com")

    def handle(self, *args, **opts):
        if not settings.TELEGRAM_BOT_TOKEN:
            self.stdout.write("TELEGRAM_BOT_TOKEN yo'q — bot ulanmadi.")
            return
        sayt = opts.get("url") or os.environ.get("RENDER_EXTERNAL_URL") or os.environ.get(
            "SAYT_URL", "https://olimpiada-x3j1.onrender.com")
        url = sayt.rstrip("/") + reverse("telegram_webhook")
        try:
            telegram.api("setWebhook", {
                "url": url,
                "secret_token": telegram.webhook_siri(),
                "allowed_updates": ["message", "callback_query"],
            })
        except Exception as e:
            # Bot ulanmasa ham deploy to'xtamasin
            self.stderr.write(f"Telegram botni ulab bo'lmadi: {e}")
            return
        self.stdout.write(self.style.SUCCESS(f"Telegram bot ulandi: {url}"))
        if not settings.TELEGRAM_ADMIN_CHAT_ID:
            self.stdout.write("Eslatma: TELEGRAM_ADMIN_CHAT_ID yo'q. Botga /start yozing — u chat ID'ni aytadi.")
