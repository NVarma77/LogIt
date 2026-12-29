from django.contrib import admin
from django.urls import include, path

from apps.core.views import credits, home

urlpatterns = [
    path("", home, name="home"),
    path("credits/", credits, name="credits"),
    path("admin/", admin.site.urls),
    path("", include("apps.accounts.urls")),
    path("", include("apps.lists.urls")),
    path("", include("apps.friends.urls")),
]
