import json
import logging
import re

import pytest
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import Client, RequestFactory
from django.views.defaults import server_error
from structlog.stdlib import ProcessorFormatter

pytestmark = pytest.mark.django_db


def test_pg_trgm_installed() -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_extension WHERE extname = 'pg_trgm'")
        assert cursor.fetchone() is not None


def test_response_gets_new_request_id(client: Client) -> None:
    response = client.get("/")
    assert len(response["X-Request-ID"]) == 32


def test_safe_incoming_request_id_is_reused(client: Client) -> None:
    response = client.get("/", headers={"X-Request-ID": "lb-abc.123"})
    assert response["X-Request-ID"] == "lb-abc.123"


def test_unsafe_incoming_request_id_is_replaced(client: Client) -> None:
    response = client.get("/", headers={"X-Request-ID": "bad\nvalue"})
    assert response["X-Request-ID"] != "bad\nvalue"


def test_logs_are_json_with_request_id(client: Client, caplog: pytest.LogCaptureFixture) -> None:
    client.get("/missing", headers={"X-Request-ID": "trace-me"})
    # Render what the request logged with the app's own JSON formatter.
    formatter = next(
        h.formatter
        for h in logging.getLogger().handlers
        if isinstance(h.formatter, ProcessorFormatter)
    )
    lines = [json.loads(formatter.format(record)) for record in caplog.records]
    # Both our request line and Django's own "Not Found" warning carry the ID.
    assert {"request", "Not Found: /missing"} <= {
        line["event"] for line in lines if line.get("request_id") == "trace-me"
    }


def test_page_with_static_files_renders(client: Client) -> None:
    """The admin login page uses {% static %}; see the static-files fixture in conftest.py."""
    response = client.get("/admin/login/")
    assert response.status_code == 200
    assert "/static/admin/css/base.css" in response.content.decode()


def test_files_on_the_front_page_exist(client: Client) -> None:
    """A wrong path is only a missing picture here, but in production it breaks the whole page."""
    page = client.get("/").content.decode()
    files = set(re.findall(r'/static/([^"#]+)', page))
    assert {"core/app.css", "core/favicon.svg", "core/share.jpg"} <= files
    assert [file for file in files if not finders.find(file)] == []


def test_every_picture_on_the_front_page_is_credited(client: Client) -> None:
    pictures = set(re.findall(r"/static/core/landing/[^\"]+", client.get("/").content.decode()))
    credits = re.findall(
        r'<li><a href="https://commons\.wikimedia\.org/wiki/File:[^"]+">',
        client.get("/credits/").content.decode(),
    )
    assert len(credits) == len(set(credits)) == len(pictures) > 0


def test_missing_page_looks_like_the_app(client: Client) -> None:
    response = client.get("/nope/")
    assert response.status_code == 404
    page = response.content.decode()
    assert "Nothing here" in page
    assert "core/app.css" in page


def test_crash_page_looks_like_the_app(rf: RequestFactory) -> None:
    """Django draws this one without the request, so nothing on it may need to know who's asking."""
    response = server_error(rf.get("/"))
    assert response.status_code == 500
    page = response.content.decode()
    assert "Something broke" in page
    assert "core/app.css" in page
    assert "Log in" not in page  # It can't tell whether you already are.


def test_expired_form_page_looks_like_the_app() -> None:
    response = Client(enforce_csrf_checks=True).post("/login/", {"username": "a", "password": "b"})
    assert response.status_code == 403
    page = response.content.decode()
    assert "Try that again" in page
    assert "core/app.css" in page
