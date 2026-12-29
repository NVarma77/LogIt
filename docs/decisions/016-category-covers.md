# 016: One color and one drawing per category

Status: Accepted (2026-12-28). [017](017-real-pictures.md) replaced the look on 2026-12-29. Replaces the look from [009](009-dark-ui.md), not its approach.

## Context
Neel found the app boring, and it was: every page was the same near-black with coral buttons, My lists was a
form with plain rows under it, and a ramen list looked just like a movie list. It should be cool, but not
overwhelming. Neel also shared a report on what makes a site look machine-made, as a list of things to avoid:
purple, sparkles, cards that lift or bounce when you point at them, many corner sizes, uneven spacing, no
loading states, no picture when you share a link.

## Options
1. Keep the grey look and polish the spacing and headings.
2. Give each category its own color and drawing.
3. Put a photo on every list.

## Choice
Option 2, still in the one hand-written stylesheet.
- **Every list has a cover** in its category's color, with its category's drawing. Small on My lists and
  profiles, big at the top of its own page.
- **Color only ever means a category:** books gold, food orange, games green, movies rose, places blue. A
  list's page and forms take on its color. Everything else is grey, plus LogIt's own coral.
- **Five hues, one set of rules.** Colors are written as `oklch(lightness strength hue)`, and a category only
  sets the hue.
- **One system,** listed at the top of the stylesheet: spaces in steps of 4px, six text sizes, one corner size,
  and only people are round.
- **Your things come first.** My lists opens with your covers, and a list with its top 3. The forms sit behind
  "New list" and "Log something", and are open when there's nothing else to show yet.
- **Little motion.** Nothing moves because the pointer is over it. A cover grows into the top of its page, which
  the browser does by itself (`@view-transition`). A new top-3 entry still rises onto the podium, but no longer
  bounces. Errors are red with a red outline instead of shaking.
- **A pressed button shows a spinner** until the next page is there, and can't be pressed twice
  (`loading.js`, 10 lines).
- **"Add friend" sits next to the owner's name** on their lists, while there's nothing between you two yet.
- **What was missing:** a "Nothing here" page, a tab icon, and a picture and description for shared links.

## Why
- **Color does a job:** you can tell your lists apart before reading them, and My lists gets livelier with every
  list you add. More polish on grey wouldn't have done that.
- **Only the hue changes,** so text is as easy to read on blue as on gold, and a new category needs one number.
  Calculated for all five: text is at least 7.7:1 on covers, muted text 7:1, errors 6:1, and form field borders
  3.8:1. The accessibility guidelines ask for 4.5:1 for text and 3:1 for form controls.
- **Drawings are one 1.6 KB file** in the project: no icon library, and nothing loaded from other sites.
- **Forms behind a button:** most visits are for looking. It's the browser's own `<details>`, so it works from
  the keyboard and without JavaScript. Tradeoff: logging takes one more press than before.
- **While a cover grows, only the new page is shown.** The browser's default is to fade from a picture of the
  old page, and it sometimes took that picture before the page was painted. 4 of 24 recorded page changes
  flashed white, and none of 37 after this.

## Rejected
- **Photos:** every list would need one from somewhere, with the right to use it.
- **Purple for movies:** Claude's first draft, and the first thing the report warns about.
- **A color per person:** color would stop meaning one thing. Avatars are grey, with a first letter.
- **Covers that lift or tilt, stars that bounce:** also in the first draft, also on the list.
- **An icon library:** five drawings don't need one.

## Known limits
- The colors need a browser from
  [May 2023](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch) or later. In an older one
  everything can be read, but text boxes have no outline and you can't see which choice is picked.
- Covers only grow in browsers with
  [page transitions](https://developer.chrome.com/docs/web-platform/view-transitions/cross-document)
  (Chrome 126, Safari 18.2). Elsewhere the next page just appears.
- A new category needs a hue in the stylesheet and a drawing in `icons.svg`. Without them its covers are coral
  and empty. A test checks the five there are.
- Two lists in one category look alike apart from the name.
- If you stop a page halfway through loading, the pressed button keeps spinning until you reload.
- The share picture was photographed from the login page, so it has to be made again if the look changes.
- Checked in Chrome and in Safari's engine on a Mac, at phone widths. Not on a real phone, and not in Firefox.

## At 100x scale
My lists shows every list, and the browser prepares every cover for the animation each time you leave. With
hundreds of lists the page would need parts, and only the cover you press should take part.
