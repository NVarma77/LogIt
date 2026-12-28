import pytest
from django.test import Client

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Topic
from apps.lists.models import List
from apps.lists.services import create_list
from apps.search.models import TopicSearch
from apps.search.services import suggest_topics

pytestmark = pytest.mark.django_db


@pytest.fixture
def alice() -> User:
    return register_user(username="Alice", email="alice@example.com", password="correct-horse-1")


@pytest.fixture
def bob() -> User:
    return register_user(username="Bob", email="bob@example.com", password="correct-horse-1")


def category(name: str) -> Category:
    return Category.objects.get(name=name)


def public_topic(owner: User, name: str, in_category: str = "Food") -> Topic:
    return create_list(
        owner=owner, category=category(in_category), topic_name=name, visibility="public"
    ).topic


def test_typo_finds_topic(alice: User) -> None:
    coffee = public_topic(alice, "Coffee Shops")
    assert suggest_topics("cofee shop", category("Food")) == [coffee]


def test_nothing_similar_means_no_suggestions(alice: User) -> None:
    public_topic(alice, "Coffee Shops")
    assert suggest_topics("ramen", category("Food")) == []


@pytest.mark.parametrize("visibility", ["private", "friends"])
def test_only_public_topics_are_suggested(alice: User, visibility: str) -> None:
    food = category("Food")
    create_list(owner=alice, category=food, topic_name="Coffee Shops", visibility=visibility)
    assert suggest_topics("cofee shop", food) == []


def test_chosen_category_ranks_first(alice: User) -> None:
    # "coffee" is more similar to "Coffee Shops" (0.54) than "Coffee Table Books" (0.37) ...
    shops = public_topic(alice, "Coffee Shops", "Food")
    books = public_topic(alice, "Coffee Table Books", "Books")
    # ... but searching in Books puts the Books topic first.
    assert suggest_topics("coffee", category("Books")) == [books, shops]
    assert suggest_topics("coffee", category("Food")) == [shops, books]


def new_list(client: Client, topic: str, **extra: str) -> str:
    food = str(category("Food").pk)
    data = {"category": food, "topic": topic, "visibility": "private", **extra}
    return client.post("/lists/new/", data).content.decode()


def test_suggestions_shown_before_creating(client: Client, alice: User, bob: User) -> None:
    public_topic(alice, "Coffee Shops")
    client.force_login(bob)
    page = new_list(client, "cofee shop")
    assert "Did you mean:" in page
    assert "Coffee Shops (Food)" in page
    # Enter presses a form's first button, so that can't be one that picks a topic.
    assert page.index("Check again</button>") < page.index('name="choice"')
    assert not List.objects.filter(owner=bob).exists()


def test_picking_a_suggestion_reuses_it_and_logs(client: Client, alice: User, bob: User) -> None:
    coffee = public_topic(alice, "Coffee Shops")
    client.force_login(bob)
    new_list(client, "cofee shop", choice=str(coffee.pk))
    assert List.objects.get(owner=bob).topic == coffee
    log = TopicSearch.objects.latest("created_at")
    assert (log.query, log.suggested, log.topic, log.created_new) == (
        "cofee shop",
        [coffee.pk],
        coffee,
        False,
    )


def test_create_new_instead_and_log(client: Client, alice: User, bob: User) -> None:
    coffee = public_topic(alice, "Coffee Shops")
    client.force_login(bob)
    new_list(client, "Coffee Shops NYC", choice="new")
    topic = List.objects.get(owner=bob).topic
    assert topic.name == "Coffee Shops NYC"
    log = TopicSearch.objects.latest("created_at")
    assert (log.suggested, log.topic, log.created_new) == ([coffee.pk], topic, True)


def test_no_suggestions_creates_directly(client: Client, bob: User) -> None:
    client.force_login(bob)
    new_list(client, "Ramen")
    assert List.objects.get(owner=bob).topic.name == "Ramen"
    log = TopicSearch.objects.latest("created_at")
    assert (log.suggested, log.created_new) == ([], True)


def test_exact_match_reuses_without_asking(client: Client, alice: User, bob: User) -> None:
    coffee = public_topic(alice, "Coffee Shops")
    client.force_login(bob)
    new_list(client, "coffee shops")
    assert List.objects.get(owner=bob).topic == coffee
    assert TopicSearch.objects.latest("created_at").created_new is False


def test_cannot_pick_a_topic_that_was_not_suggested(client: Client, alice: User, bob: User) -> None:
    public_topic(alice, "Coffee Shops")
    hidden = create_list(
        owner=alice, category=category("Food"), topic_name="Secret Cafe", visibility="private"
    ).topic
    client.force_login(bob)
    new_list(client, "cofee shop", choice=str(hidden.pk))  # Tampered button value.
    assert List.objects.get(owner=bob).topic != hidden
