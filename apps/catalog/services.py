from apps.accounts.models import User
from apps.catalog.models import Category, Item, Topic


def find_topic(*, category: Category, name: str) -> Topic | None:
    """The topic whose name matches ignoring case and extra spaces, if any."""
    return Topic.objects.filter(category=category, name__iexact=" ".join(name.split())).first()


def get_or_create_topic(*, category: Category, name: str, user: User) -> tuple[Topic, bool]:
    """Reuse the matching topic, or create it. Returns (topic, created)."""
    topic = find_topic(category=category, name=name)
    if topic is not None:
        return topic, False
    name = " ".join(name.split())
    return Topic.objects.create(category=category, name=name, created_by=user), True


def get_or_create_item(*, category: Category, name: str) -> Item:
    """Reuse an item whose name matches ignoring case and extra spaces; otherwise create it.

    Enforced here, not by a database constraint, on purpose: same-name items can be different
    things ("Dune" 1984 vs 2021), and Phase 4 will tell them apart with external IDs.
    """
    name = " ".join(name.split())
    item = Item.objects.filter(category=category, name__iexact=name).first()
    if item is None:
        item = Item.objects.create(category=category, name=name)
    return item
