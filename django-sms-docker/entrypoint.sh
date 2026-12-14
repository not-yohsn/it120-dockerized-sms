#!/bin/sh
# entrypoint.sh - wait for PostgreSQL, apply migrations, then start the app.
set -e

DB_HOST="${POSTGRES_HOST:-db}"
DB_PORT="${POSTGRES_PORT:-5432}"

echo "Waiting for PostgreSQL at ${DB_HOST}:${DB_PORT} ..."
while ! nc -z "$DB_HOST" "$DB_PORT"; do
    sleep 0.5
done
echo "PostgreSQL is up."

# Apply database migrations and collect static files.
python manage.py migrate --noinput
python manage.py collectstatic --noinput || true

# Start the production WSGI server.
exec gunicorn sms_project.wsgi:application --bind 0.0.0.0:8000 --workers 3
