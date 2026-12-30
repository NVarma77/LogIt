from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.accounts.requests import AuthenticatedRequest
from apps.catalog.models import Topic
from apps.catalog.services import find_topic
from apps.friends.services import between
from apps.lists.forms import EntryForm, ListSettingsForm, NewListForm, ToTryForm
from apps.lists.models import Entry, List, ToTry
from apps.lists.services import add_entry, add_to_try, create_list, save_entry, save_list
from apps.search.services import suggest_topics


@login_required
def my_lists(request: AuthenticatedRequest) -> HttpResponse:
    lists = List.objects.filter(owner=request.user).for_cards()
    # The form posts to new_list, which also shows any errors and suggestions.
    return render(request, "lists/my_lists.html", {"lists": lists, "form": NewListForm()})


def pick_topic(request: HttpRequest, suggestions: list[Topic]) -> tuple[bool, Topic | None]:
    """Reads the "Did you mean" buttons: is the topic decided, and which suggestion was picked?"""
    choice = request.POST.get("choice")  # A suggested topic's id, or "new".
    # Only a topic that was actually suggested can be picked.
    picked = next((t for t in suggestions if str(t.pk) == choice), None)
    return not suggestions or choice is not None, picked


@login_required
def new_list(request: AuthenticatedRequest) -> HttpResponse:
    form = NewListForm(request.POST or None)
    suggestions: list[Topic] = []
    if request.method == "POST" and form.is_valid():
        category, query = form.cleaned_data["category"], form.cleaned_data["topic"]
        # No suggestions for an exact match: that topic is simply reused.
        if find_topic(category=category, name=query) is None:
            suggestions = suggest_topics(query, category)
        decided, picked = pick_topic(request, suggestions)
        if decided:
            try:
                created = create_list(
                    owner=request.user,
                    category=category,
                    topic_name=query,
                    visibility=form.cleaned_data["visibility"],
                    suggested=suggestions,
                    picked=picked,
                )
            except ValidationError as e:
                form.add_error(None, e)
            else:
                text = f"{created.topic} is ready. Log your first one below."
                messages.success(request, text, extra_tags="created")
                return redirect("list_detail", pk=created.pk)
    return render(request, "lists/new_list.html", {"form": form, "suggestions": suggestions})


def list_detail(request: HttpRequest, pk: int) -> HttpResponse:
    # 404 (not 403) for lists you can't see, so private lists don't reveal they exist.
    the_list = get_object_or_404(
        List.objects.visible_to(request.user).select_related("owner", "topic__category"), pk=pk
    )
    entries = Entry.objects.filter(list=the_list).select_related("item").order_by("-date", "-pk")
    # sorted() keeps equal ratings in their original order, so the newer entry wins a tie.
    top3 = sorted(entries, key=lambda e: e.rating, reverse=True)[:3]
    average = sum(e.rating for e in entries) / len(entries) if entries else None
    # How many entries got 1 star, 2 stars, ... 5 stars.
    spread = [sum(e.rating == stars for e in entries) for stars in range(1, 6)]
    queue = ToTry.objects.filter(list=the_list).select_related("item").order_by("-created_at")
    is_owner = the_list.owner == request.user
    return render(
        request,
        "lists/list_detail.html",
        {
            "list": the_list,
            "entries": entries,
            "top3": top3,
            "average": average,
            "spread": spread,
            "most": max(spread),
            "queue": queue,
            # new_entry and new_to_try leave these notes. Taking them out means the new row is
            # only animated once.
            "just_logged": request.session.pop("just_logged", None),
            "just_queued": request.session.pop("just_queued", None),
            "is_owner": is_owner,
            "can_add_friend": request.user.is_authenticated
            and not is_owner
            and not between(request.user, the_list.owner).exists(),
            # These post to new_entry and new_to_try, which also show any errors.
            "form": EntryForm(),
            "to_try_form": ToTryForm(),
        },
    )


