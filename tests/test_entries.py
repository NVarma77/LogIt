import datetime
import re

import pytest
from django.db import IntegrityError
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Item, Topic
from apps.catalog.templatetags.names import longest_word
from apps.lists.models import Entry, List
from apps.lists.services import add_entry, create_list
from apps.lists.templatetags.ratings import stars

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner() -> User:
    return register_user(username="Owner", email="owner@example.com", password="correct-horse-1")


@pytest.fixture
def other() -> User:
    return register_user(username="Other", email="other@example.com", password="correct-horse-1")


def make_list(owner: User, visibility: str = "private") -> List:
    # Books, not Movies: Movies is the first category, so using it could hide category bugs.
    books = Category.objects.get(name="Books")
    return create_list(owner=owner, category=books, topic_name="Sci-Fi", visibility=visibility)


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


def test_new_entry_is_announced_and_marked_once(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    first = client.post(f"/lists/{the_list.pk}/entries/new/", entry_data(), follow=True)
    assert "Logged Dune." in first.content.decode()
    assert '<li class="new">' in first.content.decode()
    again = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert "Logged Dune." not in again
    assert 'class="new"' not in again


def test_new_top_3_entry_is_marked_on_the_podium(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    make_entry(the_list, "Emma", 3)
    make_entry(the_list, "Ulysses", 4)
    client.force_login(owner)
    page = client.post(f"/lists/{the_list.pk}/entries/new/", entry_data(), follow=True)
    podium = page.content.decode().split('<ol class="podium"')[1].split("</ol>")[0]
    assert re.findall(r'<li class="new">.*?<strong>(\w+)', podium, re.DOTALL) == ["Dune"]


def test_every_change_says_what_happened(client: Client, owner: User) -> None:
    client.force_login(owner)

    def post(url: str, **data: str) -> str:
        return client.post(url, data, follow=True).content.decode()

    books = str(Category.objects.get(name="Books").pk)
    sci_fi = {"topic": "Sci-Fi", "visibility": "private"}
    assert "Sci-Fi is ready." in post("/lists/new/", category=books, **sci_fi)
    the_list = List.objects.get()
    entry = make_entry(the_list)
    assert "Saved." in post(f"/lists/{the_list.pk}/edit/", **sci_fi)
    edited = {"item": "Dune", "rating": "4", "date": "2026-11-01"}
    assert "Saved." in post(f"/entries/{entry.pk}/edit/", **edited)
    assert "Deleted Dune." in post(f"/entries/{entry.pk}/delete/")
    assert "Deleted Sci-Fi." in post(f"/lists/{the_list.pk}/delete/")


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
        f"/entries/{entry.pk}/edit/", entry_data(rating="3", review="Hmm.", date="2026-11-02")
    )
    entry.refresh_from_db()
    assert (entry.rating, entry.review) == (3, "Hmm.")
    assert client.get(f"/entries/{entry.pk}/delete/").status_code == 405  # POST only.
    client.post(f"/entries/{entry.pk}/delete/")
    assert not Entry.objects.exists()


def test_others_cannot_add_edit_or_delete(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner, visibility="public")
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
    the_list = make_list(owner, visibility="public")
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
    assert "/entries/new/" not in page  # Where the owner's "Log it" form posts.


def test_owner_can_log_from_the_list_page(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    client.force_login(owner)
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert f'action="/lists/{the_list.pk}/entries/new/"' in page


def test_top_3_is_by_rating_and_newer_wins_a_tie(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    for day, (item, rating) in enumerate(
        [("Old four", 4), ("Five", 5), ("New four", 4), ("Three", 3)], start=1
    ):
        date = datetime.date(2026, 11, day)
        add_entry(the_list=the_list, item_name=item, rating=rating, review="", date=date)
    response = client.get(f"/lists/{the_list.pk}/")
    assert [e.item.name for e in response.context["top3"]] == ["Five", "New four", "Old four"]
    assert "Top 3" in response.content.decode()


def test_no_top_3_until_there_are_three_entries(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    make_entry(the_list, "Dune")
    make_entry(the_list, "Emma")
    assert "Top 3" not in client.get(f"/lists/{the_list.pk}/").content.decode()


def test_list_page_shows_count_and_average(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    for item, rating in [("Dune", 5), ("Emma", 4), ("Ulysses", 4)]:
        make_entry(the_list, item, rating)
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert "<b>4.3</b> average of 3 logged" in page
    # The bars: how many entries got 1 star, 2 stars, and so on.
    assert re.findall(r'<li style="--count: (\d)">', page) == ["0", "0", "0", "2", "1"]


def test_diary_is_split_into_months(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    for item, date in [("Dune", "2026-11-01"), ("Emma", "2026-11-30"), ("Ulysses", "2025-11-08")]:
        day = datetime.date.fromisoformat(date)
        add_entry(the_list=the_list, item_name=item, rating=4, review="", date=day)
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert re.findall(r"<h3>(.+?)</h3>", page) == ["November 2026", "November 2025"]


def test_an_entry_gets_a_tile_with_its_name(client: Client, owner: User) -> None:
    the_list = make_list(owner, visibility="public")
    make_entry(the_list, "<b>Emma</b>")
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert "<b>&lt;b&gt;Emma&lt;/b&gt;</b></span>" in page


def test_longest_word() -> None:
    assert longest_word("The Left Hand of Darkness") == 8


def test_stars() -> None:
    assert 'aria-label="4 out of 5"' in stars(4)
    assert "--rating: 4" in stars(4)  # What app.css lights them up by.


def test_private_list_entries_are_hidden(client: Client, owner: User, other: User) -> None:
    the_list = make_list(owner)
    make_entry(the_list)
    client.force_login(other)
    assert client.get(f"/lists/{the_list.pk}/").status_code == 404


def test_owner_can_change_who_sees_a_list(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    url = f"/lists/{the_list.pk}/edit/"
    client.force_login(owner)
    for choice in ["friends", "public", "private"]:
        response = client.post(url, {"topic": "Sci-Fi", "visibility": choice})
        assert response["Location"] == f"/lists/{the_list.pk}/"
        the_list.refresh_from_db()
        assert the_list.visibility == choice
        # The page starts on what's saved, so fixing only the name changes nothing else.
        page = client.get(url).content.decode()
        assert re.findall(r'value="(\w+)"[^>]*checked', page) == [choice]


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
    the_list = make_list(owner, visibility="public")
    client.force_login(other)
    assert client.post(f"/lists/{the_list.pk}/edit/", {}).status_code == 404
    assert client.post(f"/lists/{the_list.pk}/delete/").status_code == 404
    the_list.refresh_from_db()
    assert the_list.visibility == "public"
