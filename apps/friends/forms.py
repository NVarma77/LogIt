from django import forms


class FindForm(forms.Form):
    # Not called "username": browsers would offer to fill in the user's own.
    find = forms.CharField(label="Find someone by username")
