# 011: An account page, and what deleting an account removes

Status: Accepted (2026-12-26)

## Context
People could sign up and log in, but not change anything afterwards, and not leave. The user table had
a display name that nothing set or showed. Friends and password resets come next and build on this.

## Options for deleting
1. Delete the user and their lists right away.
2. Mark the account as deleted, and remove it for good after a while (say 30 days).
3. Only switch the account off, and keep the data.

## Choice
Option 1, and around it:
- **Three small pages with one form each:** `/me/` (display name and email), `/me/password/`, and
  `/me/delete/`.
- **Three things need your current password:** a new email, a new password, and deleting your account.
  Changing your display name doesn't.
- **Deleting removes** the user, their lists, and every entry and to-try item on them. Topics and items
  stay, because other people's lists may use them, but a topic forgets who created it.
- **A new password logs out your other devices,** not the one you're on.
- **The display name sits next to the username,** never instead of it: "by Neel @NeelV".
- Logging in and signing up now land on My lists, not on the account page.

## Why
- **Deleting right away:** it does what the button says, with the least code. Tradeoff: there's no undo,
  so the page says so and asks for the password.
- **Password for a new email:** password resets will go to that address, so whoever changes it can take
  over the account. This stops someone who finds a logged-in laptop.
- **Django's own page for changing the password:** it checks the old one, applies the password rules,
  and logs out other devices. That works because each session keeps a fingerprint of the password hash;
  after a change, the other sessions no longer match.
- **Both names:** display names aren't unique, so on its own one could be used to pose as someone else.

## Rejected
- **Waiting 30 days:** needs a scheduled job, and every query would have to leave out accounts that are
  waiting to be deleted.
- **Only switching it off:** someone who presses "Delete my account" expects their data to be gone.
- **Changing usernames:** they'll be part of profile addresses, so a change would break links.

## Known limits
- A new email isn't checked by sending a message to it, so a typo goes unnoticed. That comes with
  password resets.
- Topics and items that nobody else uses stay too. Their names aren't connected to anyone.
- Wrong passwords aren't limited, here or on the login page. Rate limiting is already planned.

## At 100x scale
Deleting stays cheap: 12 queries for 3 lists, with 3 entries or with 3,000 (measured), because entries
are deleted in bulk. A mistake would cost people more, though, so offering a download first and a
waiting period would start to be worth it.
