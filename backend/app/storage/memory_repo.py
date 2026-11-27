"""In-memory repositories are intentionally test-only; PostgreSQL is used by the app."""
from app.storage.postgres_repo import PostgresRepository

__all__ = ["PostgresRepository"]
