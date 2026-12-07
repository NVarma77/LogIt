from django.contrib.postgres.fields import ArrayField
from django.db import models

from apps.catalog.models import Category, Topic


class TopicSearch(models.Model):
    """One topic decision on the New list form. Measures topic reuse and feeds the eval."""

    query = models.CharField(max_length=100)  # What the user typed.
    category = models.ForeignKey(Category, on_delete=models.PROTECT)  # The category they picked.
    suggested = ArrayField(models.BigIntegerField())  # Suggested topic ids, best first.
    topic = models.ForeignKey(Topic, null=True, on_delete=models.SET_NULL)  # Where they ended up.
    created_new = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.query
