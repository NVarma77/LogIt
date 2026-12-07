import datetime

import pytest
from django.db import IntegrityError
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Item, Topic
from apps.lists.models import Entry, List
from apps.lists.services import add_entry, create_list

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner() -> User:
    return register_user(username="Owner", email="owner@example.com", password="correct-horse-1")


@pytest.fixture
def other() -> User:
    return register_user(username="Other", email="other@example.com", password="correct-horse-1")


def make_list(owner: User, is_public: bool = False) -> List:
    # Books, not Movies: Movies is the first category, so using it could hide category bugs.
    books = Category.objects.get(name="Books")
    return create_list(owner=owner, category=books, topic_name="Sci-Fi", is_public=is_public)


def make_entry(the_list: List, item: str = "Dune", rating: int = 5) -> Entry:
    today = datetime.date.today()
    return add_entry(the_list=the_list, item_name=item, rating=rating, review="", date=today)


def entry_data(**overrides: str) -> dict[str, str]:
    data = {"item": "Dune", "rating": "5", "review": "Great.", "date": "2026-11-01"}
    return {**data, **overrides}


def test_add_entry_page(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/entries/new/", entry_data())
    assert response["Location"] == f"/lists/{the_list.pk}/"
    entry = Entry.objects.get(list=the_list)
    assert (entry.item.name, entry.rating, entry.review) == ("Dune", 5, "Great.")
    assert entry.item.category.name == "Books"  # Items live in the list's category.
    assert "Dune" in client.get(f"/lists/{the_list.pk}/").content.decode()


def test_items_are_shared_between_users(owner: User, other: User) -> None:
    mine = make_entry(make_list(owner), "Dune")
    theirs = make_entry(make_list(other), "dune")
    assert mine.item == theirs.item
    assert Item.objects.count() == 1


def test_same_item_twice_on_a_list_shows_error(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    make_entry(the_list, "Dune")
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/entries/new/", entry_data(item="DUNE"))
    assert "This item is already on the list." in response.content.decode()


@pytest.mark.parametrize("rating", ["0", "6"])
def test_rating_must_be_1_to_5(client: Client, owner: User, rating: str) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/entries/new/", entry_data(rating=rating))
    assert "Rating must be from 1 to 5." in response.content.decode()
    assert not Entry.objects.exists()


def test_database_blocks_out_of_range_rating(owner: User) -> None:
    entry = make_entry(make_list(owner))
    with pytest.raises(IntegrityError):
        Entry.objects.filter(pk=entry.pk).update(rating=6)


def test_date_defaults_to_today() -> None:
    assert Entry._meta.get_field("date").get_default() == datetime.date.today()


def test_edit_and_delete_entry(client: Client, owner: User) -> None:
    entry = make_entry(make_list(owner), rating=5)
    client.force_login(owner)
    client.post(
        f"/entries/{entry.pk}/edit/", {"rating": "3", "review": "Hmm.", "date": "2026-11-02"}
    )
    entry.refresh_from_db()
    assert (entry.rating, entry.review) == (3, "Hmm.")
    assert client.get(f"/entries/{entry.pk}/delete/").status_code == 405  # POST only.
    client.post(f"/entries/{entry.pk}/delete/")
    assert not Entry.objects.exists()


def test_others_cannot_add_edit_or_delete(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner, is_public=True)
    entry = make_entry(the_list)
    client.force_login(other)
    assert client.post(f"/lists/{the_list.pk}/entries/new/", entry_data()).status_code == 404
    assert client.post(f"/entries/{entry.pk}/edit/", {"rating": "1"}).status_code == 404
    assert client.post(f"/entries/{entry.pk}/delete/").status_code == 404
    entry.refresh_from_db()
    assert entry.rating == 5


def test_public_list_shows_entries_without_edit_links(
    client: Client, owner: User, other: User
) -> None:
    the_list = make_list(owner, is_public=True)
    add_entry(
        the_list=the_list,
        item_name="Dune",
        rating=4,
        review="Loved it.",
        date=datetime.date.today(),
    )
    client.force_login(other)
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert "Loved it." in page
    assert "/edit/" not in page
    assert "Add entry" not in page


def test_private_list_entries_are_hidden(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner)
    make_entry(the_list)
    client.force_login(other)
    assert client.get(f"/lists/{the_list.pk}/").status_code == 404


def test_owner_can_make_list_public_and_back(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    response = client.post(f"/lists/{the_list.pk}/edit/", {"is_public": "on"})
    assert response["Location"] == f"/lists/{the_list.pk}/"
    the_list.refresh_from_db()
    assert the_list.is_public
    client.post(f"/lists/{the_list.pk}/edit/", {})  # Unticked checkbox = private.
    the_list.refresh_from_db()
    assert not the_list.is_public


def test_delete_list_keeps_shared_topic_and_items(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    entry = make_entry(the_list)
    client.force_login(owner)
    assert client.get(f"/lists/{the_list.pk}/delete/").status_code == 405  # POST only.
    assert client.post(f"/lists/{the_list.pk}/delete/")["Location"] == "/lists/"
    assert not List.objects.exists()
    assert not Entry.objects.exists()
    assert Item.objects.filter(pk=entry.item_id).exists()
    assert Topic.objects.filter(pk=the_list.topic_id).exists()


def test_others_cannot_edit_or_delete_list(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner, is_public=True)
    client.force_login(other)
    assert client.post(f"/lists/{the_list.pk}/edit/", {}).status_code == 404
    assert client.post(f"/lists/{the_list.pk}/delete/").status_code == 404
    the_list.refresh_from_db()
    assert the_list.is_public
