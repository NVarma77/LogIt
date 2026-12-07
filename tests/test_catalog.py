import pytest
from django.db import IntegrityError

from apps.accounts.models import User
from apps.accounts.services import register_user
from apps.catalog.models import Category, Topic
from apps.catalog.services import get_or_create_item, get_or_create_topic

pytestmark = pytest.mark.django_db


@pytest.fixture
def user() -> User:
    return register_user(
        username="NeelV", email="neel@example.com", password="correct-horse-battery"
    )


def test_fixed_categories_are_seeded() -> None:
    assert set(Category.objects.values_list("name", flat=True)) == {
        "Movies",
        "Books",
        "Food",
        "Places",
        "Games",
    }


def test_topic_reused_ignoring_case_and_spaces(user: User) -> None:
    food = Category.objects.get(name="Food")
    first, created = get_or_create_topic(category=food, name="Coffee Shops", user=user)
    again, created_again = get_or_create_topic(category=food, name="  coffee   SHOPS ", user=user)
    assert again == first
    assert (created, created_again) == (True, False)
    assert first.name == "Coffee Shops"
    assert first.created_by == user


def test_same_name_in_other_category_is_a_separate_topic(user: User) -> None:
    books, _ = get_or_create_topic(
        category=Category.objects.get(name="Books"), name="Dune", user=user
    )
    movies, _ = get_or_create_topic(
        category=Category.objects.get(name="Movies"), name="Dune", user=user
    )
    assert books != movies


def test_database_blocks_duplicate_topic() -> None:
    food = Category.objects.get(name="Food")
    Topic.objects.create(category=food, name="Coffee Shops")
    with pytest.raises(IntegrityError):
        Topic.objects.create(category=food, name="COFFEE SHOPS")


def test_topic_survives_creator_deletion(user: User) -> None:
    topic, _ = get_or_create_topic(
        category=Category.objects.get(name="Food"), name="Tacos", user=user
    )
    user.delete()
    topic.refresh_from_db()
    assert topic.created_by is None


def test_item_reused_ignoring_case_and_spaces() -> None:
    movies = Category.objects.get(name="Movies")
    first = get_or_create_item(category=movies, name="Dune")
    assert get_or_create_item(category=movies, name="  dUNE ") == first


def test_same_item_name_in_other_category_is_a_separate_item() -> None:
    books = get_or_create_item(category=Category.objects.get(name="Books"), name="Dune")
    movies = get_or_create_item(category=Category.objects.get(name="Movies"), name="Dune")
    assert books != movies
