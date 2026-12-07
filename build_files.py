"""
Vercel build script for PolarConnect.
Runs migrations, seeds initial demo data safely, ensures superuser, and collects static files.
"""

import io
import os
import sys
from pathlib import Path


def _ensure_vercel_venv():
    """Re-exec with Vercel's Python venv if running outside it."""
    venv_dir = Path(".vercel/python/.venv")
    venv_python = venv_dir / "bin" / "python"
    if venv_python.exists() and Path(sys.prefix) != venv_dir.absolute():
        os.execv(str(venv_python), [str(venv_python), __file__, *sys.argv[1:]])


def main():
    _ensure_vercel_venv()

    os.environ.setdefault("VERCEL", "1")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "polarconnect.settings")

    import django
    from django.core.management import call_command
    from django.db import connection

    django.setup()

    print("=== PolarConnect Vercel Build ===")

    print("--- Running migrations ---")
    call_command("migrate", interactive=False)

    from accounts.models import CustomUser
    from stations.models import ResearchStation

    if not ResearchStation.objects.exists():
        print("--- Loading initial fixtures ---")
        call_command("loaddata", "fixtures/sample_data.json")
        if connection.vendor == "postgresql":
            print("--- Resetting PostgreSQL sequences ---")
            sql_out = io.StringIO()
            call_command(
                "sqlsequencereset",
                "accounts",
                "community",
                "dashboard",
                "education",
                "expeditions",
                "media_gallery",
                "news",
                "repository",
                "research",
                "stations",
                stdout=sql_out,
            )
            sql = sql_out.getvalue().strip()
            if sql:
                with connection.cursor() as cursor:
                    cursor.execute(sql)
    else:
        print("--- Stations already exist; skipping fixture load ---")

    print("--- Ensuring superuser ---")
    if not CustomUser.objects.filter(email="admin@polarconnect.in").exists():
        CustomUser.objects.create_superuser(
            username="admin",
            email="admin@polarconnect.in",
            password=os.environ.get("ADMIN_PASSWORD", "PolarAdmin@2024"),
            full_name="Platform Administrator",
            role="super_admin",
            user_category="scientific_professional",
            is_verified=True,
        )
        print("Created superuser: admin@polarconnect.in")
    else:
        print("Superuser already exists — skipping")

    if not CustomUser.objects.filter(username="dr_sharma").exists():
        print("--- Populating platform data ---")
        call_command("populate_data")
        call_command("add_missing_modules")
    else:
        print("--- Platform data already populated — skipping ---")

    print("--- Collecting static files ---")
    call_command("collectstatic", interactive=False, clear=True)

    print("=== Build complete ===")


if __name__ == "__main__":
    main()
