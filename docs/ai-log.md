# AI log

What Claude did, what Neel reviewed or rewrote, and what Claude got wrong. Newest first.

## 2026-12-31 — Slice 20: fewer signs of a generated page

**Neel decided**
- Use existing tools for development instead of writing our own. Said yes to installing two plugins, Anthropic's
  frontend-design and Microsoft's Playwright, and to the five changes that came out of the first one.

**Claude did, and why**
- Compared LogIt with frontend-design's list of things that make pages look generated, and changed five.
- Used Playwright to open LogIt in Firefox and in WebKit, Safari's engine, for the first time.

**Verified (real results)**
- 175 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker). Two tests checked the old words,
  so they were updated.
- Before these changes: 12 pages at computer and phone size in both engines, plus signing up, making a list, and logging
  three things. All fine. After them: the same again in both.
- **Not checked:** a real phone.

**Not reviewed yet**
- Neel hasn't read the code.

## 2026-12-31 — Slice 19: the same look on every page

**Neel decided**
- The rest of the site should match the new pages.

**Claude did, and why**
- Rewrote most of the stylesheet into one set of rules instead of keeping two. ADR 020.
- Kept the top 3 rising onto its steps, and a list's tile growing into its page.

**Verified (real results)**
- 175 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- In Chrome, every page at 375 and 1440 px, and the main ones at 320, 768, and 1920: no sideways scrolling, and
  every button and text box is at least 44px tall. Also very long names, one entry, and none.
- Contrast measured on 30 page views: fine.
- Looked at frames of both animations.
- **Not checked:** a real phone, Firefox, Safari.

**Not reviewed yet**
- Neel hasn't read the code.

## 2026-12-31 — Slice 18: Log in, Sign up, and My lists

**Neel decided**
- Liked the new front page, and asked for Log in, Sign up, and My lists to feel as good.
- Was sent pictures of all three, and said yes to committing them.

**Claude did, and why**
- Half picture, half form for Log in and Sign up, with pictures already on the front page.
- Each list's top 3 stands on steps, like on its own page. One color per tile, to keep slice 16's calm.
- Empty lists show faint steps, so the tile doesn't look broken.

**Verified (real results)**
- 175 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker). Two tests checked the exact
  HTML of a card and the page, so they were updated.
- In Chrome, at 320 to 1920 px: no sideways scrolling. Also tried wrong passwords, a reserved username, very long
  names, one entry, and none.
- Contrast measured on 30 page views: fine.
- **Not checked:** a real phone, Firefox, Safari, and the mouse effect on the tiles.

**Not reviewed yet**
- Neel hasn't read the code.

## 2026-12-31 — Slice 17: a landing page after Apple's

**Neel decided**
- The font seemed AI generated, there was too much text, and it was too much about movies. Use the whole
  computer screen, take after Apple, and make the sections move a little.
- Saw pictures of the new page, had the preview to try, and said yes to going live.

**Claude did, and why**
- Looked at Apple's front page first: one headline, one line, one big picture per section. ADR 019.
- Used each device's own font. Apple's can't be served from other sites.
- One picture per category on the first screen. Three new ones (mahjong, miso ramen, pho), credited.
- Scroll and mouse effects in CSS, with no JavaScript.

**Verified (real results)**
- 175 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- In Chrome, the front page at 320, 375, 768, 1280, 1440, and 1920 px: no sideways scrolling.
- Contrast measured on 30 page views: fine. Text on top of the Yosemite photo was only checked by eye.
- Looked at frames of the scroll effects, and of two of the three mouse effects, at 1440 px.
- **Not checked:** a real phone, Firefox, Safari, Windows, the book mouse effect, movement on a phone.

**Claude got wrong**
- The scroll effects didn't run at first: a more specific rule switched them off. Frames showed it, tests didn't.

**Not reviewed yet**
- Neel hasn't read the code.

## 2026-12-30 — Slice 16: a calmer look

**Neel decided**
- The new look was off: too many colors, pictures not organized. Asked for a judge agent to say what was wrong.
- Compared this version with the live one, and said yes to it.

**Claude did, and why**
- Had a separate agent judge screenshots before it read any code or reasons. It gave My lists 3 out of 10.
- Followed nearly all of its advice: color as a label, no frames without pictures, list names first. ADR 018.
- Kept the podium's steps, which are Neel's idea.

**Verified (real results)**
- 175 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- In Chrome, every page at 375 and 1280 px, and the main ones at 320 and 768: none scroll sideways, and every
  button and text box is at least 44px tall.
- Contrast measured on 30 page views: nothing below the guidelines, after making small red numbers grey.
- Looked at frames from the podium and page-change animations.
- **Not checked:** a real phone, Firefox, Safari. The judge hasn't scored this version.

**Claude got wrong**
- Slice 15 went live with frames made for pictures that didn't exist yet, so grey boxes became the content.

**Not reviewed yet**
- Neel saw the preview, but hasn't read the code.

## 2026-12-29 — Slice 15: real pictures and hard type

**Neel decided**
- The look was too soft and seemed vibe coded. Asked for real pictures and jarring text, like Letterboxd.
- Saw a working preview with made-up data, and said yes to building it, the font, the 25 pictures, and going live.

