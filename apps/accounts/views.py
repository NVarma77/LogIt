from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from apps.accounts.forms import SignupForm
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
            return redirect("me")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def me(request: HttpRequest) -> HttpResponse:
    return render(request, "accounts/me.html")
