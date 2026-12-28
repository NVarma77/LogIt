"""Profiles, finding people, and becoming friends."""

import re

import pytest
from django.db import IntegrityError, transaction
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category
from apps.friends.models import Friendship
from apps.friends.services import add_friend, friends_of, remove_friend
from apps.lists.models import List
from apps.lists.services import create_list

pytestmark = pytest.mark.django_db


def sign_up(username: str) -> User:
    email = f"{username}@example.com"
    return register_user(username=username, email=email, password="correct-horse-1")


@pytest.fixture
def ana(client: Client) -> User:
    """Logged in on `client`."""
    user = sign_up("Ana")
    client.force_login(user)
    return user


@pytest.fixture
def ben() -> User:
    return sign_up("Ben")


def make_list(owner: User, topic: str, visibility: str) -> List:
    books = Category.objects.get(name="Books")
    return create_list(owner=owner, category=books, topic_name=topic, visibility=visibility)


def get(client: Client, url: str) -> str:
    response = client.get(url)
    assert response.status_code == 200
    return response.content.decode()


def press(client: Client, url: str, button: str) -> str:
    """Press the real button on that page, wherever it leads, and return the next page."""
    form = re.search(rf'action="([^"]+)">\s*<input[^>]+><button[^>]*>{button}<', get(client, url))
    assert form, f"There's no {button} button on {url}"
    return client.post(form[1], follow=True).content.decode()


# Profiles


@pytest.mark.parametrize("viewer", ["signed out", "stranger", "friend"])
def test_profile_shows_the_lists_you_can_open(
    client: Client, ana: User, ben: User, viewer: str
) -> None:
    make_list(ben, "Sci-Fi", visibility="public")
    make_list(ben, "Thrillers", visibility="friends")
    make_list(ben, "Diaries", visibility="private")
    make_list(ana, "Poetry", visibility="public")  # Not Ben's.
    if viewer == "friend":
        add_friend(ben, ana)
        add_friend(ana, ben)
    page = get(Client() if viewer == "signed out" else client, "/@Ben/")
    assert "Sci-Fi" in page
    assert ("Thrillers" in page) == (viewer == "friend")
    assert "Diaries" not in page
    assert "Poetry" not in page
    assert "ben@example.com" not in page


def test_your_own_profile_shows_everything_and_says_who_sees_what(
    client: Client, ana: User
) -> None:
    make_list(ana, "Diaries", visibility="private")
    page = get(client, "/@Ana/")
    assert "Diaries" in page
    assert "This is your profile." in page
    assert "Add friend" not in page


def test_profile_address_ignores_capitals(client: Client, ben: User) -> None:
    assert "@Ben" in get(client, "/@ben/")


@pytest.mark.parametrize("url", ["/@Nobody/", "/@%00/"])  # %00 would crash the database query.
def test_unknown_profile_is_404(client: Client, url: str) -> None:
    assert client.get(url).status_code == 404


def test_list_page_links_to_its_owners_profile(client: Client, ben: User) -> None:
    page = get(client, f"/lists/{make_list(ben, 'Sci-Fi', visibility='public').pk}/")
    assert 'href="/@Ben/"' in page


def test_profile_buttons_match_where_you_stand(client: Client, ana: User, ben: User) -> None:
    def buttons() -> list[str]:
        page = get(client, "/@Ben/")
        words = ["Add friend", "Cancel request", "Accept friend request", "Decline"]
        return [word for word in [*words, "Remove friend"] if f">{word}</button>" in page]

    assert buttons() == ["Add friend"]
    add_friend(ana, ben)
    assert buttons() == ["Cancel request"]
    add_friend(ben, ana)
    assert buttons() == ["Remove friend"]
    remove_friend(ana, ben)
    add_friend(ben, ana)
    assert buttons() == ["Accept friend request", "Decline"]
    client.logout()
    assert buttons() == []


def test_add_friend_is_on_the_persons_list_pages_too(client: Client, ana: User, ben: User) -> None:
    bens = f"/lists/{make_list(ben, 'Sci-Fi', visibility='public').pk}/"
    anas = f"/lists/{make_list(ana, 'Sci-Fi', visibility='public').pk}/"
    assert "Add friend" not in get(client, anas)
    assert "You asked Ben to be friends." in press(client, bens, "Add friend")
    assert "Add friend" not in get(client, bens)  # Waiting for his answer.
    add_friend(ben, ana)
    assert "Add friend" not in get(client, bens)
    assert "Add friend" not in get(Client(), bens)


