from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=120, required=True)
    age = forms.IntegerField(min_value=6, max_value=100, required=False)
    gender = forms.ChoiceField(
        choices=[("", "Tanlang"), ("erkak", "Erkak"), ("ayol", "Ayol")],
        required=False,
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "age", "gender", "password1", "password2")


class UzbekAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label="Login")
    password = forms.CharField(label="Parol", widget=forms.PasswordInput)
