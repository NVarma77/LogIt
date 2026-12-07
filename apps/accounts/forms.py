from django import forms


class SignupForm(forms.Form):
    """Only collects input; the rules live in services.register_user."""

    username = forms.CharField(max_length=30)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
