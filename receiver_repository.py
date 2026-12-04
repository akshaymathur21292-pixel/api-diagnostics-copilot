
from datetime import datetime, timezone
from receiver_database import get_connection


def store_event(event, payload):

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        cursor = conn.execute("""
            INSERT INTO received_events (
                event_id,
                event_type,
                payment_id,
                payload,
                received_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(event_id) DO NOTHING
        """, (
            event["event_id"],
            event["event_type"],
            event["data"]["payment_id"],
            payload,
            datetime.now(timezone.utc).isoformat()
        ))

        inserted = cursor.rowcount == 1

        conn.commit()

        return inserted

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
