
import uuid
import json
import time
import random
MAX_ATTEMPTS = 5
BASE_RETRY_DELAY = 5
from database import get_connection
from datetime import datetime, timezone


def create_outbox_event(conn, payment, event_type):

    event_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    payload = {
        "event_id": event_id,
        "event_type": event_type,
        "created_at": created_at,
        "data": {
            "payment_id": payment["payment_id"],
            "amount": payment["amount"],
            "currency": payment["currency"],
            "recipient_id": payment["recipient_id"],
            "status": payment["status"]
        }
    }

    conn.execute("""
        INSERT INTO outbox (
            event_id,
            payment_id,
            tenant,
            event_type,
            payload,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        event_id,
        payment["payment_id"],
        payment["tenant"],
        event_type,
        json.dumps(payload),
        "PENDING",
        created_at
    ))

    return event_id


def claim_event(worker_id, lease_seconds=30):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()

        conn.execute("""
            UPDATE outbox
            SET status = 'DEAD_LETTER',
                last_error = 'Delivery attempt limit exhausted',
                worker_id = NULL,
                claim_token = NULL,
                lease_expires_at = NULL,
                next_retry_at = 0
            WHERE attempts >= ?
            AND (
                status IN ('PENDING', 'RETRY')
                OR (
                    status = 'DELIVERING'
                    AND lease_expires_at <= ?
                )
            )
        """, (
            MAX_ATTEMPTS,
            current_time
        ))

        row = conn.execute("""
            SELECT * FROM outbox
            WHERE (
                status IN ('PENDING', 'RETRY')
                AND next_retry_at <= ?
            )
            OR (
                status = 'DELIVERING'
                AND lease_expires_at <= ?
            )
            ORDER BY created_at ASC
            LIMIT 1
        """, (
            current_time,
            current_time
        )).fetchone()

        if row is None:
            conn.commit()
            return None

        claim_token = str(uuid.uuid4())
        lease_expires_at = current_time + lease_seconds

        conn.execute("""
            UPDATE outbox
            SET status = 'DELIVERING',
                worker_id = ?,
                claim_token = ?,
                lease_expires_at = ?,
                attempts = attempts + 1
            WHERE event_id = ?
        """, (
            worker_id,
            claim_token,
            lease_expires_at,
            row["event_id"]
        ))

        claimed = conn.execute("""
            SELECT * FROM outbox
            WHERE event_id = ?
        """, (row["event_id"],)).fetchone()

        conn.commit()

        return dict(claimed)

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def mark_delivered(event_id, claim_token):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()
        delivered_at = datetime.now(timezone.utc).isoformat()

        cursor = conn.execute("""
            UPDATE outbox
            SET status = 'DELIVERED',
                delivered_at = ?,
                worker_id = NULL,
                claim_token = NULL,
                lease_expires_at = NULL,
                last_error = NULL
            WHERE event_id = ?
            AND claim_token = ?
            AND status = 'DELIVERING'
            AND lease_expires_at > ?
        """, (
            delivered_at,
            event_id,
            claim_token,
            current_time
        ))

        conn.commit()

        return cursor.rowcount == 1

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



def mark_delivery_failed(
    event_id,
    claim_token,
    error,
    retryable=True
):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()

        event = conn.execute("""
            SELECT * FROM outbox
            WHERE event_id = ?
            AND claim_token = ?
            AND status = 'DELIVERING'
            AND lease_expires_at > ?
        """, (
            event_id,
            claim_token,
            current_time
        )).fetchone()

        if event is None:
            conn.rollback()
            return False

        attempts = event["attempts"]

        if not retryable or attempts >= MAX_ATTEMPTS:
            status = "DEAD_LETTER"
            next_retry_at = 0
        else:
            status = "RETRY"

            backoff = BASE_RETRY_DELAY * (2 ** (attempts - 1))

            delay = random.uniform(backoff / 2, backoff)

            next_retry_at = current_time + delay

        conn.execute("""
            UPDATE outbox
            SET status = ?,
                next_retry_at = ?,
                last_error = ?,
                worker_id = NULL,
                claim_token = NULL,
                lease_expires_at = NULL
            WHERE event_id = ?
        """, (
            status,
            next_retry_at,
            error,
            event_id
        ))

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def replay_event(event_id):

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        cursor = conn.execute("""
            UPDATE outbox
            SET status = 'PENDING',
                attempts = 0,
                next_retry_at = 0,
                last_error = NULL,
                worker_id = NULL,
                claim_token = NULL,
                lease_expires_at = NULL
            WHERE event_id = ?
              AND status = 'DEAD_LETTER'
        """, (event_id,))

        conn.commit()

        return cursor.rowcount == 1

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
