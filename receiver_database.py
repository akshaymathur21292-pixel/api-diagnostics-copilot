
import sqlite3
from pathlib import Path

from app_config import RECEIVER_DB_PATH

DB_PATH = RECEIVER_DB_PATH

def get_connection():

    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row

    return conn


def init_db():

    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS received_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                payment_id TEXT NOT NULL,
                payload TEXT NOT NULL,
                received_at TEXT NOT NULL
            )
        """)

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Receiver database initialized successfully")
