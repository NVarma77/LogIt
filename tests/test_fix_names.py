"""Fixing a typo in an entry's name or a list's topic. Both are shared with other people's lists."""

import datetime

import pytest
from django.contrib.staticfiles import finders
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Item, Topic
from apps.lists.models import Entry, List, ToTry
from apps.lists.services import add_entry, add_to_try, create_list
from apps.search.models import TopicSearch

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner(client: Client) -> User:
    """The person fixing typos, logged in on `client`."""
    user = register_user(username="Owner", email="owner@example.com", password="correct-horse-1")
    client.force_login(user)
    return user


@pytest.fixture
def other() -> User:
    return register_user(username="Other", email="other@example.com", password="correct-horse-1")


def make_list(
    user: User, topic: str = "Sci-Fi", visibility: str = "private", category: str = "Books"
) -> List:
    return create_list(
        owner=user,
        category=Category.objects.get(name=category),
        topic_name=topic,
        visibility=visibility,
    )


def log(the_list: List, item: str) -> Entry:
    date = datetime.date(2026, 11, 1)
    return add_entry(the_list=the_list, item_name=item, rating=4, review="Good.", date=date)


def edit_entry(client: Client, entry: Entry, name: str) -> str:
    data = {"item": name, "rating": "4", "review": "Good.", "date": "2026-11-01"}
    return client.post(f"/entries/{entry.pk}/edit/", data, follow=True).content.decode()


def edit_list(client: Client, the_list: List, topic: str, **extra: str) -> str:
    data = {"topic": topic, "visibility": "private", **extra}
    return client.post(f"/lists/{the_list.pk}/edit/", data, follow=True).content.decode()


def item_names(*entries: Entry) -> list[str]:
    return [Entry.objects.get(pk=entry.pk).item.name for entry in entries]


# Entries


def test_a_new_name_changes_only_that_entry(client: Client, owner: User, other: User) -> None:
    mine = log(make_list(owner), "Dun")
    on_my_other_list = log(make_list(owner, "Classics"), "Dun")
    theirs = log(make_list(other), "Dun")
    assert "Saved." in edit_entry(client, mine, "Dune")
    assert item_names(mine, on_my_other_list, theirs) == ["Dune", "Dun", "Dun"]
    mine.refresh_from_db()
    assert (mine.rating, mine.review, mine.date) == (4, "Good.", datetime.date(2026, 11, 1))


def test_a_new_name_joins_the_item_others_already_use(
    client: Client, owner: User, other: User
) -> None:
    mine, theirs = log(make_list(owner), "Dun"), log(make_list(other), "Dune")
    edit_entry(client, mine, " dune ")
    mine.refresh_from_db()
    assert mine.item == theirs.item


