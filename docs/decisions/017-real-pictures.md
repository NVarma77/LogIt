# 017: Real pictures, hard type, and full-strength color

Status: Accepted (2026-12-29). [018](018-color-as-a-label.md) changed how color and pictures are used. Replaces the look from [016](016-category-covers.md). Its rules on motion, forms
behind buttons, and color only ever meaning a category still hold.

## Context
Neel found the look too soft, and said the softness made the site seem vibe coded. Neel wants what Letterboxd
has: real pictures and text that's a bit jarring. Claude measured 16 real products. All had pictures on their
first screen, and LogIt had none. LogIt also had one 12px corner on everything, drawings where pictures belong,
and faded colors.

## Options
1. Keep the look, with sharper corners and a heavier font.
2. Real pictures, one hard font, and a full-width band of the category's color.
3. Copy Letterboxd: dark header, small spaced capitals, posters doing all the work.

## Choice
Option 2, still in one hand-written stylesheet.
- **A list's page opens with a band** of its category's color across the whole window, with black text and the
  top 3 standing on its bottom edge. Books yellow, food orange, games green, movies red, places blue.
- **Everything else is plain grey**, without a tint, so it doesn't change how pictures look.
- **One font, Archivo:** squeezed and heavy for names and numbers, small and plain for the rest. It's one 90 KB
  file served by the app.
- **Different things have different shapes:** nearly square pictures, 3px on buttons, square text boxes, round
  people.
- **The front page has 25 real pictures**, each free to use in the United States and credited on `/credits/`.
- **Items get a grey tile with their name** for now. Pictures for items need a lookup, and are a step of their
  own.
- **Pages for crashes and expired forms** now look like LogIt.

## Why
- **Option 1 leaves the biggest gap:** without pictures it's still a page of boxes.
- **Option 3 depends on every item having a poster.** Food and places never will, and the band still works then.
- **A grey tile with a name is honest.** It doesn't pretend to be a picture, and shows what's on the list.

## Rejected
- **Film posters from Wikipedia and game covers from Steam:** we don't have the right to use them.
- **Drawings and icons:** they stood where pictures belong.
- **Database columns for pictures now:** nothing would fill them yet.

## Known limits
- Lists have no real pictures until the lookup is built. Until then every item is a grey tile.
- Some of the 1920s art on the front page may still be protected in Europe.
- The font file only has Western European letters. Others show in the device's own font.
- Words of 14 letters or more are split on tiles.
- A new category needs a color in the stylesheet. A test checks the five there are.
- The share picture is a file made by hand, so it has to be made again if the look changes.

## At 100x scale
My lists shows every list at once, with up to 8 tiles each. The number of database queries stays the same, but
the page would need parts. Pictures will need sizes made for each place they're shown.
