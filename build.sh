#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input

# Generate and apply migrations
python manage.py makemigrations route_schedules tickets trains users --no-input
python manage.py migrate --no-input

# Create superuser from Render environment variables
python rebuild_db.py --superuser-only

# Optional: Idempotent seed on deploy
if [ "${SEED_DB:-False}" = "True" ]; then
    echo "Running idempotent database seed..."
    python seed.py
fi

# Optional: Reset & re-seed demo data
if [ "${RESET_SEED_DB:-False}" = "True" ]; then
    echo "Resetting and re-seeding database..."
    python seed.py --reset
fi
