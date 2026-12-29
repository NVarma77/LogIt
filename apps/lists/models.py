import datetime

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.db import models

from apps.accounts.models import User
from apps.catalog.models import Item, Topic
from apps.friends.services import friends_of


class ListQuerySet(models.QuerySet["List"]):
    def visible_to(self, user: User | AnonymousUser) -> "ListQuerySet":
        """The one place that decides who can see a list."""
        visible = models.Q(visibility=List.Visibility.PUBLIC)
        if user.is_authenticated:
            visible |= models.Q(owner=user)
            visible |= models.Q(visibility=List.Visibility.FRIENDS, owner__in=friends_of(user))
        return self.filter(visible)

    def for_cards(self) -> "ListQuerySet":
        """What list_card.html shows, newest first."""
        return (
            self.select_related("topic__category")
            .annotate(entry_count=models.Count("entry"))
            .prefetch_related(
                models.Prefetch(
                    "entry_set",
                    # Only the first few of each list: the strip has no room for more.
                    Entry.objects.select_related("item").order_by("-rating", "-date", "-pk")[:8],
                    to_attr="best",
                )
            )
            .order_by("-created_at")
        )


class List(models.Model):
    """A user's collection under one topic."""

    class Visibility(models.TextChoices):
        PRIVATE = "private"
        FRIENDS = "friends", "Friends only"
        PUBLIC = "public"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    visibility = models.CharField(
        max_length=7, choices=Visibility.choices, default=Visibility.PRIVATE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ListQuerySet.as_manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "topic"],
                name="lists_list_one_per_topic_per_user",
                violation_error_message="You already have a list for this topic.",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.owner} / {self.topic}"


class Entry(models.Model):
    """One item on a list, with its rating, review, and date."""

    list = models.ForeignKey(List, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.PROTECT)
    rating = models.PositiveSmallIntegerField()
    review = models.TextField(blank=True)
    date = models.DateField(default=datetime.date.today)
    # When it was logged. `date` is when it happened, and the user can change that one.
    # Null on entries from before this column existed: nobody knows their real time.
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["list", "item"],
                name="lists_entry_one_per_item_per_list",
                violation_error_message="This item is already on the list.",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name="lists_entry_rating_1_to_5",
                violation_error_message="Rating must be from 1 to 5.",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.item} ({self.rating}/5)"

    @property
    def month(self) -> str:
        """The diary's headings: "December 2026"."""
        return f"{self.date:%B %Y}"


class ToTry(models.Model):
    """Something the owner wants to get to. Logging it takes it off the queue (see save_entry)."""

    list = models.ForeignKey(List, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["list", "item"],
                name="lists_totry_one_per_item_per_list",
                violation_error_message="You're already planning to try this one.",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.item} (to try)"
