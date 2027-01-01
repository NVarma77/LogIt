# How LogIt works

An overview of the parts and the rules behind them. The product plan is in the [main README](../README.md), and the
reasoning behind each choice is in [decisions/](decisions/).

LogIt is a Django monolith with server-rendered pages and Postgres 18. It's [live](https://logit-jmv1.onrender.com/) on
Render, with its database on Neon.

## Accounts
- Usernames are unique ignoring capitals but shown as typed. The database enforces it, not only the code.
- User IDs are UUIDs, so they don't give away how many people have signed up.
- A new email needs the current password, and a new password logs out every other device.
- A forgotten password is reset with an emailed link that works once, for an hour. Emails go through Brevo's web API,
  and the pages are hidden on a live site without a key for it.
- Deleting an account removes its lists and everything on them. Topics and items stay for other people.

## Lists, topics, and items
- Five fixed categories. People create topics inside them, and have one list per topic.
- Items are shared: two people who log the same restaurant point at one row. They're matched in code, because things with
  the same name can be different ("Dune" 1984 and 2021).
- An entry is a rating from 1 to 5, a date, and an optional review. The top 3 is worked out when the page opens, not stored.
- The to-try queue is its own table. Logging something takes it off the queue.
- Renaming an entry or a list moves it to another item or topic, so nobody else's changes.

## Who can see what
- A list is private, friends only, or public, and starts as private.
- Every page asks the same method, `List.objects.visible_to(user)`.
- A list you can't see returns 404, so you can't tell that it exists.
- Friendship needs a yes from both people. Each pair has one row.

## Topic suggestions
- A new topic is compared with existing ones by spelling (`pg_trgm`, similarity of at least 0.3), so "Did you mean" can
  offer one that's already there. Topics without a public list are never suggested.
- Every search and its outcome is stored in `TopicSearch`.
- 80 fixed test cases run with the tests, and fail if the scores drop:

| Measure | Score |
|---|---|
| Right topic first | 75.0% |
| Right topic in the first 3 | 76.7% |
| Typos and variants | 100% |
| Synonyms | 47.4% |
| Abbreviations | 33.3% |
| Suggested something when it should be new (lower is better) | 40.0% |

Spelling can't match meaning, such as "cafes" and "Coffee Shops". That's what embeddings are for (Phase 2).

## Pages
- One hand-written stylesheet, dark only, with no build step. Its rules are at the top of `app.css`.
- Two small scripts: a spinner on the button you pressed, and today's date on your device. Everything works without them.
- Animations are CSS only, and off for people who ask their device for less motion.
- The pictures on the front page are free to use in the United States, and credited on `/credits/`.

## Checks and deploys
- GitHub Actions runs ruff, mypy (strict), a check for missing migrations, and the tests on every push. Render deploys
  `main` once they pass.
- Settings come from environment variables. Logs are JSON, with an ID for each request.

## Good to know before changing something
- Adding an `auto_now_add` column gives every existing row the time of the migration, even if the column can be empty.
- `Form(request.POST or None)` never saves a form that was sent empty. Compare `request.method` instead.
- Password fields need `strip=False`, or a space at the end is lost at sign-up and logging in fails.
- Enter presses a form's first button, so that one has to be safe.
- Safari and Chrome put a half-filled form back at different moments. Try both after changing `today.js`.

## Changes

| Date | What changed | Decisions |
|---|---|---|
| 2026-12-31 | Reset a forgotten password by email | [021](decisions/021-password-resets.md) |
| 2026-12-31 | Clearer words and less movement |  |
| 2026-12-31 | The same look on every page | [020](decisions/020-one-look-everywhere.md) |
| 2026-12-31 | Log in, Sign up, and My lists in the front page's style | [019](decisions/019-apple-style-landing-page.md) |
| 2026-12-31 | A new landing page: few words, big pictures, movement | [019](decisions/019-apple-style-landing-page.md) |
| 2026-12-30 | A calmer look: color as a label, tidy pictures | [018](decisions/018-color-as-a-label.md) |
| 2026-12-29 | Real pictures on the front page, hard type, full-strength color | [017](decisions/017-real-pictures.md) |
| 2026-12-28 | A landing page for visitors |  |
| 2026-12-28 | A new look: a color, drawing, and cover per category | [016](decisions/016-category-covers.md) |
| 2026-12-28 | Lists only friends can see | [015](decisions/015-friends-only-lists.md) |
| 2026-12-28 | Profiles, finding people, friend requests | [014](decisions/014-friends.md) |
| 2026-12-26 | Fix the name of an entry or a list; the date box uses your own date | [012](decisions/012-fixing-names.md), [013](decisions/013-date-box-javascript.md) |
| 2026-12-26 | Account page: details, password, delete account | [011](decisions/011-account-page.md) |
| 2026-12-25 | To-try queue on each list, `created_at` on entries and topics | [010](decisions/010-to-try-queue.md) |
| 2026-12-24 | Dark UI, star picker, top-3 podium, animations | [009](decisions/009-dark-ui.md) |
| 2026-12-24 | Offline eval for topic suggestions, trigram baseline | [008](decisions/008-suggestion-eval.md) |
| 2026-12-07 | Production image, deploy to Render + Neon, root redirect | [007](decisions/007-deploy-render.md) |
| 2026-11-21 | Trigram topic suggestions and the search log | [006](decisions/006-trigram-suggestions.md) |
| 2026-11-21 | Items and entries (rate, review, date); edit and delete lists | [005](decisions/005-shared-items.md) |
| 2026-11-21 | Categories, topics, private-by-default lists | [003](decisions/003-topics.md), [004](decisions/004-list-visibility.md) |
| 2026-11-19 | Sign-up, log in / out, "me" page | [002 update](decisions/002-custom-user-model.md) |
| 2026-11-19 | Project skeleton, custom User, CI, Docker, logging | [001](decisions/001-stack.md), [002](decisions/002-custom-user-model.md) |
