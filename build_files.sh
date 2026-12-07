#!/bin/bash
# Vercel build script

set -e

echo "=== PolarConnect Vercel Build ==="

# Make sure Django knows it's on Vercel
export VERCEL=1
export DJANGO_SETTINGS_MODULE=polarconnect.settings

# 1. Install dependencies
echo "--- Installing dependencies ---"
pip install -r requirements.txt

# 2. Run database migrations
echo "--- Running migrations ---"
python manage.py migrate --noinput

# 3. Load fixture data
echo "--- Loading fixtures ---"
python manage.py loaddata fixtures/sample_data.json || true

# 4. Populate platform data
echo "--- Populating data ---"
python manage.py populate_data || true
python manage.py add_missing_modules || true

# 5. Create superuser (skips if already exists)
echo "--- Creating superuser ---"
python manage.py shell -c "
from accounts.models import CustomUser
if not CustomUser.objects.filter(email='admin@polarconnect.in').exists():
    CustomUser.objects.create_superuser(
        username='admin',
        email='admin@polarconnect.in',
        password='PolarAdmin@2024',
        full_name='Platform Administrator',
        role='super_admin',
        user_category='scientific_professional',
        is_verified=True
    )
    print('Superuser created: admin@polarconnect.in')
else:
    print('Superuser already exists — skipping')
" || true

# 6. Collect static files
echo "--- Collecting static files ---"
python manage.py collectstatic --noinput --clear

echo "=== Build complete ==="
