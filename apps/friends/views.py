from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.requests import AuthenticatedRequest
from apps.friends.forms import FindForm
from apps.friends.models import Friendship
from apps.friends.services import add_friend, between, friends_of, remove_friend
from apps.lists.models import List


@login_required
def friends(request: AuthenticatedRequest) -> HttpResponse:
    form = FindForm(request.GET or None)
    if form.is_valid():
        # The whole username only, so nobody can browse everyone who's here.
        username = form.cleaned_data["find"].removeprefix("@")
        person = User.objects.filter(username__iexact=username).first()
        if person is not None:
            return redirect("profile", person.username)
        form.add_error("find", "Nobody has that username.")
    waiting = Friendship.objects.filter(accepted_at=None).order_by("-created_at")
    return render(
        request,
        "friends/friends.html",
        {
            "form": form,
            "asked_you": waiting.filter(to_user=request.user).select_related("from_user"),
            "friends": friends_of(request.user).order_by("username"),
            "you_asked": waiting.filter(from_user=request.user).select_related("to_user"),
        },
    )


def profile(request: HttpRequest, username: str) -> HttpResponse:
    # Called "person" because "user" is whoever is logged in, on every page.
    person = get_object_or_404(User, username__iexact=username)
    friendship = None
    if request.user.is_authenticated:
        friendship = between(request.user, person).first()
    return render(
        request,
        "friends/profile.html",
        {
            "person": person,
            "friendship": friendship,
            "lists": List.objects.visible_to(request.user).filter(owner=person).for_cards(),
        },
    )


def someone_else(request: AuthenticatedRequest, username: str) -> User:
    """The person whose button was pressed. You can't add or remove yourself."""
    others = User.objects.exclude(pk=request.user.pk)
    person: User = get_object_or_404(others, username__iexact=username)
    return person


@login_required
@require_POST
def add(request: AuthenticatedRequest, username: str) -> HttpResponse:
    person = someone_else(request, username)
    if add_friend(request.user, person):
        messages.success(request, f"You and {person.username} are friends.")
    else:
        messages.success(request, f"You asked {person.username} to be friends.")
    return redirect("friends")


@login_required
@require_POST
def remove(request: AuthenticatedRequest, username: str) -> HttpResponse:
    person = someone_else(request, username)
    remove_friend(request.user, person)
    messages.success(request, f"Removed {person.username}.")
    return redirect("friends")
