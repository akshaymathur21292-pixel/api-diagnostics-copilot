
import sqlite3
from pathlib import Path

from app_config import PAYMENTS_DB_PATH

DB_PATH = PAYMENTS_DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id TEXT PRIMARY KEY,
                tenant TEXT NOT NULL,
                amount TEXT NOT NULL,
                currency TEXT NOT NULL,
                recipient_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                idempotency_key TEXT NOT NULL,
                request_hash TEXT NOT NULL,
                UNIQUE (tenant, idempotency_key)
            )
        """)

        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(payments)")
        }

        new_columns = {
            "worker_id": "TEXT",
            "lease_expires_at": "REAL",
            "processing_started_at": "TEXT",
            "processing_attempts": "INTEGER NOT NULL DEFAULT 0",
            "claim_token": "TEXT",
            "failure_code": "TEXT",
            "failure_reason": "TEXT"
        }

        for name, definition in new_columns.items():
            if name not in columns:
                conn.execute(
                    f"ALTER TABLE payments ADD COLUMN {name} {definition}"
                )

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_payments_processing
            ON payments (status, lease_expires_at, created_at)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS outbox (
                event_id TEXT PRIMARY KEY,
                payment_id TEXT NOT NULL,
                tenant TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                created_at TEXT NOT NULL,
                delivered_at TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                next_retry_at REAL NOT NULL DEFAULT 0,
                last_error TEXT,
                UNIQUE (payment_id, event_type),
                FOREIGN KEY (payment_id)
                    REFERENCES payments(payment_id)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_outbox_delivery
            ON outbox (status, next_retry_at)
        """)

        outbox_columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(outbox)")
        }

        new_outbox_columns = {
            "worker_id": "TEXT",
            "claim_token": "TEXT",
            "lease_expires_at": "REAL"
        }

        for name, definition in new_outbox_columns.items():
            if name not in outbox_columns:
                conn.execute(
                    f"ALTER TABLE outbox ADD COLUMN {name} {definition}"
                )

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_outbox_lease
            ON outbox (status, lease_expires_at)
        """)

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully")
