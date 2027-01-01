# 019: A landing page after Apple's

Status: Accepted (2026-12-31). [020](020-one-look-everywhere.md) took it to every page. Replaces the front page from [017](017-real-pictures.md) and
[018](018-color-as-a-label.md). Later that day, Log in, Sign up,
and My lists got the same style.

## Context
Neel said the front page's font seemed AI generated, that it had too much text, and that it was about movies when
LogIt is for anything. Neel wanted it to use the whole computer screen, take after Apple's pages, and move a little.

## Options for the font
1. Another free font, downloaded like Archivo.
2. The font each device already uses for itself.

## Choice
Option 2, on the front page only. On Apple devices that's San Francisco, the font on Apple's own site.
- **Few words:** one short headline, one line, and one picture per section. About 70 words instead of 220.
- **The whole window:** the headline and five pictures, one per category, fill the first screen. Below it, tiles
  two across.
- **Movement in CSS only:** some follows the scrolling, some answers the mouse. Without support for it, or with
  "reduce motion" on, people see the finished page.

## Why
- **Option 1** costs a download, and Apple doesn't allow its font to be served from other sites.

## Known limits
- Windows and Android show their own fonts, so the page looks a little different there.
- The font changes when you go from these pages to the rest of the site.
- The pictures are at most 960 pixels wide, so the biggest can look soft on very sharp screens.
- The pictures in the first row are cropped to fit, so some lettering is cut off at the edges.
