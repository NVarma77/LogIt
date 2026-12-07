#!/bin/sh
# Render's start command. The free plan has no pre-deploy step, so migrate here, then serve.
# Kept in a script because Render passed the quotes of an inline `sh -c "..."` through literally.
set -e
python manage.py migrate --noinput
# Workers come from WEB_CONCURRENCY, which Render sets from the instance's CPUs.
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}"
