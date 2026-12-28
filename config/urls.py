from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    # The site root has no page of its own: send people to their lists (login if signed out).
    path("", RedirectView.as_view(pattern_name="my_lists"), name="home"),
    path("admin/", admin.site.urls),
    path("", include("apps.accounts.urls")),
    path("", include("apps.lists.urls")),
    path("", include("apps.friends.urls")),
]
