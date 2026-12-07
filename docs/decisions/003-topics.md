# 003: Topics — one category each, unique ignoring case, outlive their creator

Status: Accepted (2026-11-21)

## Context
Topics are user-created ("Coffee Shops") and sit under a fixed category (Food). The project's main
goal is to stop the topic space fragmenting into near-duplicates, so even before fuzzy suggestions
(Slice 4) exact duplicates must be impossible.

## Options
1. Topic belongs to one category; unique on (category, lowercase name).
2. Topic can belong to many categories (many-to-many).
3. No uniqueness; rely on suggestions to steer users to existing topics.

## Choice
Option 1. `catalog.Topic(name, category, created_by)` with a unique index on
`(category_id, lower(name))`. `get_or_create_topic` collapses extra spaces and reuses a topic whose
name matches ignoring case, else creates one. Categories are seeded by a data migration.

## Why
- **One category per topic:** the suggestion search can filter by category with a plain column,
  and "Dune" the book and "Dune" the movie are correctly different topics. Tradeoff: a topic that
  fits two categories ("Board Game Cafes": Food or Games?) must pick one.
- **Uniqueness in the database:** the service reuses topics, but the unique index is what makes a
  duplicate impossible, even if two people create the same topic at the same moment. Tradeoff: in
  that race, the second request fails with an error instead of reusing the topic; rare enough to
  leave unhandled for now.
- **`created_by` is nullable, `SET_NULL` on delete:** other users' lists may depend on a topic,
  so deleting an account must not delete its topics (from the users plan).
- **`PROTECT` from category to topic and from topic to list:** deleting a category or topic that is
  in use is refused instead of silently deleting people's lists.

## Rejected
- **Many-to-many categories:** more flexible, but every query and the eval get more complex, and
  it reopens the duplicate question ("is Food/Dune the same as Movies/Dune?").
- **No uniqueness:** the whole point of the project is avoiding duplicates; exact ones are free to
  prevent.

## Known gap
Exact-name reuse means if Bob types "coffee shops" and only Alice's private list uses that topic,
Bob reuses it and sees her capitalization. Nothing else about her list is revealed. Suggestions
(Slice 4) will exclude topics used only by private lists, per the README's privacy rule.

## At 100x scale
Exact matching stops being enough: near-duplicates ("Cafes" vs "Coffee Shops") are the real
problem, which is what the trigram + embedding suggestions are for. Topic merging tools (Phase 4)
will be needed, and the `lower(name)` index keeps exact lookups fast.
