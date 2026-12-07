#!/bin/bash
# Vercel build script — runs after pip install, before deployment

set -e   # stop on any error

echo "=== PolarConnect Vercel Build ==="

# 1. Install dependencies
pip install -r requirements.txt

# 2. Run database migrations
echo "--- Running migrations ---"
python manage.py migrate --noinput

# 3. Load sample / fixture data (only if tables are empty)
echo "--- Loading fixtures ---"
python manage.py loaddata fixtures/sample_data.json || true

# 4. Run population commands
echo "--- Populating data ---"
python manage.py populate_data || true
python manage.py add_missing_modules || true

# 5. Collect static files into staticfiles/
echo "--- Collecting static files ---"
python manage.py collectstatic --noinput --clear

echo "=== Build complete ==="
