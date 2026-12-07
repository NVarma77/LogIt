# 006: Topic suggestions with trigram similarity, logged for measurement

Status: Accepted (2026-11-21)

## Context
When someone creates a list, they type a topic name. If a near-duplicate already exists
("cofee shop" vs "Coffee Shops"), we want to offer it instead of creating a new topic. This is
the first version of LogIt's core feature and the baseline the embeddings will be measured against.

## Options
1. Trigram similarity (`pg_trgm`), in Postgres.
2. Full-text search (`tsvector`).
3. Embeddings now.

## Choice
Option 1. `search.suggest_topics(query, category)` returns up to 5 topics with
`similarity(name, query) >= 0.3` (Postgres's default), the chosen category first, then the others,
each group by similarity. Only topics with at least one public list are candidates. The New list
form is two steps: if there's no exact match and there are suggestions, it shows "Did you mean"
buttons plus "Create new". Every decision is logged in `search.TopicSearch`: the typed query, the
category, the suggested topic ids, the final topic, and whether it was new.

## Why
- **Trigrams first:** they handle typos and small variations, run inside the database we already
  have, and need no model. They are the honest baseline: measured scores show "cofee shop" vs
  "Coffee Shops" = 0.60, but the synonym "cafes" vs "Coffee Shops" = 0.06. Embeddings exist to fix
  the second case; the eval will show by how much.
- **A plain function boundary:** `suggest_topics(query, category) -> list[Topic]` is what the eval
  calls and what an embedding version will implement, so they can be compared on the same cases.
- **Own category first:** matches the decision to search the chosen category first and fall back
  across categories at a lower rank. Tradeoff: a weak same-category match outranks a strong
  cross-category one; the eval will show whether that hurts.
- **Public-only candidates:** the README's privacy rule. Checked with `EXISTS` on a public list,
  so a topic with many lists isn't returned twice.
- **Only suggested topics can be picked:** the chosen id must be in the current suggestions, so a
  tampered button can't attach a list to someone's private topic.
- **Two-step form instead of live suggestions:** no new technology (HTMX can come later).
  Tradeoff: an extra click when there are suggestions.
- **Log one row per decision:** enough for the README's main metric, topic reuse rate, and for
  real (query -> chosen topic) pairs to grow the eval set. Tradeoff: abandoned forms aren't logged,
  and the log keeps no user id, which is more private and enough for these metrics.

## Rejected
- **Full-text search:** matches whole words and stems, not typos.
- **Embeddings now:** the baseline must exist first so the comparison means something.
- **Usage-weighted ranking now:** the weight is tuned by the eval, so it comes with the eval.

## At 100x scale
Add a GIN trigram index on `catalog_topic.name` (`gin_trgm_ops`) so the similarity filter doesn't
scan every topic; the public-list `EXISTS` check wants an index on `(topic_id, is_public)`. Search
traffic may justify caching popular queries.
