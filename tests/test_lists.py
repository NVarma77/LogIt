import datetime

import pytest
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category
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


def make_list(owner: User, topic: str = "Coffee Shops", is_public: bool = False) -> List:
    food = Category.objects.get(name="Food")
    return create_list(owner=owner, category=food, topic_name=topic, is_public=is_public)


def test_lists_are_private_by_default() -> None:
    assert List._meta.get_field("is_public").default is False


def test_one_list_per_topic_per_user(owner: User, other: User) -> None:
    make_list(owner, "Coffee Shops")
    with pytest.raises(ValidationError, match="You already have a list for this topic."):
        make_list(owner, "coffee shops")
    make_list(other, "Coffee Shops")  # Someone else can use the same topic.


def test_visible_to(owner: User, other: User) -> None:
    private = make_list(owner, "Private Topic")
    public = make_list(owner, "Public Topic", is_public=True)
    assert set(List.objects.visible_to(owner)) == {private, public}
    assert set(List.objects.visible_to(other)) == {public}
    assert set(List.objects.visible_to(AnonymousUser())) == {public}


def test_private_list_page_is_404_for_others(client: Client, owner: User, other: User) -> None:
    private = make_list(owner)
    url = f"/lists/{private.pk}/"
    assert client.get(url).status_code == 404
    client.force_login(other)
    assert client.get(url).status_code == 404
    client.force_login(owner)
    assert client.get(url).status_code == 200


def test_public_list_page_is_visible_to_anyone(client: Client, owner: User) -> None:
    public = make_list(owner, is_public=True)
    assert client.get(f"/lists/{public.pk}/").status_code == 200


def test_create_list_page(client: Client, owner: User) -> None:
    client.force_login(owner)
    food = Category.objects.get(name="Food")
    response = client.post("/lists/new/", {"category": food.pk, "topic": "Tacos"})
    created = List.objects.get(owner=owner)
    assert response["Location"] == f"/lists/{created.pk}/"
    assert created.topic.name == "Tacos"
    assert created.is_public is False


def test_create_duplicate_list_shows_error(client: Client, owner: User) -> None:
    make_list(owner, "Tacos")
    client.force_login(owner)
    food = Category.objects.get(name="Food")
    response = client.post("/lists/new/", {"category": food.pk, "topic": "tacos"})
    assert "You already have a list for this topic." in response.content.decode()


def test_my_lists_shows_only_mine(client: Client, owner: User, other: User) -> None:
    make_list(owner, "Mine")
    make_list(other, "Theirs", is_public=True)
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


def test_site_root_redirects_signed_out_visitor_to_login(client: Client) -> None:
    response = client.get("/", follow=True)
    assert response.redirect_chain[-1][0].startswith("/login/")
    assert response.status_code == 200


def test_site_root_redirects_signed_in_user_to_their_lists(client: Client, owner: User) -> None:
    client.force_login(owner)
    response = client.get("/")
    assert response.status_code == 302
    assert response["Location"] == "/lists/"
