from django.db.models import Q, QuerySet
from django.utils import timezone

from apps.accounts.models import User
from apps.friends.models import Friendship


def friends_of(user: User) -> QuerySet[User]:
    """Everyone this user is friends with. A request that's still waiting doesn't count."""
    accepted = Friendship.objects.exclude(accepted_at=None)
    they_accepted = accepted.filter(from_user=user).values("to_user")
    user_accepted = accepted.filter(to_user=user).values("from_user")
    # Two lookups joined, because one "or" took 19 times as long with 100,000 people (ADR 014).
    return User.objects.filter(pk__in=they_accepted.union(user_accepted))


def between(a: User, b: User) -> QuerySet[Friendship]:
    """The one row for these two people, whoever asked. Empty if there's nothing between them."""
    return Friendship.objects.filter(Q(from_user=a, to_user=b) | Q(from_user=b, to_user=a))


def add_friend(me: User, person: User) -> bool:
    """Ask someone to be friends or, if they already asked you, say yes. True if you're friends now.

    There's no "is there already a request?" check first, because the answer could change right
    after it. The database allows one row per pair, so asking twice adds nothing.
    """
    request = Friendship(from_user=me, to_user=person)
    Friendship.objects.bulk_create([request], ignore_conflicts=True)
    # Only their request to you. Your own is theirs to accept.
    theirs = Friendship.objects.filter(from_user=person, to_user=me, accepted_at=None)
    theirs.update(accepted_at=timezone.now())
    return friends_of(me).contains(person)


def remove_friend(me: User, person: User) -> None:
    """Unfriend, say no, or take back your own request: each one deletes the row."""
    between(me, person).delete()
