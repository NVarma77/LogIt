from django.conf import settings
from django.db import models
from django.db.models.functions import Greatest, Least


class Friendship(models.Model):
    """One row per pair of people: a request first, a friendship once it's accepted."""

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+"
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True)  # Empty while it's still a request.

    class Meta:
        constraints = [
            # Sorted by id, so it's the same pair no matter who asked.
            models.UniqueConstraint(
                Least("from_user", "to_user"),
                Greatest("from_user", "to_user"),
                name="friends_friendship_one_per_pair",
            ),
            models.CheckConstraint(
                condition=~models.Q(from_user=models.F("to_user")),
                name="friends_friendship_not_yourself",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.from_user} and {self.to_user}"