**Claude did, and why**
- Measured 16 real products first. The biggest gap was pictures: all of them had some on the first screen, and
  LogIt had none. ADR 017.
- Full-width color bands, one heavy narrow font, plain greys, and a different shape for each kind of thing.
- 25 pictures on the front page. Read the license on each one's own page, and credited them on `/credits/`.
- Split the diary into months, and added bars that show how many of each rating a list has.
- Replaced Django's plain pages for crashes and expired forms.
- Left out the preview's database columns for item pictures, because nothing fills them yet.

**Verified (real results)**
- 176 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- In Chrome: every page at 320, 375, 768, 1280, and 1920 px, during the work. None scroll sideways, and every
  button and text box is at least 44px tall. After the last changes, looked again at four pages at 375 and 1280.
- Contrast measured on 31 page views: text at least 4.5:1 (3:1 when large), form field borders at least 3:1.
- The production image: its public pages and both error pages work, and every file on the front page loads.
- Looked at frames from the podium and page-change animations.
- **Not checked:** a real phone, Firefox, Safari.

**Claude got wrong**
- Slice 14 says the landing page says its lists are examples. Only screen readers were told. Now it's visible.
- The first credits said anyone may use the pictures. That's only certain in the United States.
- The first credits called a modern reproduction of the Dracula cover a first edition.

**Not reviewed yet**
- Neel saw the preview, but hasn't read the code.

## 2026-12-28 — Slice 14: landing page

**Neel decided**
- Asked for a landing page. What's on it was left to Claude.

**Claude did, and why**
- The site root shows visitors what LogIt is, instead of sending them to the login page. Signed-in people still
  go straight to their lists.
- Shows example lists made from the app's own covers, podium, and diary, so visitors see the real thing. The
  page says they're examples. No invented reviews from users, and no numbers.
- No new tables, no JavaScript, and nothing new to install.

**Verified (real results)**
- 168 tests passed (one replaced: the root no longer sends visitors to login); ruff, ruff format, mypy,
  `makemigrations --check` clean (in Docker).
- In Chrome at 320, 375, 768, and 1280 px: doesn't scroll sideways, and every button is at least 44px tall.
  Afterwards the drawings got smaller on phones and one sentence changed; looked again at 375 and 1280 only.
- **Not checked:** a real phone, Firefox, Safari, the production image.

**Claude got wrong**
- On phones the drawings ran into the names on the covers. Made them smaller there.

**Not reviewed yet**
- Neel hasn't tried it or read the code.

## 2026-12-28 — Slice 13: a new look

**Neel decided**
- Called the UI boring and too simple, and asked for something cool that isn't overwhelming.
- Shared a report on what makes sites look machine-made, as a list of things not to do.
- Asked for "Add friend" right next to people's names.

**Claude did, and why**
- One color and one drawing per category, on a "cover" for every list. Color only ever means a category, so it
  helps you find your way instead of just decorating. ADR 016.
- Colors share one lightness and only change in hue, so no category is harder to read than another.
- Rewrote the stylesheet as one system: spaces in steps of 4px, six text sizes, one corner size. The report's
  main point is that inconsistency is what looks careless.
- My lists opens with your lists instead of a form, and logging sits behind a button, so your own things come
  first.
- Kept the rise onto the podium, which was Neel's idea, without the bounce. Took out everything else that
  bounced, shook, or moved under the pointer.
- "Add friend" also shows on someone's list page, but only while there's nothing between you two. Everywhere
  else it was already next to the name.
- Moved "Log out" from the top bar to the account page, so the bar fits on one line on a phone.
- Added what the report calls signs of care: a spinner on the button you pressed, a "Nothing here" page, a tab
  icon, and a picture and description for shared links.
- No new tables, and nothing new to install.

**Verified (real results)**
- 168 tests passed (8 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 27 deliberate breaks, each in its own copy of the project (a category without a color, a picker without its
  buttons, a hidden list that looks different from a missing one, ...): 26 caught by the test meant for them.
  The other one printed Django's reason on the "Nothing here" page, and nothing leaked, because Django gives
  the same reason for hidden and missing lists.
- The production image: signed up, made lists, and logged entries in it. All 8 files the pages need load, and a
  hidden list and a missing one give the exact same page.
- In Chrome, 30 page views (as a visitor, a stranger, a friend, and the owner) at 320, 375, 768, and 1280 px,
  some with names about as long as the app allows: none scroll sideways, and every button and text box is at
  least 44px tall. 8 pages at three widths in Safari's engine: none scroll sideways there either.
- Recorded page changes frame by frame in Chrome: none of 37 flash white (see below). In Safari's engine the
  cover grew or shrank into place in 8 of 8.
- On a slowed-down connection, pressing Save twice sends it once.
- Contrast calculated for all five colors: nothing below the guidelines.
- The real deploy: GitHub's checks passed, and ten minutes after the push the new version was live, with every
  file on its public pages loading. The script watching the switch couldn't connect (Python on this Mac didn't
  find its certificates), so whether there was a hiccup is unknown.
