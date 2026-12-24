# 008: An offline eval for topic suggestions, with the trigram baseline

Status: Accepted (2026-12-24)

## Context
Phase 2 replaces trigram suggestions (ADR 006) with embeddings. Without a fixed test, "embeddings
are better" is an opinion. The eval has to exist, and score the current version, before any
embedding code is written.

## Options
1. Fixed eval set (seeded topics plus cases) in a JSON file, scored by a pytest test.
2. The same, run by a management command against whatever database it's pointed at.
3. Build cases from real `TopicSearch` logs.

## Choice
Option 1. `apps/search/eval_set.json` holds 30 topics across the 5 categories and 80 cases:
60 queries with an expected topic (16 typos, 19 variants such as plurals or a missing word,
19 synonyms, 6 abbreviations) and 20 queries that should create a new topic. `apps/search/evaluation.py`
seeds the topics as public lists, runs each case through `suggest_topics`, and scores top-1,
top-3, top-3 for each kind, and the false-suggestion rate (a "new" case got any suggestion).
`tests/test_eval.py` prints the report (`pytest tests/test_eval.py -s`) and fails if a change
scores below the recorded baseline.

## Trigram baseline (threshold 0.3)
| Metric | Score |
|---|---|
| top-1 | 75.0% (45/60) |
| top-3 | 76.7% (46/60) |
| top-3, typos | 100% |
| top-3, variants | 100% |
| top-3, synonyms | 47.4% |
| top-3, abbreviations | 33.3% |
| false-suggestion rate | 40.0% (8/20) |

Trigrams solve typos and variants completely. The 14 misses are synonyms ("cafes", "whodunits",
"comics") and abbreviations ("rom coms", "docs"), which is what embeddings should fix. The 8 false
suggestions come from shared words ("Tea Shops" -> Coffee Shops, "Card Games" -> Board Games).
Embeddings could make this worse, so it's the number to watch.

## Why
- **A fixed set, not a live database:** pytest gives every run an empty database, so the score
  depends only on the code and the set: reproducible on any machine and in CI. A command against
  the dev database would score differently depending on whatever topics happen to be in it.
- **In the test suite:** CI fails if suggestions get worse, and the baseline sits next to the code.
  Tradeoff: tuning sweeps (threshold, weight, model) will need a small loop on top of `score()`.
- **Grouped by kind:** one overall number would hide that trigrams are perfect on typos and weak
  on synonyms. The per-kind numbers show where embeddings help or hurt.
- **"New" cases count as much as matches:** a suggester that always suggests something gets
  top-3 for free. The false-suggestion rate keeps that honest.

## Rejected
- **Management command:** results depend on the database's contents (see above).
- **Cases from real logs only:** there aren't enough yet. Real (query -> chosen topic) pairs from
  `TopicSearch` can be added to the set as they build up.

## Known limits
- Claude wrote the cases, and they haven't been reviewed by a second person yet. Writing them
  before running anything keeps them from being tuned to the code, but they still reflect one
  view of what counts as a match. Some "new" cases are debatable (is "Food Trucks" new, or is it
  Taco Trucks?).
- 80 cases: one case moves top-3 by 1.7 points, so small differences between models are noise.

## At 100x scale
Grow the set from real logs, labelling a sample of searches where the user created a new topic
even though one existed. Keep a held-out split so tuning doesn't overfit the cases it's scored on.
