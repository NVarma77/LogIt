# 013: A few lines of JavaScript for the date box

Status: Accepted (2026-12-26)

## Context
The log form starts on today's date. The server filled that in, and its clock runs on UTC, so after 7 pm
in New York (8 pm in summer) it said tomorrow. Anyone logging their dinner got the wrong date unless they
noticed. Only the person's own device knows what day it is for them.

## Options
1. A small script that sets the box to the device's date.
2. Save a time zone in every account, and work out the date on the server.
3. Run the server on New York time.
4. Start with an empty box.

## Choice
Option 1: `apps/core/static/core/today.js`, eight lines with comments. It's LogIt's first JavaScript,
and it's only on the two pages where you log something new.
- It only replaces the date the server sent, never one you picked.
- Without JavaScript everything still works; the box starts on the server's date, as before.

## Why
- **The device already knows the answer,** so there's nothing to ask for, store, or keep up to date.
  Tradeoff: our tests are in Python and can't run it. They only check that it's on the right pages, so
  the script itself was checked by hand.
- **One plain file:** no framework and no build step. It's served and cached like the stylesheet.
- **Never a date you picked:** pressing Back can bring back a half-filled form. Chrome puts your date
  back after the script has run, but Safari's code does it before, so the script could have replaced it.

## Rejected
- **A time zone in every account:** one more setting, and wrong as soon as you travel. It becomes worth
  it when the server itself needs to know your date, for example for streaks.
- **New York time on the server:** right for one place, wrong everywhere else.
- **An empty box:** one more thing to fill in every time, when most entries are for today.

## Known limits
- Checked in Chrome. For Safari, only its code was read. Not checked in Firefox or on a real phone.
- A page left open overnight still says yesterday.

## At 100x scale
Nothing changes. The file is about half a kilobyte, and browsers keep it until it changes.
