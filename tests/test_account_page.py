import datetime

import pytest
from django.contrib.auth import SESSION_KEY
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Item, Topic
from apps.lists.models import Entry, List, ToTry
from apps.lists.services import add_entry, add_to_try, create_list

pytestmark = pytest.mark.django_db

# Spaces at the ends on purpose: every form has to keep them.
PASSWORD = " correct-horse-battery-staple "
NEW_PASSWORD = "paper-lantern-river-9"


@pytest.fixture
def user(client: Client) -> User:
    """A user who is logged in on `client`."""
    user = register_user(username="Reader", email="reader@example.com", password=PASSWORD)
    client.force_login(user)
    return user


@pytest.fixture
def other() -> User:
    return register_user(username="Other", email="other@example.com", password=PASSWORD)


def make_list(owner: User) -> List:
    books = Category.objects.get(name="Books")
    return create_list(owner=owner, category=books, topic_name="Sci-Fi", visibility="public")


@pytest.mark.parametrize("path", ["/me/", "/me/password/", "/me/delete/"])
def test_account_pages_need_login(client: Client, path: str) -> None:
    assert client.get(path)["Location"] == f"/login/?next={path}"


def test_every_page_leads_to_the_account_page_and_on_from_there(client: Client, user: User) -> None:
    assert '<a href="/me/" aria-label="Your account">' in client.get("/lists/").content.decode()
    page = client.get("/me/").content.decode()
    assert 'href="/me/password/"' in page
    assert 'href="/me/delete/"' in page
    assert '<form method="post" action="/logout/">' in page


def test_change_display_name(client: Client, user: User) -> None:
    # The extra fields aren't on the form, so sending them anyway must do nothing.
    data = {"display_name": "Bookworm", "email": user.email, "username": "x", "is_superuser": "on"}
    response = client.post("/me/", data, follow=True)
    assert "Saved." in response.content.decode()
    user.refresh_from_db()
    assert (user.display_name, user.username, user.is_superuser) == ("Bookworm", "Reader", False)


def test_display_name_never_hides_the_username(client: Client, user: User, other: User) -> None:
    user.display_name = "Other"  # Display names aren't unique, so this is allowed.
    user.save()
    page = client.get(f"/lists/{make_list(user).pk}/").content.decode()
    assert "Other @Reader</a>" in page


@pytest.mark.parametrize("password", ["", "wrong"])
def test_changing_email_needs_the_password(client: Client, user: User, password: str) -> None:
    data = {"display_name": "", "email": "new@example.com", "current_password": password}
    response = client.post("/me/", data)
    assert "Enter your current password to change your email." in response.content.decode()
    user.refresh_from_db()
    assert user.email == "reader@example.com"


def test_change_email(client: Client, user: User) -> None:
    data = {"display_name": "", "email": "New@Example.com", "current_password": PASSWORD}
    assert client.post("/me/", data)["Location"] == "/me/"
    user.refresh_from_db()
    assert user.email == "new@example.com"


def test_cannot_take_someone_elses_email(client: Client, user: User, other: User) -> None:
    data = {"display_name": "", "email": "OTHER@example.com", "current_password": PASSWORD}
    assert "already exists" in client.post("/me/", data).content.decode()
    user.refresh_from_db()
    assert user.email == "reader@example.com"


def test_change_password_logs_out_other_devices(client: Client, user: User) -> None:
    other_device = Client()
    other_device.force_login(user)
    data = {
        "old_password": PASSWORD,
        "new_password1": NEW_PASSWORD,
        "new_password2": NEW_PASSWORD,
    }
    assert "Password changed." in client.post("/me/password/", data, follow=True).content.decode()
    assert client.get("/me/").status_code == 200
    assert other_device.get("/me/").status_code == 302
    assert Client().login(username="Reader", password=NEW_PASSWORD)
    assert not Client().login(username="Reader", password=PASSWORD)


def test_deleting_an_account_needs_the_password(client: Client, user: User) -> None:
    assert client.get("/me/delete/").status_code == 200  # Only opening the page deletes nothing.
    response = client.post("/me/delete/", {"current_password": "wrong"})
    assert "That&#x27;s not your password." in response.content.decode()
    assert User.objects.filter(pk=user.pk).exists()


def test_delete_account_removes_only_your_own_things(
    client: Client, user: User, other: User
) -> None:
    today = datetime.date.today()
    mine, theirs = make_list(user), make_list(other)  # Same topic, created by `user`.
    for the_list in (mine, theirs):
        add_entry(the_list=the_list, item_name="Dune", rating=5, review="", date=today)
        add_to_try(the_list=the_list, item_name="Emma")

    response = client.post("/me/delete/", {"current_password": PASSWORD}, follow=True)
    assert "Your account is deleted." in response.content.decode()
    assert SESSION_KEY not in client.session  # Logged out.
    assert list(User.objects.all()) == [other]
    assert list(List.objects.all()) == [theirs]
    assert Entry.objects.get().list == theirs
    assert ToTry.objects.get().list == theirs
    assert Topic.objects.get().created_by is None
    assert Item.objects.count() == 2
