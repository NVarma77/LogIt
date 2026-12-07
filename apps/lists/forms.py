from django import forms

from apps.catalog.models import Category
from apps.lists.models import Entry, List


class NewListForm(forms.Form):
    category = forms.ModelChoiceField(queryset=Category.objects.order_by("name"))
    topic = forms.CharField(max_length=100)
    is_public = forms.BooleanField(required=False, label="Public")


class EntryForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = Entry
        fields = ["rating", "review", "date"]


class AddEntryForm(EntryForm):
    item = forms.CharField(max_length=200)
    field_order = ["item", "rating", "review", "date"]


class ListSettingsForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = List
        fields = ["is_public"]
        labels = {"is_public": "Public"}
