# 004: List visibility — private by default, decided in one place, 404 when hidden

Status: Accepted (2026-11-21)

## Context
Lists can be public or private. Every page that shows a list (and later, entries, search, feeds)
must apply the same rule, and a single forgotten check would leak someone's private list.

## Options
1. A queryset method, `List.objects.visible_to(user)`, that every list page goes through.
2. A default manager that hides private lists automatically.
3. Per-view permission checks (`if list.owner != request.user and not list.is_public`).

## Choice
Option 1. `visible_to(user)` returns public lists plus the user's own; logged-out visitors get only
public lists. `is_public` defaults to `False`. Lists you can't see return 404, not 403. One list
per (owner, topic), enforced by a unique constraint.

## Why
- **Queryset method over a default manager:** visibility depends on *who is asking*, which a
  default manager can't know. A filtering default manager would also hide rows from the admin and
  from related lookups. Tradeoff: a developer can still write `List.objects.get(pk=...)` and skip the
  check; the tests that break the check on purpose are the guard.
- **Over per-view checks:** one rule in one place, tested once, instead of a copy in every view.
- **Private by default:** forgetting to tick a box should never publish something.
- **404 not 403:** a 403 confirms the list exists; a 404 reveals nothing.
- **One list per topic per user:** matches the README ("a user's collection under one topic") and
  needs no list title. Tradeoff: no "Coffee — NYC" and "Coffee — Tokyo" lists; a later migration can
  relax the constraint and add a title.
- **Sequential list ids in URLs:** unlike users, guessing list ids only finds public lists, which
  are public anyway, so a UUID wasn't worth it here.

## Rejected
- **Default manager:** see above.
- **Per-view checks:** easy to forget in one view.
- **Row-level security in Postgres:** strongest guarantee, but Django connects as one database
  user, so policies would need a per-request setting; too much machinery for this stage.

## At 100x scale
The `(owner, topic)` unique index already serves "my lists". Public browsing by topic (Phase 3) will
want an index on `(topic, is_public)`. If visibility gains more states (followers-only, shared
links), `visible_to` stays the single place to change.

## Update (Slice 12): a third choice
Lists can also be friends-only. `is_public` became `visibility`, and `visible_to` was indeed the only rule
that had to change (ADR 015).
