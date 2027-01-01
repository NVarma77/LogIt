# What I've covered

A record of everything built in LogIt so far: what each slice did, the decisions behind it, and
the concepts it touched. The product plan is the [main README](../README.md); full reasoning is
in [decisions/](decisions/); the step-by-step record (including mistakes) is [ai-log.md](ai-log.md).

Status (2026-12-30): Phase 1 done and [live](https://logit-jmv1.onrender.com/). The to-try queue, the account
page, fixing names, friends, friends-only lists, a new look, and a landing page are built. The last of the basics, password
resets, is on hold for now. Phase 2 has its eval and trigram baseline, and waits until the basics are done.

## Slices at a glance

| Slice | Date | What it added | Decisions |
|---|---|---|---|
| 0 | 2026-11-19 | Project skeleton, custom User, CI, Docker, logging | [001](decisions/001-stack.md), [002](decisions/002-custom-user-model.md) |
| 1 | 2026-11-19 | Sign-up, log in / out, "me" page | [002 update](decisions/002-custom-user-model.md) |
| 2 | 2026-11-21 | Categories, topics, private-by-default lists | [003](decisions/003-topics.md), [004](decisions/004-list-visibility.md) |
| 3 | 2026-11-21 | Items and entries (rate, review, date); edit and delete lists | [005](decisions/005-shared-items.md) |
| 4 | 2026-11-21 | Trigram topic suggestions and the search log | [006](decisions/006-trigram-suggestions.md) |
| 5 | 2026-12-07 | Production image, deploy to Render + Neon, root redirect | [007](decisions/007-deploy-render.md) |
| 6 | 2026-12-24 | Offline eval for topic suggestions, trigram baseline | [008](decisions/008-suggestion-eval.md) |
| 7 | 2026-12-24 | Dark UI, star picker, top-3 podium, animations | [009](decisions/009-dark-ui.md) |
| 8 | 2026-12-25 | To-try queue on each list, `created_at` on entries and topics | [010](decisions/010-to-try-queue.md) |
| 9 | 2026-12-26 | Account page: details, password, delete account | [011](decisions/011-account-page.md) |
| 10 | 2026-12-26 | Fix the name of an entry or a list; the date box uses your own date | [012](decisions/012-fixing-names.md), [013](decisions/013-date-box-javascript.md) |
| 11 | 2026-12-28 | Profiles, finding people, friend requests | [014](decisions/014-friends.md) |
| 12 | 2026-12-28 | Lists only friends can see | [015](decisions/015-friends-only-lists.md) |
| 13 | 2026-12-28 | A new look: a color, drawing, and cover per category | [016](decisions/016-category-covers.md) |
| 14 | 2026-12-28 | A landing page for visitors | |
| 15 | 2026-12-29 | Real pictures on the front page, hard type, full-strength color | [017](decisions/017-real-pictures.md) |
| 16 | 2026-12-30 | A calmer look: color as a label, tidy pictures | [018](decisions/018-color-as-a-label.md) |
| 17 | 2026-12-31 | A landing page after Apple's: few words, big pictures, movement | [019](decisions/019-apple-style-landing-page.md) |
| 18 | 2026-12-31 | Log in, Sign up, and My lists in the front page's style | [019](decisions/019-apple-style-landing-page.md) |
| 19 | 2026-12-31 | The same look on every page | [020](decisions/020-one-look-everywhere.md) |
| 20 | 2026-12-31 | Fewer signs of a generated page, and clearer words | |

Tests: 175, all passing. CI runs ruff, ruff format, mypy (strict), `makemigrations --check`, pytest.

## Slice 0: foundations
- **Stack:** Django monolith, server-rendered templates, Postgres 18 from day one (search runs on
  Postgres extensions, so dev must match prod). Chosen over FastAPI + React and Next.js to spend
  time on search, not plumbing.
- **Custom User from the first migration:** UUID ids (no user-count leak), usernames unique
  ignoring case but stored as typed, reserved names, ASCII-only. Emails are always lowercase,
  enforced by a DB check constraint and in one hook (`UserManager.normalize_email`).
- **Rules in the database, not only Python:** functional unique index on `lower(username)`, so
  bulk writes and races can't break the rule.
- **Config from env vars only:** a missing secret key fails at startup.
- **JSON logs with request IDs** (`X-Request-ID`), with upstream IDs validated to block log injection.
- **Tooling:** Docker Compose, GitHub Actions, ruff, mypy strict.

## Slice 1: authentication
- Django's built-in login and logout views plus a sign-up form that calls the `register_user` service.
- Case-insensitive login ("neelv" logs into "NeelV"). Tradeoff: that query can't use the lowercase index.

## Slice 2: categories, topics, lists
- 5 fixed categories seeded by a data migration (reversible).
- **Topics:** one category each, unique per category ignoring case, outlive their creator
  (`SET_NULL`); `PROTECT` stops deleting anything in use.
- **Visibility in one place:** `List.objects.visible_to(user)`. Private by default; hidden lists
  return 404, not 403, so their existence isn't revealed.
- One list per topic per user.

## Slice 3: items and entries
- **Shared items** (two people logging one restaurant point at one row), deduplicated in code, not
  by a DB constraint, because same-name things can be different ("Dune" 1984 vs 2021).
- Entries: whole-star rating 1-5 (DB check constraint), optional review, date defaults to today.
- Owner-only edit and delete; deletes are POST-only; other users get 404.
- Edit list (public/private only) and delete list.

## Slice 4: topic suggestions (trigram)
- `suggest_topics(query, category)`: `pg_trgm` similarity >= 0.3, own category first, and only
  topics with a public list (privacy rule).
- Two-step "Did you mean" form; only a suggested topic can be picked (blocks tampered ids).
- Every decision logged in `TopicSearch` (query, suggestions, outcome), which gives the topic
  reuse rate metric.

## Slice 5: deploy
- Multi-stage Dockerfile (`dev` for Compose, `prod` with gunicorn, non-root, `collectstatic`).
- Render free web service from `render.yaml`, deploying only after CI passes; Neon free Postgres
  (Render's free DB is deleted after 30 days).
- WhiteNoise for static files; HTTPS-only cookies in production.
- Fixed the start command with `bin/render-start.sh` after Render mangled an inline `sh -c`.
- The site root redirects to your lists (logged-out visitors go to login).

## Slice 6: suggestion eval
- 80 fixed cases over 30 seeded topics: typos, variants, synonyms, abbreviations, and "should be new".
- Runs as a pytest test (empty DB, so reproducible) and fails if scores drop below the baseline.
- **Trigram baseline:** top-1 75.0%, top-3 76.7%; typos and variants 100%, synonyms 47.4%,
  abbreviations 33.3%; false suggestions on "new" cases 40.0%.
- Takeaway: trigrams handle spelling but not meaning. Embeddings should fix synonyms without
  raising false suggestions.

## Slice 7: dark UI and animations
- One hand-written stylesheet: dark only, one coral accent, no build step, no JavaScript.
- Rating stars and category pills are ordinary radio buttons with a new look, so keyboards and
  screen readers still work.
- New-list and log forms sit on the pages they belong to; the old form pages still handle errors
  and "Did you mean".
- List page shows the count, the average, and a top-3 podium (from 3 entries up; newer wins a tie).
  Nothing about the podium is stored.
- Every change says what happened ("Logged Dune."), using Django's built-in messages.
- Animations are CSS only: buttons press in, stars bounce, new things pop in, errors shake. A new
  top-3 entry rises up the page and knocks the ones it beat down a place. Nothing moves for people
  who have asked their device for less motion.

## Slice 8: to-try queue
- Each list has a "To try" section for things to get to later. "Rate it" opens the log form with the
  name filled in.
- Logging something takes it off that list's queue, however it was logged. That rule lives in one
  place, `add_entry`, in the same transaction.
- A separate table, so every entry still has a rating and averages never have to skip blanks.
- The queue is as public as its list; only the owner can add or remove.
- `created_at` on entries and topics, for later "this week" counts. Older rows stay empty.

## Slice 9: account page
- Change your display name, email, and password, or delete your account. No new tables.
- A new email needs your current password, because password resets will go to that address.
- Changing your password logs out your other devices.
- Deleting removes your lists and everything on them. Topics and items stay for other people.
- Lists show the display name next to the username, never instead of it.
- Logging in now lands on My lists.

## Slice 10: fixing names, and the right date
- The edit pages have a name box, so a typo no longer means deleting and starting over. No new tables.
- Items and topics are shared, so a new name moves your entry or list to another one. Nobody else's
  changes.
- A new topic name gets the same "Did you mean" check as a new list, within the same category.
- Fixing only the capitals changes the shared name, but only while nobody else has it on a list.
- The date box starts on your device's date instead of the server's (UTC). LogIt's first JavaScript,
  eight lines, and everything still works without it.
- Fixed an old bug: pressing Enter on "Did you mean" picked the first suggestion.

## Slice 11: profiles and friends
- Everyone has a profile at `/@username/` with their name and public lists, never their email.
- The Friends page finds someone by their whole username, answers requests, and removes friends.
- Both people have to agree. One new table, with one row per pair: a request first, a friendship once
  it's accepted.
- Two actions do everything. Add asks, or says yes if they already asked. Remove unfriends, says no, or
  takes a request back.
- Two people pressing at the same moment can't break it: the database allows one row per pair.
- Friends don't see anything extra yet. That's the next slice.

## Slice 12: friends-only lists
- "Who can see it?" replaces the Public checkbox: private, friends only, or public. New lists start on
  private.
- Only `visible_to` had to learn the new rule. The list page and profiles already asked it.
- It's worked out on every visit, so unfriending someone closes your friends-only lists right away.
- Topics on friends-only lists are never suggested to anyone.
- One migration copies the old setting into the new column, and works backwards too.

## Slice 13: a new look
- Every category has a color and a drawing. Every list has a cover with both: small on My lists, big on its own
  page. Color never means anything else.
- One system instead of loose styles: spaces in steps of 4px, six text sizes, one corner size.
- My lists opens with your lists, and logging sits behind a button. The forms are open when there's nothing else
  to show yet.
- Opening a list, its cover grows into the top of the page. The browser does that by itself, without JavaScript.
- A new top-3 entry still rises onto the podium, without the bounce. Nothing shakes or moves under the pointer.
- "Add friend" sits next to the owner's name on their lists. "Log out" moved to the account page.
- New: a spinner on the button you pressed, a "Nothing here" page, a tab icon, and a picture for shared links.

## Slice 14: landing page
- The site root shows visitors what LogIt is. Signed-in people still go straight to their lists.
- The example lists are made up, but use the same covers, podium, and diary as real ones, so the page changes
  along with the app.
- No new tables, no JavaScript, and nothing read from the database for signed-out visitors.

## Slice 15: real pictures and hard type
- A list's page opens with a full-width band of its category's color, with the top 3 standing on it.
- The front page shows real posters, covers, and photos, all free to use and credited on `/credits/`.
- Items show a grey tile with their name until pictures can be looked up.
- The diary is split into months, and bars show how many of each rating a list has.
- New pages for crashes and expired forms, and a footer.
- No new tables, and no new JavaScript.

## Slice 16: a calmer look
- Color is a thin line, a label, or stars. Only a list's own page has a big area of it.
- The grey tiles are gone. A list's card is its name and top 3, and the podium is big numbers and names.
- The front page has 13 pictures instead of 25, in rows that line up.
- "Log something" opens its own page. An empty list still shows the form.

## Slice 17: a landing page after Apple's
- "Rate anything." and five pictures, one per category, fill the first screen. Four big tiles follow.
- About 70 words instead of 220, in the font each person's device already uses.
- Sections move with the scrolling or answer the mouse. CSS only, and off for people who want less motion.

## Slice 18: Log in, Sign up, and My lists
- Log in and Sign up: a picture on one half, the form on the other, and a link from each to the other.
- My lists: a big tile for each list, with its top 3 on steps. Only the 1st step has the category's color.
- Sign-up fields say what they're for, so password managers can fill them in and suggest a password.

## Slice 19: the same look on every page
- A list's page is its tile from My lists, grown to the whole window, with the diary and to-try tiles below.
- The colored band and the Archivo font are gone. 1st place has the color.
- Friends, profiles, the account page, and every form use the same rules. One stylesheet, one set of them.

## Slice 20: fewer signs of a generated page
- No more fading up when a page opens. The top 3 rising onto its steps is the one big movement.
- Sentences instead of facts split by dots ("7 logged in Movies, public"), and links without arrows.
- The front page's button says "Sign up", like the page it opens.
- A wrong login says what to do, and no longer says that capitals in a username matter.

## Concepts to be able to explain
- Why a custom User model has to come before the first migration.
- App rules vs database constraints, and why both (friendly errors vs guarantees).
- UUID vs sequential ids: when guessing ids matters (users) and when it doesn't (lists).
- 404 vs 403 for private resources.
- One visibility method vs per-view checks vs a default manager vs Postgres row-level security.
- Shared vs per-list items, and why dedupe is in code for items but in the DB for topics.
- Trigram similarity: what it catches (typos) and misses (synonyms).
- Offline eval: top-k accuracy, false-suggestion rate, per-kind breakdown, pinned baseline.
- Deliberate breaks: breaking code on purpose to prove a test catches it.
- Restyling real radio buttons instead of building a custom control, and what `:has()` does.
- Contrast ratios: 4.5:1 for text, 3:1 for form controls.
- Redirecting after a form is sent, and handing the next page a one-time note through the session.
- Hashed static file names: why a file can be cached for years and still update right away.
- Working something out on read (top 3) vs storing it: never stale, but costs a little per page.
- A rule that spans two tables (queued or logged, never both): code can check it, a constraint can't.
- Adding a column to a live app: old rows stay empty, and the old version can keep saving entries
  while the new one starts.
- Why a new email needs the password again: the email is where password resets go.
- How a new password logs out other devices: each session keeps a fingerprint of the password hash.
- Deleting for real vs marking as deleted, and what other people still need afterwards.
- Pointing at another shared row vs renaming it: who else would see the change?
- Time zones: the server knows UTC, but only your device knows what day it is for you.
- A script that improves a page which also works without it.
- What Enter does in a form: it presses the first button.
- One query with an "or" across two tables vs two simple ones, and measuring which is faster.
- Race conditions: "look, then save" breaks when the answer changes in between, and a database rule
  settles it.
- One row per pair vs two rows, and friends (both agree) vs follows (one-way).
- One column with three choices vs two yes/no columns that can contradict each other.
- Replacing a column on a live site: for a moment the old code meets the new table. One deploy with a short
  hiccup, or two deploys without one.
- Colors as lightness, strength, and hue: change only the hue, and text stays just as easy to read.
- CSS variables keep the value from where they were set, so colors built from another variable have to be worked
  out again wherever that one changes.
- Animating from one page to the next: the browser matches two elements because they share a name.
- What a design system is for: fewer choices (sizes, spaces, corners), so pages match without trying.
- Twelve-factor config, structured logging, request IDs, log injection.
- Multi-stage Docker builds, deploy-after-CI, free-plan tradeoffs (sleeping services, limits).

## Mistakes worth remembering (details in the AI log)
- Subscripted Django generics (`ModelForm[Entry]`) crash at runtime without `django-stubs-ext`.
- Field validators run before `Model.clean()`, so normalizing input in `clean()` comes too late.
- `Form(request.POST or None)` never saves a form submitted empty (an unticked only checkbox).
- Manifest static storage crashes pages when `collectstatic` hasn't run (every test run).
- A deliberate break that crashes proves nothing; it has to fail for the right reason.
- A test that some words are missing proves nothing once those words are gone for everyone.
- Passing tests don't mean the page looks right: every layout bug in Slice 7 was found by looking.
- Django's text fields trim spaces off the ends. Right for names, wrong for passwords: sign-up trimmed
  them and login didn't, so someone with such a password could never log in.
- Adding an `auto_now_add` column gives every old row the time of the migration, even if the column
  can be empty. Tests start with an empty database, so only trying it on real data showed it.
- Working in Chrome doesn't mean working in Safari: they put a half-filled form back at different
  moments, so one of them could have lost the date you picked.
- "Saved." can hide a bug: the page said it after ignoring what was typed. Trying things nobody planned
  for (retype, then Enter) found it.
- "Nothing scrolls sideways" doesn't mean it looks right: on a phone, two buttons squeezed a name into a
  column a few letters wide.
- A test that calls an address directly won't notice a button that goes to the wrong one.
- An effect that looks right once can still be wrong one time in six. Recording many page changes found a white
  flash that single screenshots missed.

## Next
- Finish the basics first: password resets are the last one, on hold until Neel wants them (see the
  [roadmap](../README.md#roadmap)).
- Later: Phase 2, pgvector plus an embedding model, scored by the same eval (needs a go-ahead first).
- Later: a groups feature with per-group roles (that's where RBAC belongs).
