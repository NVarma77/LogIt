import datetime
import re

import pytest
from django.core.exceptions import ValidationError
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Item
from apps.lists.models import Entry, List, ToTry
from apps.lists.services import add_entry, add_to_try, create_list

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner() -> User:
    return register_user(username="Owner", email="owner@example.com", password="correct-horse-1")


@pytest.fixture
def other() -> User:
    return register_user(username="Other", email="other@example.com", password="correct-horse-1")


def make_list(owner: User, visibility: str = "private") -> List:
    books = Category.objects.get(name="Books")
    return create_list(owner=owner, category=books, topic_name="Sci-Fi", visibility=visibility)


def log(the_list: List, item: str, rating: int = 5) -> Entry:
    today = datetime.date.today()
    return add_entry(the_list=the_list, item_name=item, rating=rating, review="", date=today)


def queue(the_list: List) -> list[str]:
    return [to_try.item.name for to_try in ToTry.objects.filter(list=the_list)]


def test_add_something_to_try(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/to-try/new/", {"to_try": "Dune"})
    assert response["Location"] == f"/lists/{the_list.pk}/#to-try"  # Keeps your place.
    to_try = ToTry.objects.get(list=the_list)
    assert to_try.item.name == "Dune"
    assert to_try.item.category.name == "Books"  # Items live in the list's category.


def test_new_row_is_announced_and_marked_once(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    url = f"/lists/{the_list.pk}/to-try/new/"
    first = client.post(url, {"to_try": "Dune"}, follow=True).content.decode()
    assert "Added Dune." in first
    assert '<li class="new">' in first
    assert '<li class="new">' not in client.get(f"/lists/{the_list.pk}/").content.decode()


def test_newest_comes_first(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    for item in ["First", "Second", "Third"]:
        add_to_try(the_list=the_list, item_name=item)
    client.force_login(owner)
    rows = client.get(f"/lists/{the_list.pk}/").context["queue"]
    assert [to_try.item.name for to_try in rows] == ["Third", "Second", "First"]


def test_rate_it_opens_the_log_form_with_the_name_filled_in(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    # Every one of these characters means something in a web address or in HTML.
    name = 'Q&A: 100% "Fun" #1 + <b>more</b>?'
    add_to_try(the_list=the_list, item_name=name)
    client.force_login(owner)
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    [link] = re.findall(r'<a href="([^"]+)"[^>]*>Rate it</a>', page)
    assert client.get(link).context["form"]["item"].value() == name


def test_logging_takes_it_off_this_queue_only(owner: User, other: User) -> None:
    mine, theirs = make_list(owner), make_list(other)
    for the_list in (mine, theirs):
        add_to_try(the_list=the_list, item_name="Dune")
        add_to_try(the_list=the_list, item_name="Emma")
    log(mine, "dune")  # Typed by hand, in another case: still the same item.
    assert queue(mine) == ["Emma"]
    assert queue(theirs) == ["Dune", "Emma"]


def test_a_failed_log_changes_nothing(owner: User) -> None:
    the_list = make_list(owner)
    add_to_try(the_list=the_list, item_name="Dune")
    with pytest.raises(ValidationError, match="Rating must be from 1 to 5."):
        log(the_list, "Dune", rating=6)
    assert queue(the_list) == ["Dune"]
    with pytest.raises(ValidationError, match="Rating must be from 1 to 5."):
        log(the_list, "Emma", rating=6)
    assert not Item.objects.filter(name="Emma").exists()


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("DUNE", "You&#x27;re already planning to try this one."),
        ("emma", "You&#x27;ve already logged this one."),
        ("  ", "This field is required."),
    ],
)
def test_what_cannot_be_added(client: Client, owner: User, text: str, error: str) -> None:
    the_list = make_list(owner)
    add_to_try(the_list=the_list, item_name="Dune")
    log(the_list, "Emma")
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/to-try/new/", {"to_try": text})
    assert error in response.content.decode()
    assert queue(the_list) == ["Dune"]


def test_remove(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    to_try = add_to_try(the_list=the_list, item_name="Dune")
    client.force_login(owner)
    assert client.get(f"/to-try/{to_try.pk}/delete/").status_code == 405  # POST only.
    response = client.post(f"/to-try/{to_try.pk}/delete/")
    assert response["Location"] == f"/lists/{the_list.pk}/#to-try"
    assert "Removed Dune." in client.get(f"/lists/{the_list.pk}/").content.decode()
    assert queue(the_list) == []


def test_others_cannot_add_or_remove(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner, visibility="public")
    to_try = add_to_try(the_list=the_list, item_name="Dune")
    client.force_login(other)
    url = f"/lists/{the_list.pk}/to-try/new/"
    assert client.post(url, {"to_try": "Emma"}).status_code == 404
    assert client.post(f"/to-try/{to_try.pk}/delete/").status_code == 404
    assert queue(the_list) == ["Dune"]


def test_visitors_see_a_public_queue_but_no_buttons(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    assert "To try" not in client.get(f"/lists/{the_list.pk}/").content.decode()  # Empty: hidden.
    add_to_try(the_list=the_list, item_name="Dune")
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert "To try" in page
    assert "Dune" in page
    assert "/entries/new/" not in page  # Where "Rate it" goes.
    assert "/to-try/" not in page  # Where the add and remove buttons post.


def test_deleting_the_list_deletes_its_queue_but_not_the_item(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    add_to_try(the_list=the_list, item_name="Dune")
    client.force_login(owner)
    client.post(f"/lists/{the_list.pk}/delete/")
    assert not ToTry.objects.exists()
    assert Item.objects.filter(name="Dune").exists()


def test_entries_and_topics_record_when_they_were_made(owner: User) -> None:
    entry = log(make_list(owner), "Dune")
    for made in (entry.created_at, entry.list.topic.created_at):
        assert made is not None
        age = datetime.datetime.now(datetime.UTC) - made
        assert datetime.timedelta() <= age < datetime.timedelta(minutes=1)