# Finding people


@pytest.mark.parametrize("typed", ["Ben", "ben", "@Ben", " Ben "])
def test_find_someone_by_username(client: Client, ana: User, ben: User, typed: str) -> None:
    assert client.get("/friends/", {"find": typed})["Location"] == "/@Ben/"


@pytest.mark.parametrize("typed", ["Be", "Nobody", "ben@example.com"])
def test_find_needs_the_whole_username(client: Client, ana: User, ben: User, typed: str) -> None:
    page = client.get("/friends/", {"find": typed}).content.decode()
    assert "Nobody has that username." in page
    assert "/@Ben/" not in page


# Becoming friends


def test_ask_and_accept(client: Client, ana: User, ben: User) -> None:
    page = press(client, "/@Ben/", "Add friend")
    assert "You asked Ben to be friends." in page
    assert "Waiting for an answer" in page
    assert not friends_of(ana).exists()  # Ben hasn't said anything yet.
    assert not friends_of(ben).exists()

    bens = Client()
    bens.force_login(ben)
    assert "Friend requests" in get(bens, "/friends/")
    assert "You and Ana are friends." in press(bens, "/friends/", "Accept")
    assert list(friends_of(ana)) == [ben]
    assert list(friends_of(ben)) == [ana]
    for page in (get(client, "/friends/"), get(bens, "/friends/")):
        assert "Friend requests" not in page
        assert "Waiting for an answer" not in page


def test_asking_again_is_not_a_yes(ana: User, ben: User) -> None:
    assert add_friend(ana, ben) is False
    assert add_friend(ana, ben) is False
    assert Friendship.objects.get().accepted_at is None


def test_adding_a_friend_again_changes_nothing(ana: User, ben: User) -> None:
    add_friend(ana, ben)
    add_friend(ben, ana)
    before = Friendship.objects.get().accepted_at
    assert add_friend(ana, ben) is True
    assert add_friend(ben, ana) is True
    assert Friendship.objects.get().accepted_at == before


def test_a_yes_or_no_only_counts_for_those_two(ana: User, ben: User) -> None:
    cleo = sign_up("Cleo")
    add_friend(ana, ben)
    add_friend(cleo, ben)
    add_friend(cleo, ana)  # Cleo can't say yes to Ana on Ben's behalf.
    assert not friends_of(ana).exists()
    add_friend(ben, ana)  # A yes to Ana isn't a yes to Cleo.
    assert list(friends_of(ben)) == [ana]
    remove_friend(ben, cleo)
    assert list(friends_of(ben)) == [ana]


@pytest.mark.parametrize(
    ("ana_asked", "accepted", "button"),
    [
        (True, False, "Cancel request"),
        (False, False, "Decline"),
        (True, True, "Remove"),
        (False, True, "Remove"),
    ],
)
def test_cancel_decline_and_unfriend(
    client: Client, ana: User, ben: User, ana_asked: bool, accepted: bool, button: str
) -> None:
    first, second = (ana, ben) if ana_asked else (ben, ana)
    add_friend(first, second)
    if accepted:
        add_friend(second, first)
    assert "Removed Ben." in press(client, "/friends/", button)
    assert not Friendship.objects.exists()


@pytest.mark.parametrize("action", ["add", "remove"])
def test_buttons_refuse_the_wrong_request(
    client: Client, ana: User, ben: User, action: str
) -> None:
    add_friend(ben, ana)
    assert client.post(f"/@Ana/{action}/").status_code == 404  # Yourself.
    assert client.get(f"/@Ben/{action}/").status_code == 405  # A link can't press a button.
    assert Client().post(f"/@Ben/{action}/")["Location"].startswith("/login/")
    assert Friendship.objects.get().accepted_at is None


def test_friends_page_needs_login(client: Client) -> None:
    assert client.get("/friends/")["Location"] == "/login/?next=/friends/"


def test_deleting_an_account_removes_its_friendships(ana: User, ben: User) -> None:
    add_friend(ana, ben)
    add_friend(ben, ana)
    ben.delete()
    assert not friends_of(ana).exists()
    assert not Friendship.objects.exists()


def test_database_refuses_a_second_row_or_yourself(ana: User, ben: User) -> None:
    add_friend(ana, ben)
    with pytest.raises(IntegrityError, match="one_per_pair"), transaction.atomic():
        Friendship.objects.create(from_user=ben, to_user=ana)
    with pytest.raises(IntegrityError, match="not_yourself"):
        Friendship.objects.create(from_user=ana, to_user=ana)
