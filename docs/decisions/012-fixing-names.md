# 012: Fixing a name moves your entry or list, and leaves the shared name alone

Status: Accepted (2026-12-26)

## Context
A typo in an entry's name meant deleting it and logging it again. A typo in a list's topic meant
deleting the whole list. But items and topics are shared (ADR 003 and 005): if you and a friend both
logged "Elden Rign", you both point at the same row.

## Options
1. Rename the shared item or topic.
2. Point your entry or list at the item or topic with the right name, creating it if there isn't one.
3. Give each entry and list its own name, next to the shared one.

## Choice
Option 2, and around it:
- **The edit pages have a name box,** filled in with the current name.
- **Fixing follows the rules for adding:** not a name that's already on the list, not a topic you
  already have a list for, and a fixed name comes off the to-try queue.
- **A new topic name gets the same "Did you mean" check as a new list,** but only with topics from the
  same category.
- **Only the capitals ("gta v" to "GTA V"):** here the shared name does change, but only while nobody
  else has it on a list. Otherwise the page says why it can't.
- **Enter on the "Did you mean" page checks the name again** instead of picking the first suggestion.

## Why
- **Moving instead of renaming:** it's your typo, so nobody else's list should change when you fix it.
  Tradeoff: a misspelled name that nobody uses anymore stays in the database.
- **The same check for topics:** without it, fixing a name would be a way around "Did you mean", and
  topics would split into near-duplicates again.
- **Same category only:** a list's items live in its category (ADR 005), so a list of books moved to a
  movie topic would still be full of books.
- **Capitals are the exception** because names match ignoring capitals. "gta v" and "GTA V" are the same
  row, so there's no other row to move to. Without this, the page would say "Saved." and change nothing.
- **Enter:** browsers press a form's first button when you press Enter, and that was a suggestion.
  Someone who retyped the name got a topic they hadn't picked. Now a hidden "Check again" button comes
  first.
- **One function saves both new and edited entries** (`save_entry`; `save_list` for lists), so the two
  can't end up with different rules.

## Rejected
- **Renaming the shared row:** one person could change what's on everybody's lists.
- **A name of its own for each entry:** two names to keep in step, and anything shared, like an average
  across people, would have to know which one counts.
- **Moving a list to another category:** every item on it would need a new row there. It's rare, and
  making a new list works.

## Known limits
- The message about capitals gives away that someone else has that name, even on a private list. It
  doesn't say who. Typing "gta v" and seeing "GTA V" appear already gave that away.
- Names nobody uses stay in the database. They aren't shown or suggested anywhere.
- ADR 005 expects items that share a name one day ("Dune" 1984 and 2021). Editing finds items by name, so
  by then, an edit that leaves the name alone has to keep the item it had.

## At 100x scale
"Does anyone else use this name?" is two small queries, one for entries and one for to-try items: 2 ms
with 100,000 entries and 40,000 to-try items (measured). Asking both at once with an "or" took 73 ms.
Postgres's own report (`EXPLAIN ANALYZE`) says why: it paired every entry with every to-try item on each
list, two million pairs, and threw them all away. Cleaning up unused names could become a nightly job.
