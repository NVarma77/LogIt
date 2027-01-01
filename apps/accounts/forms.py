from django import forms
from django.contrib.auth.forms import AuthenticationForm

from apps.accounts.models import User


class SignupForm(forms.Form):
    """Only collects input; the rules live in services.register_user."""

    # The autocomplete names let password managers fill these in and suggest a password.
    username = forms.CharField(
        max_length=30, widget=forms.TextInput(attrs={"autocomplete": "username"})
    )
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    # strip=False: the login form keeps spaces at the ends of a password, so this has to as well.
    password = forms.CharField(
        strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"})
    )


class LoginForm(AuthenticationForm):
    # Django's own message says usernames may be case-sensitive. Here they aren't. It can't say
    # which of the two is wrong, or strangers could find out who has an account.
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "That username and password don't match. Check both and try again.",
    }


class AccountForm(forms.ModelForm):  # type: ignore[type-arg]
    current_password = forms.CharField(
        required=False,
        strip=False,
        help_text="Only needed to change your email.",
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    class Meta:
        model = User
        fields = ["display_name", "email"]
        help_texts = {"display_name": "Shown next to your username on your lists."}

    def clean(self) -> None:
        super().clean()
        # Password resets will go to this address, so whoever controls it controls the account.
        password = self.cleaned_data.get("current_password", "")
        if "email" in self.changed_data and not self.instance.check_password(password):
            self.add_error("current_password", "Enter your current password to change your email.")


class DeleteAccountForm(forms.Form):
    current_password = forms.CharField(
        strip=False,
        label="Type your password to confirm",
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
