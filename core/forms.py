from django.contrib.auth.forms import UserCreationForm

from .models import User


class RoyxatForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "sinf", "maktab", "hudud", "telefon", "username")
        labels = {
            "first_name": "Ism",
            "last_name": "Familiya",
            "username": "Login (kirish uchun nom)",
        }
        help_texts = {
            "username": "Faqat lotin harflari, raqamlar va @ . + - _ belgilari. Masalan: ali2016",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom in ("first_name", "last_name", "sinf", "maktab"):
            self.fields[nom].required = True
        self.fields["sinf"].empty_label = None
        self.fields["sinf"].choices = [("", "— Sinfni tanlang —")] + list(self.fields["sinf"].choices)[1:]
