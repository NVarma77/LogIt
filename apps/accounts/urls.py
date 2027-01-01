from django.contrib.auth import views as auth_views
from django.urls import path

from apps.accounts import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", views.Login.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("forgot/", views.ForgotPassword.as_view(), name="forgot_password"),
    path("forgot/sent/", views.ForgotPasswordSent.as_view(), name="forgot_password_sent"),
    path("reset/<uidb64>/<token>/", views.ResetPassword.as_view(), name="reset_password"),
    path("me/", views.me, name="me"),
    path("me/password/", views.ChangePassword.as_view(), name="change_password"),
    path("me/delete/", views.delete_account, name="delete_account"),
]
