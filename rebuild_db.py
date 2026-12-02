"""
Development Database & Migration Reset Entry Point.
Place `rebuild_db.py` and the `rebuilding/` folder in the base folder of the Django project (next to manage.py).

Usage:
    python rebuild_db.py                  # Full local reset, migrations, seeding, and superuser
    python rebuild_db.py --superuser-only # Production-safe superuser creation only
"""

import argparse
from rebuilding.env_loader import load_env_file, setup_django

load_env_file()
setup_django()

import seed
from rebuilding.clean_db import delete_sqlite_database
from rebuilding.clean_migrations import delete_app_migrations
from rebuilding.rebuild import rebuild_migrations_and_database
from rebuilding.superuser import create_superuser_from_env

__all__ = ["create_superuser_from_env", "main"]


def main(superuser_only: bool = False) -> None:
    if superuser_only:
        create_superuser_from_env()
        print("\nSuperuser setup completed!")
        return

    delete_sqlite_database()
    delete_app_migrations()
    rebuild_migrations_and_database()
    seed.main()
    create_superuser_from_env()
    print("\nDatabase reset, migrations, seeding, and superuser setup completed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild database or create superuser.")
    parser.add_argument(
        "--superuser-only",
        action="store_true",
        help="Only run create_superuser_from_env() without resetting the database.",
    )
    args = parser.parse_args()
    main(superuser_only=args.superuser_only)
