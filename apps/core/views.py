from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render


def home(request: HttpRequest) -> HttpResponse:
    """What LogIt is, for visitors. Signed-in people go straight to their lists."""
    if request.user.is_authenticated:
        return redirect("my_lists")
    return render(request, "home.html")


def credits(request: HttpRequest) -> HttpResponse:
    """Who made the pictures on the front page."""
    return render(request, "credits.html")
