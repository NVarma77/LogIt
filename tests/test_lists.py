import datetime
import re
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.staticfiles import finders
from django.core.exceptions import ValidationError
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category
from apps.friends.services import add_friend, remove_friend
from apps.lists.models import List
from apps.lists.services import add_entry, create_list

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner() -> User:
    return register_user(
        username="Owner", email="owner@example.com", password="correct-horse-battery"
    )


@pytest.fixture
def other() -> User:
    return register_user(
        username="Other", email="other@example.com", password="correct-horse-battery"
    )


def make_list(owner: User, topic: str = "Coffee Shops", visibility: str = "private") -> List:
    food = Category.objects.get(name="Food")
    return create_list(owner=owner, category=food, topic_name=topic, visibility=visibility)


def test_lists_are_private_by_default() -> None:
    assert List._meta.get_field("visibility").default == "private"


def test_one_list_per_topic_per_user(owner: User, other: User) -> None:
    make_list(owner, "Coffee Shops")
    with pytest.raises(ValidationError, match="You already have a list for this topic."):
        make_list(owner, "coffee shops")
    make_list(other, "Coffee Shops")  # Someone else can use the same topic.


def test_visible_to(owner: User, other: User) -> None:
    private = make_list(owner, "Private Topic")
    friends_only = make_list(owner, "Friends Topic", visibility="friends")
    public = make_list(owner, "Public Topic", visibility="public")
    assert set(List.objects.visible_to(owner)) == {private, friends_only, public}
    assert set(List.objects.visible_to(other)) == {public}
    assert set(List.objects.visible_to(AnonymousUser())) == {public}


@pytest.mark.parametrize("other_asks", [True, False])
def test_friends_only_lists_open_and_close_with_the_friendship(
    client: Client, owner: User, other: User, other_asks: bool
) -> None:
    friends_only = make_list(owner, visibility="friends")
    url = f"/lists/{friends_only.pk}/"
    client.force_login(other)
    first, second = (other, owner) if other_asks else (owner, other)
    assert client.get(url).status_code == 404
    add_friend(first, second)
    assert client.get(url).status_code == 404  # Asking isn't enough.
    add_friend(second, first)
    assert client.get(url).status_code == 200
    assert "friends only" in client.get(url).content.decode()
    assert Client().get(url).status_code == 404
    remove_friend(first, second)
    assert client.get(url).status_code == 404


def test_a_friend_of_a_friend_is_not_a_friend(owner: User, other: User) -> None:
    third = register_user(username="Third", email="third@example.com", password="correct-horse-1")
    make_list(owner, visibility="friends")
    make_list(third, "Private Topic")
    for a, b in [(owner, other), (other, third)]:
        add_friend(a, b)
        add_friend(b, a)
    assert not List.objects.visible_to(third).filter(owner=owner).exists()
    assert not List.objects.visible_to(other).filter(owner=third).exists()  # Still private.


def test_private_list_page_is_404_for_others(client: Client, owner: User, other: User) -> None:
    private = make_list(owner)
    url = f"/lists/{private.pk}/"
    assert client.get(url).status_code == 404
    client.force_login(other)
    assert client.get(url).status_code == 404
    client.force_login(owner)
    assert client.get(url).status_code == 200


def test_hidden_and_missing_lists_look_the_same(client: Client, owner: User) -> None:
    hidden = make_list(owner)
    pages = [client.get(f"/lists/{pk}/") for pk in (hidden.pk, hidden.pk + 1)]
    assert [page.status_code for page in pages] == [404, 404]
    assert pages[0].content == pages[1].content


def test_public_list_page_is_visible_to_anyone(client: Client, owner: User) -> None:
    public = make_list(owner, visibility="public")
    assert client.get(f"/lists/{public.pk}/").status_code == 200


def test_shared_links_show_what_the_list_is(client: Client, owner: User) -> None:
    public = make_list(owner, 'The "Best" Tacos', visibility="public")
    page = client.get(f"/lists/{public.pk}/").content.decode()
    assert '<meta property="og:title" content="The &quot;Best&quot; Tacos">' in page
    assert 'content="0 logged by Owner"' in page


def test_create_list_page(client: Client, owner: User) -> None:
    client.force_login(owner)
    food = Category.objects.get(name="Food")
    data = {"category": food.pk, "topic": "Tacos", "visibility": "friends"}
    response = client.post("/lists/new/", data)
    created = List.objects.get(owner=owner)
    assert response["Location"] == f"/lists/{created.pk}/"
    assert (created.topic.name, created.visibility) == ("Tacos", "friends")


def test_new_lists_start_on_private(client: Client, owner: User) -> None:
    client.force_login(owner)
    page = client.get("/lists/").content.decode()
    assert re.findall(r'value="(\w+)"[^>]*checked', page) == ["private"]


@pytest.mark.parametrize("choice", [{}, {"visibility": "everyone"}, {"is_public": "on"}])
def test_no_list_without_a_valid_choice(
    client: Client, owner: User, choice: dict[str, str]
) -> None:
    client.force_login(owner)
    food = Category.objects.get(name="Food")
    client.post("/lists/new/", {"category": food.pk, "topic": "Tacos", **choice})
    assert not List.objects.exists()