def test_edit_pages_start_with_the_current_names(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    entry = log(the_list, "Dun")
    assert 'value="Dun"' in client.get(f"/entries/{entry.pk}/edit/").content.decode()
    page = client.get(f"/lists/{the_list.pk}/edit/").content.decode()
    assert 'value="Sci-Fi"' in page
    assert "<button>Save</button>" in page


def test_cannot_use_a_name_that_is_already_on_the_list(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    log(the_list, "Emma")
    typo = log(the_list, "Dun")
    page = edit_entry(client, typo, "emma")
    assert "This item is already on the list." in page
    assert "<h1>Edit Dun</h1>" in page  # Not "Edit Emma": nothing was saved.
    assert item_names(typo) == ["Dun"]


def test_a_new_name_comes_off_the_queue(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    add_to_try(the_list=the_list, item_name="Dune")
    edit_entry(client, log(the_list, "Dun"), "Dune")
    assert not ToTry.objects.exists()


def test_capitals_can_be_fixed(client: Client, owner: User) -> None:
    mine = log(make_list(owner), "gta v")
    on_my_other_list = log(make_list(owner, "Classics"), "gta v")
    assert "Saved." in edit_entry(client, mine, "GTA V")
    assert item_names(mine, on_my_other_list) == ["GTA V", "GTA V"]
    assert Item.objects.count() == 1


@pytest.mark.parametrize("queued", [False, True])
def test_capitals_stay_when_someone_else_has_it(
    client: Client, owner: User, other: User, queued: bool
) -> None:
    mine, their_list = log(make_list(owner), "GTA V"), make_list(other)
    if queued:
        add_to_try(the_list=their_list, item_name="GTA V")
    else:
        log(their_list, "GTA V")
    assert "Other lists use this name too" in edit_entry(client, mine, "gta v")
    assert item_names(mine) == ["GTA V"]


# Topics


def test_a_new_topic_moves_only_your_list(client: Client, owner: User, other: User) -> None:
    mine, theirs = make_list(owner, "Fantasi"), make_list(other, "Fantasi")
    entry = log(mine, "Dune")
    assert "Saved." in edit_list(client, mine, "Fantasy")
    mine.refresh_from_db()
    theirs.refresh_from_db()
    assert (mine.topic.name, theirs.topic.name) == ("Fantasy", "Fantasi")
    assert list(mine.entry_set.all()) == [entry]


def test_similar_topics_are_suggested_first(client: Client, owner: User, other: User) -> None:
    wanted = make_list(other, "Science Fiction", visibility="public").topic
    make_list(other, "Science Fiction Films", visibility="public", category="Movies")
    mine = make_list(owner, "Sciense Fiction", visibility="public")

    page = edit_list(client, mine, "Science Fictoin")
    assert "Science Fiction (Books)</button>" in page
    assert "Science Fiction Films" not in page  # Another category, so not where its items live.
    assert "Sciense Fiction (Books)</button>" not in page  # The topic it already has.
    mine.refresh_from_db()
    assert mine.topic.name == "Sciense Fiction"  # Nothing is saved until a button is pressed.

    edit_list(client, mine, "Science Fictoin", choice=str(wanted.pk))
    mine.refresh_from_db()
    assert mine.topic == wanted


def test_cannot_pick_a_topic_that_was_not_suggested(
    client: Client, owner: User, other: User
) -> None:
    make_list(other, "Science Fiction", visibility="public")
    private = make_list(other, "Secret").topic
    mine = make_list(owner)
    edit_list(client, mine, "Science Fictoin", choice=str(private.pk))  # Tampered button value.
    mine.refresh_from_db()
    assert mine.topic.name == "Science Fictoin"


def test_cannot_move_to_a_topic_you_already_have(client: Client, owner: User) -> None:
    make_list(owner, "Fantasy")
    mine = make_list(owner, "Fantasi")
    page = edit_list(client, mine, "fantasy")
    assert "You already have a list for this topic." in page
    assert "<h1>Edit Fantasi</h1>" in page
    mine.refresh_from_db()
    assert mine.topic.name == "Fantasi"


def test_topic_capitals(client: Client, owner: User, other: User) -> None:
    mine = make_list(owner, "sci-fi")
    edit_list(client, mine, "Sci-Fi")
    assert Topic.objects.get().name == "Sci-Fi"
    make_list(other, "Sci-Fi")
    page = edit_list(client, mine, "SCI-FI")
    assert "Other lists use this name too" in page
    assert Topic.objects.get().name == "Sci-Fi"


def test_only_a_changed_topic_is_logged_as_a_decision(client: Client, owner: User) -> None:
    mine = make_list(owner, "sci-fi")
    edit_list(client, mine, "sci-fi", visibility="public")
    mine.refresh_from_db()
    assert mine.visibility == "public"
    edit_list(client, mine, "Sci-Fi")
    assert TopicSearch.objects.count() == 1  # Only the one from creating the list.
    edit_list(client, mine, "Fantasy")
    assert TopicSearch.objects.latest("created_at").query == "Fantasy"


# The date box


def test_new_entries_start_on_the_visitors_own_date(client: Client, owner: User) -> None:
    script = "core/today.js"
    the_list = make_list(owner, visibility="public")
    new = f"/lists/{the_list.pk}/entries/new/"
    assert finders.find(script)
    # The form is on the list's own page only while the list is empty.
    assert script in client.get(f"/lists/{the_list.pk}/").content.decode()
    entry = log(the_list, "Dune")
    assert script in client.get(new).content.decode()
    # Never over a date someone already picked: an existing entry, or a form shown again.
    assert script not in client.get(f"/entries/{entry.pk}/edit/").content.decode()
    assert script not in client.post(new, {"item": "Emma", "date": "2026-11-01"}).content.decode()
    # Visitors have no date box for it to fill in.
    assert script not in Client().get(f"/lists/{the_list.pk}/").content.decode()
