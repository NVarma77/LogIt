# 021: Password resets by email

Status: Accepted (2026-12-31).

## Context
Anyone who forgot their password was locked out for good. Resets need LogIt's first emails, and Render's free plan
blocks the ports that email normally uses (25, 465, and 587).

## Options
1. A paid Render plan, and Django's normal way of sending email.
2. An email service's web API, through its own package or django-anymail.
3. The same API, called directly.

## Choice
Option 3, with Brevo. The sending code is one small file, `apps/core/email.py`.
- **The links are Django's own.** They're signed, work once, and nothing about them is stored. They last an hour
  instead of Django's three days.
- **The page never says whether an address has an account.**
- **One email per account every 5 minutes,** so nobody can flood someone's inbox.
- **The link's token is left out of LogIt's request logs,** because it's as good as a password.
- **Without a Brevo key,** a live site hides the link and the page. Local development prints emails in the terminal.

## Why
- **Option 1** costs money every month for a few emails.
- **Option 2** adds a package to keep up to date, for one request.
- **Brevo** has a free plan (300 emails a day) and can send without a domain of our own.

## Known limits
- Without a domain, Brevo replaces a Gmail sender with an address of its own, and emails are likelier to land in spam.
- The page waits for Brevo, so it answers a little slower for an address that has an account.
- The 5-minute limit is kept in memory by each server process, so a restart forgets it.
- New accounts don't confirm their email. Someone who mistyped it can't reset their password.
- Brevo can start blocking servers it doesn't know after 30 days without a new one, and Render's addresses can change.
  If emails stop, look at Settings > Security > Authorized IPs in Brevo.
