# Two images from one file:
#   dev  (docker compose): dev tools, source mounted, runserver
#   prod (deploys):        runtime deps only, static files collected, gunicorn, non-root user
FROM python:3.12-slim AS base

# Unbuffered so logs appear immediately; no .pyc files in the mounted source folder.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install dependencies first so this layer is cached until requirements change.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt


FROM base AS dev
COPY requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]


FROM base AS prod
COPY . .
# Settings require these at import; collectstatic doesn't use them, so placeholders are safe here.
RUN DJANGO_SECRET_KEY=collectstatic DATABASE_URL=postgres://unused/unused \
    python manage.py collectstatic --noinput
RUN useradd --create-home app
USER app
EXPOSE 8000
# Hosts set PORT; default to 8000. Migrations run as a separate deploy step, not here.
CMD ["sh", "-c", "gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 2"]
