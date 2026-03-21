from pathlib import Path


def test_initial_migration_module_exists() -> None:
    migration = Path("alembic/versions/20260308_0001_initial_schema.py")

    assert migration.exists()
