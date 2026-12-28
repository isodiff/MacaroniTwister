from django.db import connection


def is_database_ready() -> bool:
    """Sprawdza, czy w bazie istnieje tabela (czyli czy baza danych jest gotowa do użycia i czy wykonano migracje)."""
    return "catalog_track" in connection.introspection.table_names()