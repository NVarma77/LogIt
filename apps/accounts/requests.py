from django.http import HttpRequest

from apps.accounts.models import User


class AuthenticatedRequest(HttpRequest):
    """Type for @login_required views: request.user is always a real User there."""

    user: User