- **Not checked:** a real phone, Firefox.

**Claude got wrong**
- The first draft did much of what the report warns about: purple, cards that lift and tilt, bounces, five
  corner sizes, uneven spacing. Rebuilt from scratch as one system.
- Opening a list sometimes flashed white, in 4 of 24 recorded page changes. The browser faded from a picture of
  the old page that wasn't finished yet. Now only the new page is shown.
- Errors were nearly the same coral as the buttons. Now they're red, and so is the outline of the field.
- "Ramen Spots" had a burger on it. Food is now a fork and knife.

**Not reviewed yet**
- Neel hasn't tried it or read the code.

## 2026-12-28 — Slice 12: lists only friends can see

**Neel decided**
- OK'd the second step of friends: private, friends only, or public instead of the "Public" checkbox.
- Asked Claude to push step 1 as well as commit it.

**Claude did, and why**
- One `visibility` column with three choices replaces `is_public`. Two yes/no columns could contradict each
  other. ADR 015.
- Only `visible_to` learned the new rule. The list page and profiles already asked it, so they needed no
  checks of their own.
- Wrote the migration by hand. Django's draft removed the old column before adding the new one, which would
  have lost which lists were public.
- Chose one simple migration over a safer one in two deploys. The price is a moment of errors on list pages
  while the site switches over, fine while hardly anyone uses it.
- The edit page starts on the saved choice, so fixing a list's name doesn't change who sees it.
- Topics on friends-only lists aren't suggested, not even to friends, because everyone gets the same
  suggestions.
- Built it in a separate copy, because Neel was trying step 1 in the running app and a half-finished table
  change would have broken it.

