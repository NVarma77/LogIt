import pytest
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery-staple"
BAD_LOGIN = "Please enter a correct username and password."


def signup_data(**overrides: str) -> dict[str, str]:
    return {"username": "NeelV", "email": "neel@example.com", "password": PASSWORD, **overrides}


def test_signup_creates_user_and_logs_in(client: Client) -> None:
    response = client.post("/signup/", signup_data())
    assert response.status_code == 302
    assert response["Location"] == "/lists/"
    assert "neel@example.com" in client.get("/me/").content.decode()


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"username": "admin"}, "That username is reserved."),
        ({"password": "123"}, "This password is too short."),
    ],
)
def test_signup_shows_rule_errors(client: Client, overrides: dict[str, str], error: str) -> None:
    response = client.post("/signup/", signup_data(**overrides))
    assert response.status_code == 200
    assert error in response.content.decode()
    assert not User.objects.exists()


def test_signup_rejects_taken_username_in_other_case(client: Client) -> None:
    register_user(username="NeelV", email="neel@example.com", password=PASSWORD)
    response = client.post("/signup/", signup_data(username="neelv", email="other@example.com"))
    assert "That username is taken." in response.content.decode()


def test_login_ignores_username_case(client: Client) -> None:
    register_user(username="NeelV", email="neel@example.com", password=PASSWORD)
    response = client.post("/login/", {"username": "neelv", "password": PASSWORD})
    assert response.status_code == 302
    assert response["Location"] == "/lists/"


def test_password_with_spaces_at_the_ends_works(client: Client) -> None:
    client.post("/signup/", signup_data(password=f" {PASSWORD} "))
    client.post("/logout/")
    response = client.post("/login/", {"username": "NeelV", "password": f" {PASSWORD} "})
    assert response.status_code == 302


def test_login_error_does_not_reveal_which_usernames_exist(client: Client) -> None:
    register_user(username="NeelV", email="neel@example.com", password=PASSWORD)
    wrong_password = client.post("/login/", {"username": "NeelV", "password": "nope"})
    no_such_user = client.post("/login/", {"username": "ghost", "password": "nope"})
    assert BAD_LOGIN in wrong_password.content.decode()
    assert BAD_LOGIN in no_such_user.content.decode()


def test_me_requires_login(client: Client) -> None:
    response = client.get("/me/")
    assert response.status_code == 302
    assert response["Location"] == "/login/?next=/me/"


def test_logout(client: Client) -> None:
    client.post("/signup/", signup_data())
    assert client.post("/logout/").status_code == 302
    assert client.get("/me/").status_code == 302
