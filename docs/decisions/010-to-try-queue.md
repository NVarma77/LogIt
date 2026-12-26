# 010: A to-try queue on each list, kept apart from entries

Status: Accepted (2026-12-25)

## Context
LogIt was only useful once you'd tried something. Neel wants a spot on each list for things to get to
later. An entry always has a rating (ADR 005), and the average and the podium rely on that.

## Options
1. A separate table: `ToTry(list, item, created_at)`.
2. Entries whose rating can be empty.
3. A status column on entries ("to try" or "logged").

## Choice
Option 1.
- **One rule, in `add_entry`:** logging an item takes it off that list's queue, in the same
  transaction. It doesn't matter whether you pressed "Rate it" or typed the name yourself.
- **"Rate it" is a link** to the log form that already existed, with the name filled in
  (`?item=Hades`).
- An item can't be queued twice (unique constraint), or queued when it's already logged (checked in
  `add_to_try`).
- **The queue is as public as its list.** It's only shown on the list page, which goes through
  `visible_to`. Only the owner gets buttons; for anyone else, adding and removing return 404.
- Newest first. Adding or removing brings you back to the queue, not to the top of the page.
- **Also new: `created_at` on entries and topics.** `Entry.date` is when something happened, and the
  user can change it; `created_at` is when it was logged. "Popular this week" or a year-end recap
  need that, and it can't be filled in later. Rows from before the column stay empty.

## Why
- **Separate table:** every entry still has a rating, so averages, the podium, and any later feed
  never have to skip blanks. Tradeoff: one more table, and one more query on the list page.
- **The rule sits in `add_entry`:** everything that logs an entry goes through it, so an import
  feature would follow the rule too.
- **A link instead of a second form:** nothing to keep in sync. Tradeoff: the item's name is in the
  address, so it ends up in the browser's history. LogIt's own request log leaves that part out.
- **Old rows stay empty:** nobody knows when they were logged, and a made-up time would quietly
  spoil every later count.

## Rejected
- **Empty ratings:** every query would need "where rating is not null", and forgetting it once gives
  a wrong average.
- **A status column:** the same problem, plus a review and a date that don't mean anything yet.

## Known limits
- "Never queued and logged at the same time" spans two tables, so a database constraint can't
  guarantee it. Using two tabs at the same moment could leave a row behind; the owner can remove it.
- Correcting the name after pressing "Rate it" logs a different item, so the old name stays in the
  queue until it's removed.

## At 100x scale
The unique index on `(list, item)` already finds a list's queue quickly. A very long queue would need
pages, just like the diary.
