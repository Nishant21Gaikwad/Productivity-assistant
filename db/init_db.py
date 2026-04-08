"""
Initialize the SQLite database tables. Idempotent — safe to call on every startup.
"""

from db.models import get_connection, TASKS_TABLE, EVENTS_TABLE, NOTES_TABLE


def ensure_tables():
    """Create all tables if they don't already exist."""
    conn = get_connection()
    try:
        conn.execute(TASKS_TABLE)
        conn.execute(EVENTS_TABLE)
        conn.execute(NOTES_TABLE)
        conn.commit()
        print("[DB] Tables initialized successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    ensure_tables()
