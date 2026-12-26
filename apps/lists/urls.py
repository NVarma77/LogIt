from django.urls import path

from apps.lists import views

urlpatterns = [
    path("lists/", views.my_lists, name="my_lists"),
    path("lists/new/", views.new_list, name="new_list"),
    path("lists/<int:pk>/", views.list_detail, name="list_detail"),
    path("lists/<int:pk>/edit/", views.edit_list, name="edit_list"),
    path("lists/<int:pk>/delete/", views.delete_list, name="delete_list"),
    path("lists/<int:pk>/entries/new/", views.new_entry, name="new_entry"),
    path("entries/<int:pk>/edit/", views.edit_entry, name="edit_entry"),
    path("entries/<int:pk>/delete/", views.delete_entry, name="delete_entry"),
    path("lists/<int:pk>/to-try/new/", views.new_to_try, name="new_to_try"),
    path("to-try/<int:pk>/delete/", views.delete_to_try, name="delete_to_try"),
]
