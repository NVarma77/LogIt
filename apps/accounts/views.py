from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from apps.accounts.forms import AccountForm, DeleteAccountForm, SignupForm
from apps.accounts.requests import AuthenticatedRequest
from apps.accounts.services import register_user


def signup(request: HttpRequest) -> HttpResponse:
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            user = register_user(**form.cleaned_data)
        except ValidationError as e:
            # Show rule errors (taken, reserved, weak password) on the form.
            form.add_error(None, e)
        else:
            login(request, user)
            return redirect("my_lists")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def me(request: AuthenticatedRequest) -> HttpResponse:
    form = AccountForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Saved.")
        return redirect("me")
    return render(request, "accounts/me.html", {"form": form})


class ChangePassword(SuccessMessageMixin, PasswordChangeView):  # type: ignore[type-arg]
    """Django's own view: checks the old password, applies the password rules, and logs out every
    other device."""

    template_name = "accounts/change_password.html"
    success_url = reverse_lazy("me")
    success_message = "Password changed. Your other devices are logged out."


@login_required
def delete_account(request: AuthenticatedRequest) -> HttpResponse:
    form = DeleteAccountForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if request.user.check_password(form.cleaned_data["current_password"]):
            # Their lists and everything on them go too. Topics stay, without a creator.
            request.user.delete()
            logout(request)
            messages.success(request, "Your account is deleted.")
            return redirect("login")
        form.add_error("current_password", "That's not your password.")
    return render(request, "accounts/delete_account.html", {"form": form})
