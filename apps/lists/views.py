from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.catalog.services import find_topic
from apps.lists.forms import AddEntryForm, EntryForm, ListSettingsForm, NewListForm
from apps.lists.models import Entry, List
from apps.lists.services import add_entry, create_list
from apps.search.services import suggest_topics


class AuthenticatedRequest(HttpRequest):
    """Type for @login_required views: request.user is always a real User there."""

    user: User


@login_required
def my_lists(request: AuthenticatedRequest) -> HttpResponse:
    lists = (
        List.objects.filter(owner=request.user)
        .select_related("topic__category")
        .annotate(entry_count=Count("entry"))
        .order_by("-created_at")
    )
    # The form posts to new_list, which also shows any errors and suggestions.
    return render(request, "lists/my_lists.html", {"lists": lists, "form": NewListForm()})


@login_required
def new_list(request: AuthenticatedRequest) -> HttpResponse:
    form = NewListForm(request.POST or None)
    suggestions = []
    if request.method == "POST" and form.is_valid():
        category, query = form.cleaned_data["category"], form.cleaned_data["topic"]
        # No suggestions for an exact match: that topic is simply reused.
        if find_topic(category=category, name=query) is None:
            suggestions = suggest_topics(query, category)
        # "choice" comes from the "Did you mean" buttons: a suggested topic id, or "new".
        choice = request.POST.get("choice")
        if not suggestions or choice is not None:
            # Only a topic that was actually suggested can be picked.
            picked = next((t for t in suggestions if str(t.pk) == choice), None)
            try:
                created = create_list(
                    owner=request.user,
                    category=category,
                    topic_name=query,
                    is_public=form.cleaned_data["is_public"],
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
    return render(
        request,
        "lists/list_detail.html",
        {
            "list": the_list,
            "entries": entries,
            "top3": top3,
            "average": average,
            # new_entry leaves this note. Taking it out means the entry is only animated once.
            "just_logged": request.session.pop("just_logged", None),
            "is_owner": the_list.owner == request.user,
            "form": AddEntryForm(),  # Posts to new_entry, which also shows any errors.
        },
    )


# Edit/delete pages look up through the owner, so anyone else gets a 404.


@login_required
def edit_list(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    # Not `request.POST or None`: unticking the only checkbox sends an empty POST.
    data = request.POST if request.method == "POST" else None
    form = ListSettingsForm(data, instance=the_list)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Saved.")
        return redirect("list_detail", pk=the_list.pk)
    return render(request, "lists/list_edit.html", {"form": form, "list": the_list})


@login_required
@require_POST
def delete_list(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    # Deletes its entries too; the topic and items stay, since others may use them.
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    the_list.delete()
    messages.success(request, f"Deleted {the_list.topic}.")
    return redirect("my_lists")


@login_required
def new_entry(request: AuthenticatedRequest, pk: int) -> HttpResponse:
    the_list = get_object_or_404(List, pk=pk, owner=request.user)
    form = AddEntryForm(request.POST or None)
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
    form = EntryForm(request.POST or None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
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
