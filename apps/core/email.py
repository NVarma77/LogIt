"""Sends email through Brevo's web API, because Render's free plan blocks the usual email ports."""

import json
from collections.abc import Sequence
from email.utils import parseaddr
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail import EmailMessage
from django.core.mail.backends.base import BaseEmailBackend

URL = "https://api.brevo.com/v3/smtp/email"


class BrevoBackend(BaseEmailBackend):
    """Plain text only, which is all LogIt sends."""

    def send_messages(self, email_messages: Sequence[EmailMessage]) -> int:
        sent = 0
        for message in email_messages:
            name, address = parseaddr(message.from_email)
            body = {
                "sender": {"name": name or "LogIt", "email": address},
                "to": [{"email": to} for to in message.to],
                "subject": message.subject,
                "textContent": message.body,
            }
            headers = {"api-key": settings.BREVO_API_KEY, "Content-Type": "application/json"}
            request = Request(URL, data=json.dumps(body).encode(), headers=headers)
            try:
                # Anything but a 2xx answer raises an error.
                with urlopen(request, timeout=10):
                    sent += 1
            except OSError:
                if not self.fail_silently:
                    raise
        return sent
