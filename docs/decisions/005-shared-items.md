# 005: Shared items, deduplicated in code; entries with 1-5 ratings

Status: Accepted (2026-11-21)

## Context
An Item is the thing being rated (a movie, a restaurant). The README's key open question: do two
people who log the same restaurant point at one Item, or does each list keep its own copy?

## Options
1. Shared items, reused by name within a category, with a database unique constraint.
2. Shared items, reused by name in code only (no database constraint).
3. Per-list items (each entry stores its own name).

## Choice
Option 2. `catalog.Item(name, category)`. `get_or_create_item` reuses an item in the same category
whose name matches ignoring case and extra spaces. An item always lives in its list's category.
`lists.Entry(list, item, rating, review, date)`: rating is a whole number 1-5 (required), review is
optional, date defaults to today, one entry per item per list.

## Why
- **Shared over per-list:** "who else logged this?", average ratings, and recommendations all
  need one row per real-world thing. Moving from per-list to shared later means a data migration
  that has to guess which rows are the same thing; going the other way is easy.
- **Dedupe in code, not the database:** unlike topics, two items with the same name can really be
  different things ("Joe's Pizza" in two cities, "Dune" 1984 vs 2021). A unique constraint would
  have to be dropped when Phase 4 adds external IDs (movie/book/place APIs) to tell them apart.
  Tradeoff: same-name items are merged for now, and two simultaneous first-time logs could
  create a duplicate; both are fixable by a later merge.
- **Rating rule in one place:** a database check constraint (`rating BETWEEN 1 AND 5`) that Django
  also validates on forms, so there's no separate form rule to keep in sync.
- **Whole stars, required:** simplest to explain and to average. Tradeoff: no half stars and no
  "logged but not rated".
- **One entry per item per list:** no re-watches yet; a diary of repeat entries can come later by
  dropping the constraint.
- **Entries follow their list's visibility:** they're only shown on the list page, which goes
  through `visible_to`. Add, edit, and delete look up through `list__owner=request.user`, so
  anyone else gets a 404.

## Rejected
- **Database unique constraint on items:** blocks legitimately different same-name items.
- **Per-list items:** simplest now, but locks out the social and recommendation features.
- **External IDs now:** nothing fills them until the autofill APIs exist (Phase 4).

## At 100x scale
Name-only matching breaks down: many same-name items, and typo variants ("Dun"). Add
`(external_source, external_id)` with a unique constraint where present, use trigram matching to
suggest existing items instead of silently reusing them, and build admin merge tools. An index on
`(category_id, lower(name))` would keep the lookup fast.
