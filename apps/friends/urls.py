from django.urls import path

from apps.friends import views

# "slug" lets through letters, numbers, and underscores, which is all a username can have.
urlpatterns = [
    path("friends/", views.friends, name="friends"),
    path("@<slug:username>/", views.profile, name="profile"),
    path("@<slug:username>/add/", views.add, name="add_friend"),
    path("@<slug:username>/remove/", views.remove, name="remove_friend"),
]
