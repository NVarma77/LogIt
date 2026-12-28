from django.contrib.postgres.search import TrigramSimilarity
from django.db.models import BooleanField, Exists, ExpressionWrapper, OuterRef, Q

from apps.catalog.models import Category, Topic
from apps.lists.models import List
from apps.search.models import TopicSearch

# Postgres's default for pg_trgm. Scored by the eval (ADR 008).
SIMILARITY_THRESHOLD = 0.3


def suggest_topics(query: str, category: Category, limit: int = 5) -> list[Topic]:
    """Topics with names similar to the query: the chosen category first, then the others.

    Only topics with at least one public list. Topics that are only on private or friends-only lists
    are never revealed.
    """
    query = " ".join(query.split())
    return list(
        Topic.objects.filter(
            Exists(List.objects.filter(topic=OuterRef("pk"), visibility=List.Visibility.PUBLIC))
        )
        .annotate(
            similarity=TrigramSimilarity("name", query),
            same_category=ExpressionWrapper(Q(category=category), output_field=BooleanField()),
        )
        .filter(similarity__gte=SIMILARITY_THRESHOLD)
        .select_related("category")
        .order_by("-same_category", "-similarity")[:limit]
    )


def log_topic_search(
    *, query: str, category: Category, suggested: list[Topic], topic: Topic, created_new: bool
) -> None:
    TopicSearch.objects.create(
        query=query,
        category=category,
        suggested=[t.pk for t in suggested],
        topic=topic,
        created_new=created_new,
    )