# Edit/delete pages look up through the owner, so anyone else gets a 404.


@login_required
def edit_list(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    topic, category = the_list.topic, the_list.topic.category
    form = ListSettingsForm(request.POST or None, instance=the_list, initial={"topic": topic.name})
    suggestions: list[Topic] = []
    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["topic"]
        if find_topic(category=category, name=name) is None:
            # Not the topic it already has, and none from another category: that's where the items
            # on this list live.
            similar = suggest_topics(name, category)
            suggestions = [t for t in similar if t != topic and t.category == category]
        decided, picked = pick_topic(request, suggestions)
        if decided:
            try:
                save_list(
                    the_list,
                    category=category,
                    topic_name=name,
                    suggested=suggestions,
                    picked=picked,
                )
            except ValidationError as e:
                form.add_error(None, e)
                the_list.refresh_from_db()  # The page still shows what's really saved.
            else:
                messages.success(request, "Saved.")
                return redirect("list_detail", pk=the_list.pk)
    return render(
        request,
        "lists/list_edit.html",
        {"form": form, "list": the_list, "suggestions": suggestions},
    )


@login_required
@require_POST
def delete_list(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    # Deletes its entries and queue too; the topic and items stay, since others may use them.
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    the_list.delete()
    messages.success(request, f"Deleted {the_list.topic}.")
    return redirect("my_lists")


@login_required
def new_entry(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    # "Rate it" in the queue links here with ?item=..., so the name is already filled in.
    form = EntryForm(request.POST or None, initial={"item": request.GET.get("item")})
    if request.method == "POST" and form.is_valid():
        try:
            entry = add_entry(
                the_list=the_list,
                item_name=form.cleaned_data["item"],
                rating=form.cleaned_data["rating"],
                review=form.cleaned_data["review"],
                date=form.cleaned_data["date"],
            )
        except ValidationError as e:
            form.add_error(None, e)
        else:
            messages.success(request, f"Logged {entry.item}.")
            request.session["just_logged"] = entry.pk
            return redirect("list_detail", pk=the_list.pk)
    return render(request, "lists/entry_form.html", {"form": form, "list": the_list})


@login_required
def edit_entry(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    entry = get_object_or_404(Entry, pk=pk, list__owner=request.user)
    form = EntryForm(request.POST or None, instance=entry, initial={"item": entry.item.name})
    if request.method == "POST" and form.is_valid():
        try:
            save_entry(entry, form.cleaned_data["item"])
        except ValidationError as e:
            form.add_error(None, e)
            entry.refresh_from_db()  # The page still shows what's really saved.
        else:
            messages.success(request, "Saved.")
            return redirect("list_detail", pk=entry.list_id)
    return render(
        request, "lists/entry_form.html", {"form": form, "list": entry.list, "entry": entry}
    )


@login_required
@require_POST
def delete_entry(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    entry = get_object_or_404(Entry, pk=pk, list__owner=request.user)
    entry.delete()
    messages.success(request, f"Deleted {entry.item}.")
    return redirect("list_detail", pk=entry.list_id)


def to_try_section(the_list: List) -> str:
    """The list page, scrolled to the queue, so adding or removing keeps your place."""
    return reverse("list_detail", args=[the_list.pk], fragment="to-try")


@login_required
def new_to_try(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    form = ToTryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            to_try = add_to_try(the_list=the_list, item_name=form.cleaned_data["to_try"])
        except ValidationError as e:
            form.add_error(None, e)
        else:
            messages.success(request, f"Added {to_try.item}.")
            request.session["just_queued"] = to_try.pk
            return redirect(to_try_section(the_list))
    return render(request, "lists/to_try_form.html", {"form": form, "list": the_list})


@login_required
@require_POST
def delete_to_try(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    to_try = get_object_or_404(ToTry, pk=pk, list__owner=request.user)
    to_try.delete()
    messages.success(request, f"Removed {to_try.item}.")
    return redirect(to_try_section(to_try.list))
