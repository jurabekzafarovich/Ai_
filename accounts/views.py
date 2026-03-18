from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from profiles.models import PsychologicalProfile
from users.models import UserProfile

from .forms import RegisterForm, UzbekAuthenticationForm


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = UzbekAuthenticationForm
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("chat-page")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.first_name = form.cleaned_data["first_name"]
            user.save()

            profile = UserProfile.objects.create(
                auth_user=user,
                first_name=form.cleaned_data["first_name"],
                age=form.cleaned_data.get("age") or None,
                gender=form.cleaned_data.get("gender") or "",
            )
            PsychologicalProfile.objects.create(user=profile)
            login(request, user)
            return redirect("chat-page")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def account_home(request):
    return redirect("chat-page")


def public_home(request):
    if request.user.is_authenticated:
        return redirect("chat-page")
    return redirect("accounts:login")
