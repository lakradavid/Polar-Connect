#!/bin/bash
# Vercel build script — runs after pip install, before deployment

echo "=== PolarConnect Vercel Build ==="

# Install Python dependencies
pip install -r requirements.txt

# Collect static files into staticfiles/
python manage.py collectstatic --noinput --clear

echo "=== Build complete ==="
