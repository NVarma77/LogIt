# 007: Deploy to Render's free plan from the Dockerfile, with Neon's free Postgres

Status: Accepted (2026-12-07)

## Context
Phase 1 ends with "deploy and start using it daily." The app needs Postgres with `pg_trgm`, a
place to run one Django process, and as little setup and cost as possible. Neel asked for a free
option.

## Options
1. Render: a `render.yaml` blueprint creates the web service; deploys on push.
2. Fly.io: CLI-driven, more control, more setup.
3. Railway: dashboard-driven; little of the setup lives in the repo.

## Choice
Option 1, free plan, for the web service only. The database is Neon's free Postgres: Render's
free database is deleted 30 days after creation, and Neon's free plan is permanent, needs no card,
and supports `pg_trgm`. The Dockerfile's `prod` stage
(runtime dependencies only, `collectstatic` at build time, gunicorn, non-root user) is what
runs; Compose keeps using the `dev` stage. WhiteNoise serves static files from gunicorn.
Render deploys only after GitHub Actions CI passes (`autoDeployTrigger: checksPass`).

## Why
- **Render:** the whole setup is one file in the repo, reviewed like code.
- **Same image locally and in production:** the prod image was run locally against a fresh
  database with the exact start command before the first deploy.
- **WhiteNoise:** no separate static-file server or bucket for one small app.
- **Settings stay host-neutral except one line:** Render's `RENDER_EXTERNAL_HOSTNAME` is added to
  `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`. When `DEBUG` is off, cookies are HTTPS-only and the
  `X-Forwarded-Proto` header from the host's HTTPS proxy is trusted.

## Tradeoffs of the free plan (accepted for now)
- **Neon free limits:** 1 GB storage, 100 compute hours a month, 5 GB transfer a month. Hitting a
  limit stops writes or compute until the next month; it doesn't delete data. The database sleeps
  after 5 minutes idle and wakes in under a second. The free plan includes 1 manual snapshot,
  so also export with `pg_dump` now and then.
- **Neon's direct connection, not its pooled one:** the pooler runs in transaction mode, which
  breaks some Django features (server-side cursors); two gunicorn workers don't need pooling.
- **Migrations run in the start command**, because pre-deploy commands are paid-only. A failed
  migration stops the new version from starting, so the deploy fails instead of running code
  against the wrong schema. Fine for one instance; with several, use a pre-deploy step.
- **The web service sleeps after 15 minutes idle**; the next visit takes about a minute.

## Rejected
- **Render's free Postgres:** deleted after 30 days.
- **Supabase free Postgres:** also free, but a project paused after a week without activity must be
  resumed by hand, its direct connection is IPv6-only on the free plan, and `pg_trgm` support
  wasn't confirmable from its docs. Its mobile SDK doesn't matter here: an iOS app would call
  Django's API, not the database.

## Deferred
- HSTS (`SECURE_HSTS_SECONDS`): hard to undo; set it once there's a final domain.
- HTTPS redirect in Django: Render already redirects HTTP to HTTPS before the app.

## At 100x scale
Paid instances with more than one replica; migrations move to a pre-deploy step; static files
move to a CDN; the database gets backups and read replicas (see ADR 001).