**Verified (real results)**
- 160 tests passed (8 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 17 deliberate breaks, each in its own copy of the project (any member counts as a friend, friends see
  private lists, asking is enough, ...): 16 caught by the test meant for them. The other one let the form
  accept a missing choice, and nothing changed, because saving a list checks it too.
- A rehearsal of the deploy, with the live version and the new one on one database: list pages and profiles
  failed for 0.7 seconds, and logging in never did. Afterwards everyone was still logged in, and all 8
  checks passed.
- The real deploy: live about two minutes after the push. List pages failed for 4 to 11 seconds during the
  switch (looked every 3 to 4 seconds), and the login page never did.
- The migration forwards, back, and forwards again on a copy of the local data: public stayed public,
  private stayed private, and undoing it made a friends-only list private.
- With 100,000 people and 300,000 lists, checking and finding a friends-only list takes 1.4 ms.
- In Chrome as the owner, a friend, and a signed-out visitor. Unfriending closed the list right away. 6 pages
  at 320, 375, and 768 px: none scroll sideways.
- **Not checked:** a real phone, Firefox, Safari.

**Claude got wrong**
- The first note on your own profile listed who sees what in two sentences, which wrapped badly and
  repeated what the cards already say. Now it's one short line.

**Not reviewed yet**
- Neel hasn't tried it or read the code.

## 2026-12-28 — Slice 11: profiles and friends

**Neel decided**
- OK'd friends in two steps: profiles and requests now, then lists that only friends can see.
- OK'd that both people have to agree, instead of one-way follows.

**Claude did, and why**
- One new table with one row per pair of people. A request becomes a friendship by filling in the date,
  so there can't be half a friendship. ADR 014.
- Two actions, add and remove, instead of separate ones for asking, accepting, declining, canceling, and
  unfriending. Fewer addresses to protect, and pressing twice does no harm.
- Adding doesn't look for a request first, because the answer could change before it's saved. The
  database allows one row per pair, and that settles it.
- Profiles at `/@username/` show the lists a visitor could already open, through the same `visible_to`
  rule as everywhere else. Your own profile shows your private lists too, and says others can't see them.
- Finding someone takes the whole username, so nobody can browse who's on LogIt. "@name" works too,
  because that's how the pages write it.
- Its own app, `apps/friends`, so everything about friends is in one folder.
- My lists and profiles share one card and one query, so they can't drift apart. The name on a list page
  links to its owner's profile.
- The delete-account page now says friendships go too.

**Verified (real results)**
- 152 tests passed (29 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 31 deliberate breaks, each in its own copy of the project (accepting your own request, a yes to one
  person counting for everyone, private lists on profiles, ...): all caught by the test meant for them.
- 1,600 races between two connections: both asking at once, double-clicks, accepting while the other
  takes it back. All ended right, without errors. The obvious version ("look first, then save") gave 800
  error pages, and made people friends 205 times after the request was taken back.
- With 100,000 people and a million rows, finding your friends takes 1.2 ms. A simpler-looking query took
  22.9 ms.
- In Chrome with two made-up accounts: find, ask, accept, and the profile in every state. 7 pages at 320,
  375, and 768 px, with the longest names allowed: none scroll sideways.
- Production image, debug off: 17 of 17 checks (HTML in a name is escaped, a signed-out visitor sees only
  public lists, ...). No emails or search words in its log.
- On a copy of the local database, which hadn't run since before Slice 8, the three waiting migrations
  ran cleanly and no rows were lost.
- **Not checked:** a real phone, Firefox, Safari.

**Claude got wrong**
- On a phone, Accept and Decline squeezed the name into a column a few letters wide. The check for
  sideways scrolling passed; only looking at it showed the problem.
- The first tests called the addresses directly, so a break where "Accept" declined went unnoticed. Now
  they find the real button and press it.
- The first tests also missed that a yes to one person isn't a yes to another, and that a profile shows
  only its owner's lists.
- The new Friends link pushes "Log out" onto a second line on most phones. Left as it is, because the fix
  (moving it to the account page) is Neel's call.

**Not reviewed yet**
- Neel tried finding someone and asking them, on their own laptop. Not accepting yet, and not the code.

## 2026-12-26 — Slice 10: fixing names, and the right date

**Neel decided**
- OK'd fixing a name by moving your entry or list to the right one, so nobody else's list changes.
- OK'd LogIt's first JavaScript, for the date box.
- Asked for everything to be logged together with the reasoning behind it.

**Claude did, and why**
- Name boxes on the pages for editing an entry and a list. A new name points at another shared item or
  topic instead of renaming the old one, because other people may be using it. ADR 012.
- A new topic name gets the same "Did you mean" check as a new list. Otherwise fixing a name would be a
  way around it. Only the same category is suggested, because that's where the list's items live.
- Not in the plan: fixing only the capitals ("gta v" to "GTA V"). Names match ignoring capitals, so
  without this the page would have said "Saved." and changed nothing. It works while nobody else has the
  name on a list; after that, the page explains why it can't.
- `today.js` starts the date box on the device's date, because the server only knows UTC. ADR 013.
- New and edited entries are now saved by one function (`save_entry`, and `save_list` for lists), and the
  "Did you mean" buttons are one shared template, so adding and editing can't drift apart.

**Verified (real results)**
- 123 tests passed (15 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 26 deliberate breaks, each in its own copy of the project (renaming for everyone, other categories
  suggested, someone else's to-try list ignored, ...): all caught by the test meant for them.
- The real script with a faked clock, at 6 moments in 8 time zones: right 48 of 48 times. The server's
  date would have been wrong 14 times. A date someone had picked was kept 48 of 48 times.
- In Chrome at 7:25 pm local time, the server sent December 27 and the box said December 26. Fixed a
  typo that a second account had too: only the first one changed.
- 8 pages at 320, 375, and 768 px, with a 200-letter name: none scroll sideways.
- Production image, debug off: the script loads, HTML in a name is escaped, and a signed-out visitor
  is sent to log in.
- **Not checked:** a real phone, Firefox, Safari (only its code was read).

**Claude got wrong**
- The "Did you mean" page has had a bug since Slice 4: Enter pressed the first suggestion. Retyping the
  topic as "Best Video Game Music" and pressing Enter gave "Best Video Games". Only trying it in a
  browser showed it. Fixed for new lists too.
- The first date script could have lost a date you'd picked when you pressed Back in Safari. It worked
  in Chrome, which does things in another order. Reading Safari's code showed it.
- The first query for "does anyone else use this name?" took 73 ms with 100,000 entries. Two simple ones
  take 2 ms.
- Added CSS to work around a Safari quirk, from memory. Safari's current code has no such quirk, so the
  CSS went away again.

**Not reviewed yet**
- Neel hasn't tried it or read the code.

## 2026-12-26 — Slice 9: the account page

**Neel decided**
- Basics before anything else, to prevent scope creep: accounts, lists with topics, editing and
  deleting, and friends. Every other idea waits.
- OK'd an account page: change your details and password, or delete your account.

**Claude did**
- `/me/` for the display name and email, `/me/password/` (Django's own view), and `/me/delete/`. ADR 011.
- A new email needs the current password. The display name shows next to the username on lists.
- Logging in and signing up land on My lists now.
- Fixed a bug from Slice 1 (below). Updated the roadmap: finished boxes ticked, basics first.

**Verified (real results)**
- 108 tests passed (14 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 17 deliberate breaks, each in its own copy of the project (deleting without the password, a new
  email without the password, topics deleted along with their creator, ...): all caught by the test
  meant for them.
- Production image, debug off, with two devices logged in: a new password logged out only the other
  one, and a deleted user's public list returned 404. HTML in a display name is escaped. No passwords
  or emails in the log.
- Clicked through in Chrome, including deleting a made-up account. 8 pages at 320, 375, and 768 px:
  none scroll sideways, even with a 50-letter display name.
- **Not checked:** a real phone, Firefox, Safari.

**Claude got wrong**
- Slice 1's sign-up form trimmed spaces off the ends of a password, but login keeps them, so anyone
  with such a password could never log in. The new test for it fails on the old code.
- The first test for deleting an account only checked that `/me/` sends you to the login page, which
  happens to a deleted user anyway. It now checks that the session itself is gone.

**Not reviewed yet**
- Neel hasn't tried it or read the code.

## 2026-12-25 — Slice 8: the to-try queue

**Neel decided**
- A spot on each list for things to get to later, so they can be rated afterwards. OK'd the new
  table and the `created_at` columns before any code.

**Claude did**
- `ToTry` table and `add_to_try`, plus one rule in `add_entry`: logging something takes it off that
  list's queue. ADR 010.
- "To try" section on the list page: add, "Rate it", remove. A small page shows any errors.
- `created_at` on entries and topics. The live link in the README.

**Verified (real results)**
- 94 tests passed (14 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 18 deliberate breaks, each in its own copy of the project (logging clears everyone's queue, a
  failed log isn't rolled back, anyone can remove, `&` in a name cuts the link short, ...): all
  caught by the test meant for them.
- Both migrations on a copy of Neel's local database: forward, back, and forward again. Old rows
  unchanged, their new column empty. The previous version of the code can still log an entry on the
  new tables, which matters because Render keeps it running while the new one starts.
- Production image, debug off, started with `bin/render-start.sh`: migrated itself, then added,
  rated, and logged an item. HTML typed into a name is escaped, and item names aren't in the log.
- Clicked through in Chrome: a queued item rated 5 stars rises to 1st and leaves the queue; removed
  a row with only the keyboard. 7 pages at 320, 375, and 768 px: none scroll sideways, even with a
  200-letter name.
- **Not checked:** a real phone, Firefox, Safari.

**Claude got wrong**
- Told Neel that old entries would have no `created_at`. The first migration gave all of them the
  time it ran: Django fills in `auto_now_add` columns on existing rows, even ones that can be empty.
  No test could catch it, because tests start with an empty database; trying it on a copy of real
  data did. Each column is now added plain first, then switched to `auto_now_add`.

**Not reviewed yet**
- Neel hasn't tried it or read the code. Visitors to a public list can see its queue.

## 2026-12-24 — Slice 7: the dark UI and its animations

**Neel decided**
- Dark, fun, and snappy; fairly minimal, without overdoing that. Creating or updating a list should
  feel satisfying. Saw a mockup before any code.
- A top-3 podium on every list that new entries rise onto: Krillion's "deep cut" in reverse.
  Crowns and switchable scoring styles wait.

**Claude did**
- One hand-written stylesheet, Figtree served by the app, and new markup in all 9 templates. ADR 009.
- Rating stars and category pills made from plain radio buttons, with no JavaScript.
- "Start a new list" and "Log something" now sit on the pages they belong to. The list page shows
  the count, average, and top 3; My lists is newest first with entry counts.
- A message after every change, and CSS animations. Their timings come from research into how other
  apps do it.

**Verified (real results)**
- 80 tests passed (10 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- 19 deliberate breaks, each in its own copy of the project (podium upside down, ties the wrong way
  round, log form shown to visitors, stylesheet typo, each message removed, ...): all caught by the
  test meant for them.
- Production image, debug off: logged in and logged an entry. Stylesheet and font are served under
  hashed names, the new entry is marked once and not after a refresh, and HTML typed into an item
  name is escaped.
- Clicked through in Chrome: log in, stars by mouse and arrow keys, logging, a duplicate item,
  "Did you mean". 13 pages at 320, 375, and 768 px: none scroll sideways.
- Stepped through the podium animation frame by frame in Chrome, and again in Safari's engine. With
  reduced motion switched on, nothing moves and the message still shows.
- **Not checked:** a real phone, Firefox.

**Claude got wrong**
- Layout bugs that passed every test and only showed up by looking: 2nd and 3rd place came out the
  same height once names wrapped, the podium ran off a 320 px screen, "Nothing logged yet" was
  squeezed into the date column, and "Did you mean" buttons touched each other. All fixed.
- In the first version of the podium animation, entries waiting to be knocked down already showed
  their new numbers. Found by stepping through it.
- An older test checked that visitors don't see "Add entry". The redesign removed those words for
  everyone, so it kept passing while proving nothing. It now looks for the form's address.

**Not reviewed yet**
- Neel tried the app and likes how it looks, but hasn't gone through the code, or commented on three
  choices: no JavaScript, serving the font ourselves, and newer entries winning ties (which means a
  new 5-star entry nearly always takes 1st place).
- The date box starts on the server's (UTC) date, so on a US evening it already says tomorrow. Not
  new, not fixed.

## 2026-12-24 — Slice 6: topic-suggestion eval and the trigram baseline

**Neel decided**
- Build the eval before any embedding code, using seeded fixture topics rather than production data.

**Claude did**
- `apps/search/eval_set.json`: 30 topics, 80 cases (60 expected matches: typos, variants,
  synonyms, abbreviations; 20 "should create new"). Claude wrote all the cases before running
  anything, so they weren't adjusted to fit the results.
- `apps/search/evaluation.py` (seed, run, score, report) and `tests/test_eval.py`, which pins the
  baseline. Changed plan: a pytest test instead of the management command first proposed, because
  pytest's empty database makes scores reproducible. ADR 008.

**Verified (real results)**
- 70 tests passed (2 new); ruff, ruff format, mypy, `makemigrations --check` clean (in Docker).
- Trigram baseline: top-1 75.0%, top-3 76.7%; top-3 100% on typos and variants, 47.4% on
  synonyms, 33.3% on abbreviations; false-suggestion rate 40.0%.
- Deliberate break: threshold 0.3 -> 0.5 drops top-1 to 55% and the baseline test fails. Restored.

**Not reviewed yet**
- Neel hasn't reviewed the 80 cases. Some "new" labels are debatable ("Food Trucks", "Pixar Movies").

## 2026-12-07 — Slice 5: production image and Render deploy setup

**Neel decided**
- Free hosting: Render's free web service with Neon's free Postgres. Claude first recommended
  paid Render, then found Render's free database is deleted after 30 days; compared Neon, Supabase,
  Railway, and Fly.io from their pricing pages, and Neel chose Neon.

**Claude did**
- First run of the Docker setup and CI, both green. Committed and pushed Slices 1-4 as one
  commit: several files mix slices, so splitting them would have made untested commits.
- Dockerfile split into `dev` (Compose) and `prod` (gunicorn, `collectstatic`, non-root user)
  stages; WhiteNoise for static files; HTTPS-only cookies when `DEBUG` is off; Render's hostname
  allowed. `render.yaml` blueprint (free web service, Neon `DATABASE_URL` entered once, migrate
  then gunicorn, deploy after CI passes). ADR 007.

**Verified (real results)**
- 66 tests passed (1 new); ruff, ruff format, mypy, `makemigrations --check` clean.
- Prod image run locally with the blueprint's start command against a new empty database: all
  migrations applied, health check 200, sign-up, list, and entry over simulated HTTPS; session and
  CSRF cookies marked Secure; unknown Host rejected (400); hashed static files served; runs as
  a non-root user. `check --deploy`: only HSTS (deferred), HTTPS redirect (Render does it),
  and the test secret key.
- A Neon-style URL (`sslmode=require&channel_binding=require`) parses into the right host and SSL
  options; the image's libpq is 18.
- **Not verified yet:** a real deploy on Render and a real Neon connection (need Neel's accounts).

**Claude got wrong**
- Manifest static storage crashes any page with `{% static %}` when `DEBUG` is off and
  `collectstatic` hasn't run, which is every test run. Tests passed anyway because none rendered
  such a page. Found by rendering the admin login by hand; added a test fixture with plain static
  storage and a test that renders the admin login (fails without the fixture).
- Imported `SettingsWrapper` from pytest-django; the class is `Settings`.
- The rehearsal script first posted `password1`/`password2`; the form has one `password` field.
- First real Render deploy failed: `sh: 1: python manage.py migrate ... && gunicorn ...: not found`.
  Render kept the quotes of the inline `dockerCommand: sh -c "..."`, so the shell looked for one
  program named after the whole line. The local rehearsal had passed the command to Docker
  directly, so it never went through Render's parsing. Moved the steps into `bin/render-start.sh`
  (the command is now a plain path) and rehearsed it run directly, through `sh -c`, and restarted.

## 2026-11-21 — Slice 4: topic suggestions (trigram) and the search log

**Neel decided**
- Two-step form now, HTMX later.

**Claude did**
- `search` app: `suggest_topics(query, category)` (trigram similarity >= 0.3, own category first,
  public-only candidates) and the `TopicSearch` log (query, category, suggested ids, final topic,
  created or reused).
- New list form: "Did you mean" buttons and "Create new"; exact matches reused without asking;
  only a suggested topic can be picked. `find_topic` helper; `get_or_create_topic` now also
  returns whether it created the topic. `create_list` logs the decision in the same transaction.
- ADR 006.

**Verified (real results)**
- 65 tests passed (10 new); ruff, ruff format, mypy, `makemigrations --check` clean.
- Measured similarity: "cofee shop"/"Coffee Shops" 0.60, "coffee"/"Coffee Shops" 0.54,
  "coffee"/"Coffee Table Books" 0.37, "tacos"/"Taco Trucks" 0.31, "cafes"/"Coffee Shops" 0.06.
- Deliberate breaks, all caught: suggesting private-only topics, ignoring category, no threshold,
  picking any topic id, never asking, asking on exact match, logging the wrong outcome, not
  logging suggestions.
- Live server: typo suggestion shown and reused; private topic never suggested; synonym "Cafes"
  missed (expected for trigrams). Log showed a reuse rate of 1/5 for that run. No server errors.

**Claude got wrong**
- The first "pick any topic id" break referenced `Topic` without importing it, so tests failed
  with a crash, not because they caught the bug. Redid it with the import: the right test
  (`test_cannot_pick_a_topic_that_was_not_suggested`) failed, for the right reason.

## 2026-11-21 — Slice 3b: edit and delete lists

**Claude did**
- Owner-only "Edit list" page (public/private only; the topic defines the list, so it can't
  change) and POST-only delete. Deleting a list deletes its entries; the topic and items stay.
  No data model changes.

**Verified (real results)**
- 55 tests passed (3 new); ruff, ruff format, mypy, `makemigrations --check` clean.
- Deliberate breaks, all caught: anyone can edit/delete a list, delete via GET, and the bug below.
- Live server: new list is private, tick public, untick (with only the CSRF token sent), delete,
  404 afterwards, topic and item kept. No server errors.

**Claude got wrong**
- Used `Form(request.POST or None)` as in the other views. Unticking the only checkbox sends an
  empty POST, which is falsy, so the form was never saved; the test caught it. In a browser it
  happened to work because the CSRF token makes the POST non-empty. Fixed in this view, the only
  form that can be submitted empty.

## 2026-11-21 — Slice 3: items and entries

**Neel decided**
- Accepted all three recommendations: shared items deduplicated in code only; whole-star ratings
  1-5, required; one entry per item per list.

**Claude did**
- `catalog.Item` + `get_or_create_item`; `lists.Entry` (rating check constraint, one per item per
  list, date defaults to today) + `add_entry`; `EntryForm`/`AddEntryForm`; pages to add, edit, and
  delete entries (owner-only, delete is POST-only); entries shown on the list page.
- ADR 005 (shared items).

**Verified (real results)**
- 52 tests passed (13 new); ruff, ruff format, mypy, `makemigrations --check` clean; migrations
  run forward, back, and forward.
- Deliberate breaks, all caught (after the fixes below): anyone can add/edit/delete, delete via
  GET, items never shared, item in the wrong category, edit links shown to everyone, loosened
  rating rule.
- Live server with two users: add entries, duplicate rejected, rating 7 rejected, edit, the other
  user sees the public list without edit links and gets 404 on edit, delete. No server errors.

**Claude got wrong**
- Wrote `forms.ModelForm[Entry]` again, the same runtime-crash mistake as Slice 0; caught before
  running.
- Two deliberate breaks first went uncaught. (1) "Item in wrong category" passed because every
  test used Movies, the first category, so the broken code picked the right one by luck; tests
  now use Books. (2) Removing the form's 1-5 rating rule changed nothing because the database rule
  already covers forms, so the form rule was duplicate code; deleted it, and the test now checks
  the error message.

## 2026-11-21 — Slice 2: categories, topics, private-by-default lists

**Neel decided**
- One list per topic per user (Claude's recommendation), and confirmed one category per topic,
  private by default, and a single visibility method.

**Claude did**
- `catalog` app: `Category` (5 seeded by a data migration), `Topic` (unique per category ignoring
  case; `created_by` set to empty when its user is deleted), `get_or_create_topic`.
- `lists` app: `List` (private by default, one per owner+topic), `List.objects.visible_to(user)`,
  `create_list`; pages for my lists, new list, and list detail (404 if hidden).
- ADRs 003 (topics) and 004 (list visibility).

**Verified (real results)**
- 39 tests passed (15 new); ruff, ruff format, mypy, `makemigrations --check` clean.
- Seed migration runs forwards, backwards, and forwards again.
- Deliberate breaks, each caught: `visible_to` returning everything (logged in and logged out),
  detail page skipping `visible_to`, public by default, no space-collapsing, case-sensitive topic
  reuse, skipping list validation, "my lists" showing others' public lists.
- Live server with two users: categories listed, private/public list creation, duplicate rejected,
  private list 404 for the other user and for logged-out visitors, public list visible, second user
  reusing the first user's topic in different case. No server errors.

**Claude got wrong**
- Typed `my_lists` with a plain `HttpRequest`; mypy flagged `request.user` might be anonymous.
  Added a small `AuthenticatedRequest` type for login-required views (also removed an `assert`).
- Test fixtures used `create_user`, which comes back untyped; switched them to `register_user`.
- The first live-server script named a shell variable `path`, which in zsh overwrites `PATH`, so
  every command failed. Script bug, not app bug; renamed and reran.
- macOS temp cleanup had broken the throwaway test database between sessions; recreated it.

**Minimal-changes review (Neel asked)**
- Removed things not in the agreed plan: admin registrations for Category/Topic/List,
  `Topic.created_at`, unused `related_name`s, an admin-only `Meta`. Kept `List.__str__`: the
  project's lint rules require one on every model (Claude removed it first; ruff caught it).
- Claude deleted `catalog/0001_initial` to regenerate it while `0002_seed_categories` still
  depended on it, which broke every command; fixed by moving the seed aside, regenerating, and
  restoring it.
- After review: 39 tests passed; ruff, ruff format, mypy, `makemigrations --check` clean;
  migrations run forward, back to zero, and forward; 6 deliberate breaks all caught; live run clean.

## 2026-11-19 — Slice 1: sign-up, login, logout, "me" page

**Claude did**
- `SignupForm` (input only) + `signup` view that calls `register_user` and shows its errors on the
  form; Django's built-in `LoginView`/`LogoutView`; a login-required `me` page; four plain
  templates (`base`, `login`, `signup`, `me`). No data model changes.
- Case-insensitive login (Claude's recommendation; Neel hadn't answered, so flagged as easy to
  remove). Tradeoff recorded in ADR 002.

**Verified (real results)**
- 24 tests passed (8 new); ruff, ruff format, mypy, `makemigrations --check` clean.
- Deliberate breaks, each caught: case-sensitive login, no login after sign-up, `me` without
  `login_required`, swallowing sign-up errors.
- Live server with CSRF on: sign-up (valid, reserved name, weak password, taken name in other
  case), `me`, logout, logged-out redirect, wrong password, login as "neelv".

**Claude got wrong**
- The first deliberate-break run for "swallow sign-up errors" didn't apply (ruff had reformatted
  the target line), so its "8 passed" was meaningless. Caught it, moved the comment so the line
  reads cleanly, and reran: 3 tests failed as expected.
- Typed a test helper's return as `HttpResponse`; mypy rejected it. Changed the helper to return
  the form data instead.

**Not done**
- Django's login error says "both fields may be case-sensitive"; the username no longer is.
  Left as is (Django's built-in text).

## 2026-11-19 — Slice 0: project skeleton + custom User model

**Claude did**
- Django 5.2 project (`config/`), apps `core` and `accounts`, settings read entirely from env vars.
- Custom `User` (UUID pk, case-insensitive unique username, lowercase-enforced email, reserved
  names) + `register_user` service + admin. See ADR 002.
- `pg_trgm` migration, request-ID middleware, structlog JSON logging.
- Dockerfile, docker-compose (Postgres 18), GitHub Actions CI (ruff, ruff format, mypy strict,
  `makemigrations --check`, pytest).
- Moved `src/users/logic.txt` → `docs/notes/users.md`; deleted the empty `src/users/models.py`.
- ADRs 001 (stack) and 002 (custom user).

**Verified (real results)**
- `pytest`: 27 passed (before trimming, see below), against a throwaway local Postgres 18.1 cluster (not Docker; Docker isn't
  installed on this machine yet).
- `ruff check`, `ruff format --check`, `mypy` (strict): clean. `makemigrations --check`: no changes.
- **Not verified yet:** `docker compose up` and the GitHub Actions run (Docker not installed, nothing pushed).

**Claude got wrong (caught by tests/tools)**
- Subscripted Django form/manager generics (`UserCreationForm[User]`) without the
  `django-stubs-ext` runtime patch, so the app crashed at import. Fixed by dropping the subscripts
  and adding `# type: ignore[type-arg]` instead of adding a runtime dependency.
- `register_user` relied on `Model.clean()` to trim the email, but field validators run *before*
  `clean()`, so `"  Neel@Example.COM "` was rejected as invalid. Fixed by normalizing in the
  service before validation; the test caught it.

- While trimming, Claude cut email lowercasing down to `register_user` only. Running the app
  showed `createsuperuser --email Boss@Example.com` crashed with an IntegrityError: Django's
  `create_user` only lowercases the domain, so the DB check rejected the row. The unit tests
  didn't catch it because they only covered `register_user`. Fixed by overriding
  `UserManager.normalize_email`, the hook that `create_user`, `create_superuser`, and
  `Model.clean()` (forms, admin) all call. Added a test for it.

**Manual run (live server, fresh Postgres 18 DB)**
- `createsuperuser` with a mixed-case email works; stored as `boss@example.com`.
- Admin: wrong password rejected; login works; adding users works; the add form rejects a
  case-duplicate username, a reserved name, a bad format, and a case-duplicate email; a mixed-case
  email is stored lowercase.
- `X-Request-ID`: generated, reused when safe, replaced when unsafe; JSON log lines (ours and
  Django's) carry the ID.
- A missing `DJANGO_SECRET_KEY` fails at startup with `ImproperlyConfigured`.
- Known gap: `runserver`'s own access lines (`"GET /admin/ HTTP/1.1" 302`) are plain text; that
  logger only exists in the dev server.

**Pre-commit review (asked: concise and tested)**
- Removed leftovers: settings that restated Django defaults, a stale `staticfiles/` ignore,
  an unused pytest option and mypy override, extra Dockerfile env vars, the DB host port, `.env`
  indirection in Compose, and a duplicate `pull_request` CI trigger.
- Added tests for things only checked by hand before: adding a user in the admin, the UUID id,
  and that log lines (ours and Django's) are JSON with the request ID.
- Claude's first JSON-log test used `capfd` and failed: Django configures logging while pytest's
  capture is active, so the handler writes to pytest's file, not stderr. Rewrote it to render
  the captured records with the app's own formatter.
- Checked the new tests catch real bugs by breaking the code on purpose (dropping the request
  ID from logs, removing email from the admin form, using Django's default email normalizing,
  un-reserving "admin"): each break failed at least one test; code restored after.
- Result: 16 tests passed; ruff, ruff format, mypy, and `makemigrations --check` clean.

**Neel reviewed / rewrote**
- Asked for minimal, easy-to-understand changes. Claude had added things nobody asked for, so it
  trimmed Slice 0 before the first commit:
  - removed the `/healthz` endpoint (tests use any URL);
  - removed the case-insensitive login manager (deferred to Slice 1);
  - email lowercasing now happens in one place (`register_user`) plus the DB check, not in
    `save()` and `clean()` too;
  - removed the custom admin forms (Django's `UserAdmin` already works with an `AbstractUser`
    subclass; verified that adding a user in the admin works) and the `display_name` argument;
  - removed the console/JSON log-format switch (JSON only) and the request timing field;
  - cut the reserved-names list to 7 and the tests from 27 to 14.
- After trimming and the fix below: 15 tests passed; ruff, ruff format, mypy, and `makemigrations --check` clean.
