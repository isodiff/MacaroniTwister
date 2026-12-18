from django.conf import settings


def is_database_ready() -> bool:
    """Sprawdza, czy skonfigurowany plik bazy danych SQLite istnieje."""
    db_path = settings.DATABASES["default"]["NAME"]
    try:
        return db_path.exists()
    except AttributeError:
        from pathlib import Path

        return Path(db_path).exists()