def test_create_duplicate_list_shows_error(client: Client, owner: User) -> None:
    make_list(owner, "Tacos")
    client.force_login(owner)
    food = Category.objects.get(name="Food")
    data = {"category": food.pk, "topic": "tacos", "visibility": "private"}
    response = client.post("/lists/new/", data)
    assert "You already have a list for this topic." in response.content.decode()


def test_my_lists_starts_with_the_form_and_then_shows_your_lists(
    client: Client, owner: User
) -> None:
    client.force_login(owner)
    assert 'name="topic"' in client.get("/lists/").content.decode()
    make_list(owner, "Tacos")
    page = client.get("/lists/").content.decode()
    assert "Tacos" in page
    assert 'name="topic"' not in page
    assert 'href="/lists/new/"' in page
    assert 'name="topic"' in client.get("/lists/new/").content.decode()


def test_every_category_has_a_color() -> None:
    styles = Path(str(finders.find("core/app.css"))).read_text()
    for name in Category.objects.values_list("name", flat=True):
        assert f'[data-category="{name}"],' in styles  # Pages and cards.
        assert f'form:has([data-category="{name}"] :checked)' in styles  # Picking it in a form.


def test_new_list_form_offers_every_category(client: Client, owner: User) -> None:
    client.force_login(owner)
    page = client.get("/lists/new/").content.decode()
    choices = re.findall(r'data-category="(\w+)">\s*<input type="radio" name="category"', page)
    assert choices == ["Books", "Food", "Games", "Movies", "Places"]


def test_a_lists_card_and_page_match(client: Client, owner: User) -> None:
    """The category gives both the same color. The name lets the browser turn one into the other."""
    the_list = make_list(owner)
    client.force_login(owner)
    card = client.get("/lists/").content.decode()
    page = client.get(f"/lists/{the_list.pk}/").content.decode()
    assert '<a class="list" data-category="Food"' in card
    assert '<body data-category="Food">' in page
    for block in (card, page):
        assert f'style="view-transition-name: list-{the_list.pk}"' in block


def test_a_lists_card_shows_its_best_entries_first(client: Client, owner: User) -> None:
    the_list = make_list(owner)
    day = datetime.date(2026, 12, 1)
    for number in range(1, 11):
        name, rating = f"Place {number}", 5 if number > 8 else 3
        add_entry(the_list=the_list, item_name=name, rating=rating, review="", date=day)
    client.force_login(owner)
    names = re.findall(r"<b>(Place \d+)</b>", client.get("/lists/").content.decode())
    assert names[:3] == ["Place 10", "Place 9", "Place 8"]  # Newer first when ratings are equal.
    assert len(names) == 8  # There's no room for more.


def test_my_lists_takes_the_same_number_of_queries_however_many_lists(
    client: Client, owner: User
) -> None:
    client.force_login(owner)
    counts = []
    for number in range(1, 4):
        the_list = make_list(owner, f"Topic {number}")
        day = datetime.date(2026, 12, 1)
        add_entry(the_list=the_list, item_name=f"Place {number}", rating=4, review="", date=day)
        with CaptureQueriesContext(connection) as queries:
            client.get("/lists/")
        counts.append(len(queries))
    assert len(set(counts)) == 1


def test_my_lists_shows_only_mine(client: Client, owner: User, other: User) -> None:
    make_list(owner, "Mine")
    make_list(other, "Theirs", visibility="public")
    client.force_login(owner)
    page = client.get("/lists/").content.decode()
    assert "Mine" in page
    assert "Theirs" not in page


def test_my_lists_is_newest_first_with_entry_counts(client: Client, owner: User) -> None:
    older, newer = make_list(owner, "Older"), make_list(owner, "Newer")
    today = datetime.date.today()
    add_entry(the_list=older, item_name="Blue Bottle", rating=4, review="", date=today)
    client.force_login(owner)
    lists = client.get("/lists/").context["lists"]
    assert [(a_list, a_list.entry_count) for a_list in lists] == [(newer, 0), (older, 1)]


@pytest.mark.parametrize("url", ["/lists/", "/lists/new/"])
def test_list_pages_require_login(client: Client, url: str) -> None:
    assert client.get(url)["Location"] == f"/login/?next={url}"


def test_site_root_shows_visitors_the_landing_page(client: Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    page = response.content.decode()
    assert "Start your first list" in page
    # Nothing made up without saying so: the top 3, the diary, and the list of things to try.
    assert re.findall(r">(An example|Example)", page) == ["An example", "Example", "Example"]
    assert 'href="/signup/"' in page
    assert 'href="/login/"' in page


def test_site_root_redirects_signed_in_user_to_their_lists(client: Client, owner: User) -> None:
    client.force_login(owner)
    response = client.get("/")
    assert response.status_code == 302
    assert response["Location"] == "/lists/"
