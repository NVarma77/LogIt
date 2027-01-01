import json
import logging
import re
from typing import Any
from urllib.error import URLError

import pytest
from django.core import mail
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.test import Client
from pytest_django.fixtures import Settings

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.core import email as brevo

pytestmark = pytest.mark.django_db

OLD, NEW = "correct-horse-battery-staple", " paper-lantern-river-9 "


@pytest.fixture(autouse=True)
def _can_send_email(settings: Settings) -> None:
    settings.CAN_SEND_EMAIL = True
    cache.clear()  # Forget who was just emailed.


@pytest.fixture
def user() -> User:
    return register_user(username="Reader", email="reader@example.com", password=OLD)


def ask_for_link(client: Client, email: str = "reader@example.com") -> str:
    """The link in the email, without the site's address."""
    client.post("/forgot/", {"email": email})
    found = re.search(r"http://testserver(/reset/\S+)", str(mail.outbox[-1].body))
    assert found
    return found[1]


def choose(client: Client, link: str, password: str = NEW) -> str:
    """Open the link, send the form, and return the page that comes after."""
    form = client.get(link, follow=True).redirect_chain[-1][0]
    data = {"new_password1": password, "new_password2": password}
    return client.post(form, data, follow=True).content.decode()


def test_login_page_leads_to_it(client: Client) -> None:
    assert 'href="/forgot/"' in client.get("/login/").content.decode()


def test_reset_password_from_start_to_finish(client: Client, user: User) -> None:
    other_device = Client()
    other_device.force_login(user)
    link = ask_for_link(client, "READER@example.com")
    assert mail.outbox[0].to == ["reader@example.com"]
    assert mail.outbox[0].subject == "Choose a new LogIt password"
    assert "your username, Reader." in str(mail.outbox[0].body)

    assert "Password changed. Log in with your new one." in choose(client, link)
    assert other_device.get("/me/").status_code == 302  # Logged out.
    assert Client().login(username="Reader", password=NEW)
    assert not Client().login(username="Reader", password=OLD)


def test_a_link_works_once(client: Client, user: User) -> None:
    link = ask_for_link(client)
    choose(client, link)
    assert "This link has expired." in Client().get(link, follow=True).content.decode()


def test_a_link_stops_working_after_an_hour(client: Client, user: User, settings: Settings) -> None:
    link = ask_for_link(client)
    assert settings.PASSWORD_RESET_TIMEOUT == 60 * 60
    settings.PASSWORD_RESET_TIMEOUT = -1
    assert "This link has expired." in client.get(link, follow=True).content.decode()


def test_a_changed_link_does_not_work(client: Client, user: User) -> None:
    link = ask_for_link(client)
    assert "This link has expired." in client.get(f"{link[:-3]}xx/", follow=True).content.decode()


def test_new_password_follows_the_rules(client: Client, user: User) -> None:
    assert "too common" in choose(client, ask_for_link(client), "password")
    assert Client().login(username="Reader", password=OLD)


def test_does_not_say_whether_an_address_has_an_account(client: Client, user: User) -> None:
    known = client.post("/forgot/", {"email": "reader@example.com"}, follow=True)
    unknown = client.post("/forgot/", {"email": "nobody@example.com"}, follow=True)
    assert known.content == unknown.content
    assert len(mail.outbox) == 1


def test_asking_again_right_away_sends_nothing(client: Client, user: User) -> None:
    for _ in range(3):
        assert client.post("/forgot/", {"email": user.email})["Location"] == "/forgot/sent/"
    assert len(mail.outbox) == 1


def test_token_stays_out_of_the_logs(
    client: Client, user: User, caplog: pytest.LogCaptureFixture
) -> None:
    link = ask_for_link(client)
    caplog.set_level(logging.INFO)
    client.get(link)
    logged = " ".join(str(record.msg) for record in caplog.records)
    assert "/***/" in logged
    assert link.split("/")[3] not in logged


def test_hidden_while_email_is_not_set_up(client: Client, settings: Settings) -> None:
    settings.CAN_SEND_EMAIL = False
    assert "/forgot/" not in client.get("/login/").content.decode()
    assert client.get("/forgot/").status_code == 404


class Answer:
    def __enter__(self) -> None: ...
    def __exit__(self, *args: object) -> None: ...


def test_brevo_gets_the_email(monkeypatch: pytest.MonkeyPatch, settings: Settings) -> None:
    settings.BREVO_API_KEY = "test-key"
    requests: list[Any] = []

    def answer(request: Any, timeout: int) -> Answer:
        requests.append(request)
        return Answer()

    monkeypatch.setattr(brevo, "urlopen", answer)
    message = EmailMessage("Hi", "Text", "LogIt <from@example.com>", ["to@example.com"])
    assert brevo.BrevoBackend().send_messages([message]) == 1
    assert requests[0].full_url == "https://api.brevo.com/v3/smtp/email"
    assert requests[0].get_header("Api-key") == "test-key"
    assert json.loads(requests[0].data) == {
        "sender": {"name": "LogIt", "email": "from@example.com"},
        "to": [{"email": "to@example.com"}],
        "subject": "Hi",
        "textContent": "Text",
    }


def test_page_still_works_when_brevo_does_not(
    client: Client, user: User, monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    def fail(request: Any, timeout: int) -> Answer:
        raise URLError("down")

    monkeypatch.setattr(brevo, "urlopen", fail)
    settings.BREVO_API_KEY = "test-key"
    settings.EMAIL_BACKEND = "apps.core.email.BrevoBackend"
    assert client.post("/forgot/", {"email": user.email})["Location"] == "/forgot/sent/"
