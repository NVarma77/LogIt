# 015: Lists only friends can see: one column with three choices

Status: Accepted (2026-12-28)

## Context
A list was private or public, so showing one to friends meant showing it to everyone. Now that friends
exist (ADR 014), a list needs something in between.

## Options
1. One `visibility` column: private, friends only, or public.
2. Keep the yes/no column `is_public`, and add a second one for friends.
3. Pick which friends can see each list.

## Choice
Option 1, and around it:
- **"Who can see it?" replaces the "Public" checkbox.** New lists still start on private.
- **The rule stays in one place,** `List.objects.visible_to(user)` (ADR 004): public lists, your own, and
  friends-only lists of people you're friends with.
- **It's worked out on every visit,** never stored. Unfriending someone closes your friends-only lists to
  them right away, and theirs to you.
- **Topics on friends-only lists are never suggested,** just like private ones.
- **The migration copies the old setting:** public stays public, and everything else is private. Undoing it
  turns friends-only lists private.

## Why
- **One column:** three choices, three values. Two yes/no columns allow four combinations, and "public, but
  not for friends" makes no sense. One column also has room for groups later.
- **One rule for every page:** the list page and profiles needed no new checks, because both already asked
  `visible_to`. That's what ADR 004 was for.
- **Suggestions are shown to everyone,** so suggesting a friends-only topic would give it away.
- **A form without a choice is refused.** A page left open since before this change still sends the old
  checkbox, and guessing what it meant could publish something.
- **One simple migration,** at a price. Render keeps the old version answering until the new one is ready,
  and the old one still looks for the old column. In a rehearsal with both versions on one database, list
  pages and profiles failed for 0.7 seconds; logging in kept working. Render's free server is slower, so
  expect longer there. Avoiding it takes two deploys: add the new column first, and remove the old one once
  nothing reads it. That's the right way once people rely on the site.

## Rejected
- **A second yes/no column:** a smaller change with nothing to copy, but it can contradict itself.
- **Picking friends for each list:** more to build and easier to get wrong. Groups (later) fit that better.

## Known limits
- Friends-only means all your friends. A new friend can open every friends-only list you have, old ones too.
- If the new version doesn't start, the old one keeps running without its column, and list pages stay
  broken until that's fixed.

## At 100x scale
Measured with 100,000 people, 500,000 friendships, and 300,000 lists: checking and finding one friends-only
list takes 1.4 ms, and the lists on a profile 1.3 ms. A page with every list you can see would be a
different question, and needs its own measurements.
