from django.urls import path

from .views import UserLoginView, UserLogoutView, account_home, public_home, register_view


app_name = "accounts"

urlpatterns = [
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("register/", register_view, name="register"),
    path("", account_home, name="home"),
    path("entry/", public_home, name="entry"),
]
