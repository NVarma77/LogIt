from django import forms

from apps.catalog.models import Category
from apps.lists.models import Entry, List


class CategoryPicker(forms.RadioSelect):
    """Radio buttons, each with its category's drawing and color."""

    option_template_name = "lists/category_option.html"


class NewListForm(forms.Form):
    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by("name"), widget=CategoryPicker
    )
    topic = forms.CharField(max_length=100)
    visibility = forms.ChoiceField(
        choices=List.Visibility.choices,
        initial=List.Visibility.PRIVATE,
        label="Who can see it?",
        widget=forms.RadioSelect,
    )


class EntryForm(forms.ModelForm):  # type: ignore[type-arg]
    # Typed as text; services.save_entry finds or creates the shared item.
    item = forms.CharField(max_length=200, label="What was it?")
    field_order = ["item", "rating", "review", "date"]

    class Meta:
        model = Entry
        fields = ["rating", "review", "date"]
        widgets = {
            # app.css draws these radio buttons as stars.
            "rating": forms.RadioSelect(
                choices=[
                    (1, "1 star"),
                    (2, "2 stars"),
                    (3, "3 stars"),
                    (4, "4 stars"),
                    (5, "5 stars"),
                ]
            ),
            "date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }


class ToTryForm(forms.Form):
    # Not called "name": browsers would offer to fill in the user's own name.
    to_try = forms.CharField(max_length=200, label="What do you want to try?")


class ListSettingsForm(forms.ModelForm):  # type: ignore[type-arg]
    # Typed as text; services.save_list finds or creates the shared topic.
    topic = forms.CharField(max_length=100)
    field_order = ["topic", "visibility"]

    class Meta:
        model = List
        fields = ["visibility"]
        labels = {"visibility": "Who can see it?"}
        widgets = {"visibility": forms.RadioSelect}
