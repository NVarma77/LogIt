import datetime

from django.db import transaction

from apps.accounts.models import User
from apps.catalog.models import Category, Topic
from apps.catalog.services import get_or_create_item, get_or_create_topic
from apps.lists.models import Entry, List
from apps.search.services import log_topic_search


@transaction.atomic
def create_list(
    *,
    owner: User,
    category: Category,
    topic_name: str,
    is_public: bool,
    suggested: list[Topic] | None = None,
    picked: Topic | None = None,
) -> List:
    """Create a list on the picked suggestion, or on the typed topic (reused if it exists).

    Logs the topic decision. Raises ValidationError if the user already has a list for it.
    """
    if picked is not None:
        topic, created = picked, False
    else:
        topic, created = get_or_create_topic(category=category, name=topic_name, user=owner)
    new_list = List(owner=owner, topic=topic, is_public=is_public)
    new_list.full_clean()
    new_list.save()
    log_topic_search(
        query=topic_name,
        category=category,
        suggested=suggested or [],
        topic=topic,
        created_new=created,
    )
    return new_list


def add_entry(
    *, the_list: List, item_name: str, rating: int, review: str, date: datetime.date
) -> Entry:
    """Log an item on a list; the item is shared and lives in the list's category."""
    item = get_or_create_item(category=the_list.topic.category, name=item_name)
    entry = Entry(list=the_list, item=item, rating=rating, review=review, date=date)
    entry.full_clean()
    entry.save()
    return entry
