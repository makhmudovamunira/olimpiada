from django.contrib.auth.forms import UserCreationForm

from .models import User

LABELS = {
    "first_name": "Ism",
    "last_name": "Familiya",
    "username": "Login (kirish uchun nom)",
}
HELP = {
    "username": "Faqat lotin harflari, raqamlar va @ . + - _ belgilari. Masalan: ali2016",
    "maktab": "Masalan: Toshkent shahar, 110-maktab",
}


class OquvchiRoyxatForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "sinf", "maktab", "hudud", "telefon", "username")
        labels = LABELS
        help_texts = HELP

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom in ("first_name", "last_name", "sinf", "maktab"):
            self.fields[nom].required = True
        self.fields["sinf"].choices = [("", "— Sinfni tanlang —")] + list(self.fields["sinf"].choices)[1:]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.rol = User.Rol.OQUVCHI
        if commit:
            user.save()
        return user


class OqituvchiRoyxatForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "fan", "maktab", "hudud", "telefon", "username")
        labels = {**LABELS, "fan": "Qaysi fandan dars berasiz"}
        help_texts = {**HELP, "fan": "Masalan: Boshlang'ich ta'lim, Matematika"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom in ("first_name", "last_name", "maktab"):
            self.fields[nom].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.rol = User.Rol.OQITUVCHI
        user.sinf = None
        if commit:
            user.save()
        return user
