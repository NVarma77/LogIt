from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class Category(models.Model):
    """Fixed top-level grouping (Movies, Books, ...). Seeded by a migration."""

    name = models.CharField(max_length=50, unique=True)

    def __str__(self) -> str:
        return self.name


class Topic(models.Model):
    """User-created, belongs to exactly one category."""

    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    # Topics outlive their creator: other people's lists may use them.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    # Null on topics from before this column existed.
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        constraints = [
            # "Coffee Shops" and "coffee shops" can't both exist in one category.
            models.UniqueConstraint(
                models.F("category"), Lower("name"), name="catalog_topic_name_unique_per_category"
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Item(models.Model):
    """The thing being rated, shared by everyone who logs it (see ADR 005)."""

    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)

    def __str__(self) -> str:
        return self.name
