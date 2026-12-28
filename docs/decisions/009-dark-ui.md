# 009: A dark UI from one hand-written stylesheet

Status: Accepted (2026-12-24). [016](016-category-covers.md) replaced the look on 2026-12-28: a color per
category, forms behind a button, no bounces, and errors that turn red instead of shaking. The approach still
holds: one hand-written file, dark only, real radio buttons underneath, and a top 3 that's never stored.

## Context
The app had no styling at all. Neel wants it dark, fun, and snappy, and fairly minimal. It's 9
templates, and Neel has to be able to explain every part of it.

## Options
1. One hand-written CSS file.
2. Tailwind.
3. A ready-made component library (Bootstrap, Pico).

## Choice
Option 1: `apps/core/static/core/app.css`, about 550 short lines. No build step and no JavaScript.
- **Dark only.** Colors are CSS variables: a near-black page, one coral accent, and lighter greys
  for whatever sits closer to you, since shadows barely show in the dark.
- **Rating stars and category pills are radio buttons** with a new look (CSS `:has()`).
- **Font:** Figtree (free license, 20 KB), served by the app instead of Google Fonts.
- **Forms sit on the page they belong to:** "Start a new list" on My lists, "Log something" on the
  list page. The separate form pages stay, because they show errors and "Did you mean".
- **Top 3:** worked out on each page load from the entries already fetched. Shown from 3 entries
  up. When ratings tie, the later date wins, then the entry added last.
- **Every change says what happened** on the next page, using Django's built-in messages ("Logged
  Dune.").
- **Animations are CSS only**, in one block at the end of the file. Small ones take 0.1 to 0.35
  seconds: buttons press in, stars bounce, new things pop in. The long one (0.9 seconds) is kept
  for a new top-3 entry and a brand-new list's title: it rises up the page, speeding up, overshoots,
  and lands. On the podium, the entries it beat are knocked down a place.
- **Playing it once:** `new_entry` leaves the new entry's id in the session, and the list page takes
  it out again. So the animation plays after logging, and not again on a refresh.

## Why
- **Hand-written:** small enough to read in one sitting, and every rule can be explained.
  Tradeoff: nothing comes ready-made, so each new kind of control has to be designed.
- **Radio buttons underneath:** keyboards and screen readers work with no extra code, and Django
  handles them like any other form field. Tradeoff: needs Chrome 105, Safari 15.4 (both 2022), or
  Firefox 121 (December 2023). In anything older the stars still work but don't light up.
- **Our own font file:** visitors' browsers don't contact Google on every visit.
- **Top 3 is never stored:** it can't go stale when an entry is edited or deleted, and it needs no
  migration. Tradeoff: it reads every entry in the list, but the page shows them all anyway.
- **Long animations only for rare moments:** the Nielsen Norman Group's advice is 0.1 to 0.5 seconds
  for most interface animation, because longer ones start to drag when you see them often.
- **Shaking only ever means an error.** Wordle and Krillion use it the same way, so good news moves
  up instead.
- **Less motion:** nothing moves for people who have asked their device for that. The message and a
  coral outline still show what's new, so no information is lost.
- **Contrast is calculated, not eyeballed:** text is at least 13:1, muted text 5.5:1, coral 6:1,
  and form field borders 3.1:1. The accessibility guidelines (WCAG AA) ask for 4.5:1 for text and
  3:1 for form controls.

## Rejected
- **Tailwind:** a build step and a second vocabulary of class names. Worth it for a team or dozens
  of pages, not for 9 templates.
- **Component library:** looks like every other site that uses it, and undoing its style is more
  work than writing this one.
- **A JavaScript animation library:** CSS covers everything here.
- **Putting the new entry's id in the address (`?new=12`):** simpler than the session, but it would
  replay on every refresh and in any link someone copies.
- **A light mode as well:** every color would need a second version and a second contrast check.
  The variables keep it possible later.

## Known limits
- With whole stars, ties are common, and the newer entry wins them. So a new 5-star entry nearly
  always lands in 1st place, and the "rare" animation isn't that rare. Finer scores would fix this.
- An entry pushed off the podium just disappears; only the ones still on it are animated.
- Checked in Chrome and in Safari's engine on a Mac at phone widths. Not on a real phone, and not
  in Firefox.
- Podium names are cut off after three lines, so 1st place always stands tallest. The diary below
  shows them in full.
- The date box starts on the server's date, which is UTC: after 7 pm in New York it already says
  tomorrow. It worked this way before too, but it's easier to notice now. (Fixed later: ADR 013.)

## At 100x scale
The list page loads every entry. With thousands per list it would need pages, and the top 3 and the
average would become their own database queries.
