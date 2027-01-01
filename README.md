# LogIt
For the Human Experience

Rate, review, and list anything. A Letterboxd-style app for everything you experience.

**Live: https://logit-jmv1.onrender.com/** (the free server sleeps when nobody's using it, so the
first visit can take up to a minute)

(The name is a nod to the ML term "logit", and it also just means "log it".)


## Overview

LogIt lets users keep lists of things they've experienced (movies, books, restaurants,
games, places, and more), rate and review each item, and share lists with everyone, with
friends only, or with nobody.

Lists are organized into fixed categories and user-created topics. When a user searches
for a topic that doesn't exist, LogIt suggests similar topics other people have already
created, so the topic space stays clean instead of splitting into duplicates
("Coffee Shops" / "Cafes" / "coffee places"). If nothing fits, the user creates a new topic.


## Core Concepts

- User      An account.
- Category  Fixed, top-level grouping (e.g., Movies, Books, Food, Places, Games).
- Topic     User-created, belongs to a category. Stores a usage count and an embedding.
- List      A user's collection under one topic. Private, friends only, or public.
- Item      The thing being rated (a specific movie, restaurant, book, etc.).
- Entry     A user's rating, review, and date for an item.
- To try    An item saved on a list for later, not rated yet. Logging it takes it off.
- Friend    Another user, once you've both agreed to it.

Key design decision: are Items shared across users (two people logging the same
restaurant point to one Item) or stored separately per list? Shared items make social
features and recommendations much easier later, but require handling duplicate items.


## Topic Suggestions

1. When a topic is created, embed its name with a sentence-embedding model and store
   the vector.
2. When a user searches, embed the query and run a nearest-neighbor search over
   existing public topics.
3. Keep only matches above a similarity threshold.
4. Rank matches by usage, or by a blended score:
       score = similarity + w * log(1 + usage)
5. If nothing passes the threshold, offer "Create new topic".

Privacy rule: topics that exist only on private or friends-only lists are never suggested.

Evaluation:
- Build a test set of 50-100 (search query -> expected topic) pairs covering synonyms,
  typos, plurals, near-misses, and queries that SHOULD create a new topic.
- Measure top-1 / top-3 accuracy and the false-suggestion rate on the "new topic" cases.
- Use it to tune the threshold and the weight w, and to compare embedding models.


## Roadmap

### Phase 0: Foundations
- [x] Finalize data model (decide shared vs per-list Items)
- [x] Choose stack; set up repo, CI, and deployment
- [x] Seed the fixed categories

### Phase 1: Single-User Core Loop (MVP)
- [x] Sign up / log in
- [x] Create a list under a category and topic
- [x] Add items; rate, review, and date entries
- [x] View, edit, and delete your own lists
- [x] Basic topic search with plain text / trigram matching
- [x] Deploy
- [ ] Use it daily
Done when: you can log real things for a week without friction.

### Now: finish the basics
- [x] Account page: edit your details, change your password, delete your account
- [x] Reset a forgotten password by email
- [x] Fix a name: an entry's item or a list's topic
- [x] Friends: profiles, find people, add and remove friends
- [x] Lists that only friends can see
Done when: a friend can sign up, find you, and use it without your help.
Phases 2 to 4 wait until then.

### Phase 2: Embedding-Based Topic Suggestions
- [ ] Embed topics on creation; store vectors
- [ ] Nearest-neighbor search + threshold + usage ranking
- [x] "Create new topic" fallback
- [x] Log every topic search and its outcome (reused vs created)
- [ ] Build the eval set; tune threshold; compare 2-3 embedding models
Done when: top-3 accuracy on the eval set meets a target you set (e.g., 90%).

### Phase 3: Visibility and Social
- [x] Public / private lists, with private topics excluded from suggestions
- [x] Public profiles
- [ ] Browse public lists by topic
- [ ] Follow users; activity feed
- [ ] Invite 5-10 friends as testers
Done when: testers keep logging without being prompted.

### Phase 4: Expansion
- [ ] Merge near-duplicate topics; promote popular topics into official categories
- [ ] External APIs for fixed categories to autofill items (movies, books, places)
- [ ] Cross-category recommendations
- [ ] Mobile app


## Development Principles

- Build thin vertical slices: get each feature working end to end in rough form,
  ship it, then refine.
- Use the app yourself from day one.
- One feature at a time. Social features wait until logging and rating feel good.
- Protect the data model: prefer migrations over rewrites.
- Let logged search data drive tuning of topic suggestions.


## Metrics

- Topic reuse rate: share of topic searches that end in an existing topic
  (higher = less fragmentation; the main measure of whether suggestions work)
- Suggestion accuracy (offline): top-1 / top-3 on the eval set
- Weekly active loggers among testers
- Entries per user per week


## Tech Stack

Django monolith (ORM, built-in auth, admin), server-rendered templates + HTMX, Postgres with
pg_trgm (pgvector at the embeddings phase), pytest, Docker Compose, GitHub Actions.
Rationale: [docs/decisions/001-stack.md](docs/decisions/001-stack.md).

### Running locally

    cp .env.example .env
    docker compose up --build              # http://localhost:8000/admin/
    docker compose run --rm web pytest     # tests against real Postgres

### Deploying (Render, free plan)

The app runs on Render (the Dockerfile's `prod` stage, described in `render.yaml`); the database
is Neon's free Postgres.

1. Neon: create a project (Postgres 18, AWS US East 2 / Ohio, to match `render.yaml`) and copy its connection string with pooling turned off.
2. Render: New > Blueprint > pick this repo > paste the Neon string as `DATABASE_URL` > Apply.

3. Password resets: create a free Brevo account, verify a sender address, and add `BREVO_API_KEY` and `EMAIL_FROM` to the
   service's environment in Render. Until then, those pages are hidden.

After that, every push to `main` deploys once CI passes. Free-plan limits:
[docs/decisions/007-deploy-render.md](docs/decisions/007-deploy-render.md).

Checks CI runs on every push: `ruff check .`, `ruff format --check .`, `mypy .`,
`python manage.py makemigrations --check --dry-run`, `pytest`.

Design decisions live in [docs/decisions/](docs/decisions/).


## Open Questions

- Shared Items or per-list Items?
- Does a topic's usage count lists, unique users, or entries?
- Do private lists count toward a topic's usage?
- Should suggestions search within the chosen category only, or across all categories?
- Can a topic belong to more than one category?
