"""Create the configured database schema (idempotent for this coursework app)."""
from app.storage.database import create_schema

if __name__ == "__main__":
    create_schema()
    print("Database tables are ready.")
