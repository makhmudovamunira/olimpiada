from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import LOGIN_YORDAM, User


class LoginTekshiruv:
    """Login boshqa foydalanuvchinikiga katta-kichik harfdan qat'i nazar o'xshamasin (Ali2016 = ali2016)."""

    def clean_username(self):
        login = self.cleaned_data.get("username", "")
        if login and User.objects.filter(username__iexact=login).exists():
            raise forms.ValidationError("Bu login band. Boshqa login tanlang.")
        return login

LABELS = {
    "first_name": "Ism",
    "last_name": "Familiya",
    "username": "Login (kirish uchun nom)",
}
HELP = {
    "username": LOGIN_YORDAM,
    "maktab": "Masalan: Toshkent shahar, 110-maktab",
}


class OquvchiRoyxatForm(LoginTekshiruv, UserCreationForm):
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


class OqituvchiRoyxatForm(LoginTekshiruv, UserCreationForm):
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
