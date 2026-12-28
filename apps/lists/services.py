import datetime

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.accounts.models import User
from apps.catalog.models import Category, Item, Topic
from apps.catalog.services import get_or_create_item, get_or_create_topic
from apps.lists.models import Entry, List, ToTry
from apps.search.services import log_topic_search


def create_list(
    *,
    owner: User,
    category: Category,
    topic_name: str,
    visibility: str,
    suggested: list[Topic] | None = None,
    picked: Topic | None = None,
) -> List:
    return save_list(
        List(owner=owner, visibility=visibility),
        category=category,
        topic_name=topic_name,
        suggested=suggested or [],
        picked=picked,
    )


@transaction.atomic
def save_list(
    the_list: List,
    *,
    category: Category,
    topic_name: str,
    suggested: list[Topic],
    picked: Topic | None,
) -> List:
    """Save a new or edited list under the picked suggestion, or under the typed topic.

    Topics are shared, so an edited name moves the list to another topic; the old one stays as it
    is for everyone else. Logs the topic decision. Raises ValidationError if the user already has a
    list for it.
    """
    if picked is not None:
        topic, created = picked, False
    else:
        topic, created = get_or_create_topic(
            category=category, name=topic_name, user=the_list.owner
        )
    if topic.pk == the_list.topic_id:
        others = List.objects.exclude(owner=the_list.owner)
        fix_capitals(topic, topic_name, used_by_others=others.filter(topic=topic).exists())
    else:
        the_list.topic = topic
        log_topic_search(
            query=topic_name,
            category=category,
            suggested=suggested,
            topic=topic,
            created_new=created,
        )
    the_list.full_clean()
    the_list.save()
    return the_list


def add_entry(
    *, the_list: List, item_name: str, rating: int, review: str, date: datetime.date
) -> Entry:
    return save_entry(Entry(list=the_list, rating=rating, review=review, date=date), item_name)


@transaction.atomic
def save_entry(entry: Entry, item_name: str) -> Entry:
    """Save a new or edited entry under this name. The item lives in the list's category.

    Items are shared, so an edited name moves the entry to another item; the old one stays as it is
    for everyone else. If the item was in the list's to-try queue, it comes off: it's been tried.
    """
    item = get_or_create_item(category=entry.list.topic.category, name=item_name)
    if item.pk == entry.item_id:
        others = List.objects.exclude(owner=entry.list.owner)
        logged, queued = others.filter(entry__item=item), others.filter(totry__item=item)
        fix_capitals(item, item_name, used_by_others=logged.exists() or queued.exists())
    entry.item = item
    entry.full_clean()
    entry.save()
    ToTry.objects.filter(list=entry.list, item=item).delete()
    return entry


def fix_capitals(shared: Item | Topic, typed: str, *, used_by_others: bool) -> None:
    """Rename "gta v" to "GTA V". Matching ignores capitals, so both are the same shared row. It's
    the one fix that can't move to another row, so it's refused if anyone else would see it change.
    """
    name = " ".join(typed.split())
    if name == shared.name:
        return
    if used_by_others:
        raise ValidationError("Other lists use this name too, so its capitals can't change.")
    shared.name = name
    shared.save()


def add_to_try(*, the_list: List, item_name: str) -> ToTry:
    """Queue an item for later. Raises ValidationError if it's already queued or logged."""
    item = get_or_create_item(category=the_list.topic.category, name=item_name)
    # Checked here because a database constraint can only look at its own table.
    if Entry.objects.filter(list=the_list, item=item).exists():
        raise ValidationError("You've already logged this one.")
    to_try = ToTry(list=the_list, item=item)
    to_try.full_clean()
    to_try.save()
    return to_try
